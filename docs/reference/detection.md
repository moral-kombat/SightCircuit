# Detection and model replacement

The implemented detector is [`MobileNetSSD`](../../sightcircuit/detection.py), shared
by file replay and the bounded mirror recognizer through the
[shared pipeline](../../sightcircuit/pipeline.py). It loads SHA-256-verified
MobileNet-SSD Caffe weights/configuration into OpenCV DNN, explicitly selects
CPU execution and limits OpenCV to two threads. It recognizes the 20 Pascal VOC
foreground classes plus a background output; it has no rug class. A rug labeled
sofa is a false positive, not evidence that rug recognition is supported.

```mermaid
flowchart LR
    File[Recorded track: PyAV] --> BGR[Owned BGR image, longest side at most 960]
    Mirror[Bounded mirror: RGB3 or BGR3 with stride] --> Latest[One pending input; replace older reads]
    Latest --> BGR
    BGR --> Adapter[MobileNetSSD: resize to 300 by 300, scale and mean]
    Adapter --> CPU[OpenCV DNN on CPU]
    CPU --> Decode[Filter scores/classes and map boxes to this input image]
    Decode --> Result[Labels, boxes, scores, annotated image and inference time]
    Result --> Replay[Replay: Qt and optional head-relative VR panel]
    Result --> Check[Mirror: JSON and optional still after capture]
```

Replay converts its selected decoded track to BGR24 and scales it to at most
960 pixels on the longest side. The mirror path handles padded RGB3/BGR3 reads,
converts to BGR and uses the same limit. The detector requires a nonempty
`uint8` image with three BGR channels. Its `blobFromImage` uses a 300 × 300
resize, scale `0.007843` and mean `127.5`; this resize stretches the image, as
in SSD training,
rather than adding letterbox padding. SSD's normalized boxes are mapped back
to the dimensions of that specific input image, clamped and drawn on an owned
copy. The default score threshold is the [POC threshold](#poc-threshold-and-live-budget),
0.5. Scores are not calibrated probabilities or a measured accuracy percentage.

The detector boundary is the `Detector` protocol; drawing is separate:

```python
result = detector.detect(bgr_image, threshold)   # sightcircuit.frame.DetectionResult
# result.detections: (Detection(label, confidence, box_xyxy), ...) in input pixels
# result.labels: sorted label strings
# result.inference_ms: time spent in the model's forward call
image = annotate(bgr_image, result)              # owned annotated copy
```

`Pipeline` performs conversion, detection and annotation for both callers and
hands each `Processed` result (frame, detections, annotated image, input age and
total processing time) to sinks. `create_detector()` selects a registered
detector (`--detector`); a replacement implements the same protocol and
registers its class. Replay presents one latest completed
result, while mirror capture keeps one pending owned input for inference and
drops observations older than one second. The measured 42.044 ms mean forward
time and roughly 5 processed fps belong to the bounded mirror/MobileNet trial,
not to a replacement model or a full live VR pipeline.

YOLOX-Nano instead letterboxes its input: the image is scaled to fit 416 × 416
without distortion, padded at the bottom/right with gray 114, and boxes are
mapped back through the inverse transform (`sightcircuit/preprocess.py`). Its
scores are objectness × class probability after class-aware NMS at IoU 0.45.
ONNX Runtime runs it on two threads that sleep between two calls: the
runtime's own default is to wait busily, which at 8 frames a second is as much
processor time as the calls. Within a call they do wait busily
(`session.force_spinning_stop`, not `allow_spinning`): in items L37 to L39 they
slept there too, and each call took longer for it, 17.6 ms instead of 13.8 in a
cloud container (p50, 8 calls a second), at no less processor time. On the
Frame a call took 80 ms so in session 3 ([E120](../evidence/e120.md)) where it
had taken 26 in a scan with both recognizers ([E103](../evidence/e103.md)). This
cannot be all of the difference: with `mobilenet-ssd`, which it does not
concern, looking and finding took 70 to 78 ms in session 2
([E119](../evidence/e119.md)) where it had taken 44 to 47 in the camera checks
before ([E113](../evidence/e113.md) to [E115](../evidence/e115.md)). The next
report will say how much it was.
Detectors keep native label names in reports (`sofa` for MobileNet-SSD,
`couch` for YOLOX); evaluation compares them through canonical COCO names.

## POC threshold and live budget

Two constants in `sightcircuit/detection.py` carry the proof of concept's
detection contract, so no command or module repeats their numbers:

| Constant | Value | Meaning |
| --- | --- | --- |
| `POC_THRESHOLD` | 0.5 | The score threshold detections must reach. It is the `--threshold` default of `evaluate_detectors.py`, `mirror_recognize.py` and `replay_window.py`, the `threshold` default of `Pipeline`, `run_pipeline` and `run_recognition`, the smoke check's threshold and the mask fill evaluation's scoring threshold, and the threshold the seed pin records. |
| `LIVE_INFERENCE_P95_BUDGET_MS` | 200 | The owner's live budget, accepted on 2026-11-07: the inference p95 of a `mirror_recognize.py` run on the Frame (`pipeline.inference_ms.p95` in its report) may not exceed 200 ms, which is five frames per second. |

Both are read by the [D6 default-detector rule](../poc-scope.md#architecture-decisions-2026-11-07):
chair recall at the POC threshold, per box at IoU 0.5 on the boxed
representative set, with Frame inference time inside the live budget. The
mirror report records `inference_p95_budget_ms` and, once a frame has been
timed, `inference_p95_within_budget`, the run's own p95 against the budget;
only a run on the Frame measures the budget, and a cloud or fixture run's
verdict is not device evidence. Changing either value is a reviewed edit of the
constant and this table, not a command option. `tests/test_detection.py`
checks that every command and engine default is the constant and that no
default repeats the literal.

## Recorded Frame evaluation

[E80](../evidence/e080.md) records a file-only rerun after the original E61
still and its saved digest were found on Frame. Both models still missed the
expected TV at the unchanged 0.5 threshold. All audit variants produced the
same input bytes on that grayscale preview, so the miss remains unexplained
and WP1 stays open.

[E81](../evidence/e081.md) records five private, unboxed stills with owner-given
presence/absence labels. Both models detected the chair and missed the bottle;
the owner switched the POC object to chair. These results do not support a
detector-default decision: WP2 remains open, and thresholds/defaults are unchanged.

## Recognizers compared in rooms (cloud, 2026-12-24)

In session 2 ([E119](../evidence/e119.md)) the owner found "a lot of false
detects"; in session 3, with `yolox-nano` and boxes that wait for a second
sighting, they clicked "Fewer" ([E120](../evidence/e120.md)). To see how much of that is the recognizer's, four were run in a cloud
container on public photographs of rooms: the 725 pictures of COCO val2017 that
show a home by their own labels (one of couch, bed, tv, laptop, microwave, oven,
refrigerator, sink, toilet, keyboard, mouse, remote or toaster, at least two
kinds of furniture, kitchen, electronic, appliance or indoor things, and nothing
of a street). Each got the middle square of the picture at 640 × 640 pixels, and
its five best boxes at threshold 0.5 counted, as many as the app draws. A name
is wrong when nothing of that name is labelled in that square.

| | Boxes | with a wrong name | in the 295 pictures with a couch, a TV or a computer's screen | in the other 430 | Larger things that got their box: of the 20 kinds of VOC; of all 80 | Forward call here, p50 |
| --- | --- | --- | --- | --- | --- | --- |
| `mobilenet-ssd`, the default | 1,103 | 205 (19 %) | 52 (9 %) | 153 (31 %) | 67 %; 39 % | 28 ms |
| `yolox-nano` | 1,733 | 134 (8 %) | 58 (7 %) | 76 (8 %) | 62 %; 57 % | 17 ms |
| YOLOX-Tiny, not in the repository | 2,102 | 148 (7 %) | 64 (6 %) | 84 (8 %) | 69 %; 64 % | 42 ms |
| YOLOX-S, not in the repository | 2,367 | 193 (8 %) | 82 (8 %) | 111 (9 %) | 65 %; 63 % | 165 ms |

A larger thing fills at least 4 % of the square with at least half of itself in
it; its box overlaps it by IoU 0.3 or more. The last two are the ONNX exports of
the release that `yolox-nano` comes from.

The same with [the app's gliding boxes](box-panel.md#how-the-apps-boxes-move)
and a made-up head that looks around, 8 results a second: every sixth of the
pictures, six seconds each, 55 of them with a couch or a screen.

| | Right names up at a time | Wrong names up at a time | with a couch or a screen; without | Wrong names that came, a minute |
| --- | --- | --- | --- | --- |
| `mobilenet-ssd`, drawn as in session 2 | 0.89 | 0.29 | 0.18; 0.39 | 28.0 |
| `mobilenet-ssd`, gliding | 0.89 | 0.30 | 0.18; 0.40 | 6.2 |
| `yolox-nano`, gliding | 1.43 | 0.16 | 0.18; 0.14 | 3.1 |
| YOLOX-Tiny, gliding | 1.76 | 0.17 | 0.17; 0.16 | 3.8 |

- Following things from result to result makes wrong names come less often. A
  wrong name that is found in most pictures stays up all the same; against
  those only another recognizer helps.
- How much `yolox-nano` helps depends on the room. With a couch, a TV or a
  computer's screen in the picture (COCO calls both screens "tv") the two give
  about as many wrong names, and `yolox-nano` more right ones (1.69 at a time,
  not 1.21). In the others, mostly kitchens, bedrooms and bathrooms,
  `mobilenet-ssd` gives names to things it has none for: a microwave is a "tv",
  a bed a "sofa", an oven a "chair".
- Of its own 20 kinds `mobilenet-ssd` finds a few more: 67 % against 62 % above,
  and on the Frame a held bottle in 29 of 150 frames against 26
  ([E103](../evidence/e103.md)). At threshold 0.7 it gives as few wrong names in
  one look as `yolox-nano` at 0.5 (139 and 134), and fewer right ones: with
  gliding boxes 0.78 right and 0.21 wrong are up at a time, against 1.43 and
  0.16.
- In the same container the app's process, with gliding boxes at 8 results a
  second, took 42 % of one core with `yolox-nano` and 63 % with
  `mobilenet-ssd`; drawn as in session 2 the latter took 58 %, and at 5 results
  a second 38 %. On the Frame a call of `yolox-nano` took 26 ms (p50, E103)
  where one of `mobilenet-ssd` took 34.

These are photographs, sharper and better lit than the headset's camera pictures
of a room, and a program moved the view over them; the scripts are not in the
repository. COCO's labels miss some things, so a few names counted wrong are
right, and the YOLOX models were trained on other pictures labelled by the same
rules. The app, step `LIVE`, names things with `yolox-nano` since the owner's
click of 2026-12-24, after session 3 ("Yes, make it standard (Recommended)",
[scope](../poc-scope.md#architecture-decisions-2026-11-07)); `--detector
mobilenet-ssd` is the way back. For every other command the default is unchanged:
decision D6 makes a change wait for a set of boxed Frame stills.

## What a score is worth

The owner on 2026-12-24: "Can the opacity of the box indicate the strength of
the match 100 percent opacity doesn't equal 100 per certainty". A score is not
how often a box is right, so that was counted, on the same 725 photographs:
each recognizer's eight best boxes in each, by their score. A box is right when
something of its name is labelled where it is (IoU 0.3 or more).

| Score | `yolox-nano`: right | `mobilenet-ssd`: right |
| --- | --- | --- |
| 0.45 to 0.5 | 63 % of 220 | 52 % of 60 |
| 0.5 to 0.6 | 65 % of 341 | 51 % of 108 |
| 0.6 to 0.7 | 78 % of 356 | 59 % of 95 |
| 0.7 to 0.8 | 87 % of 415 | 68 % of 95 |
| 0.8 to 0.9 | 97 % of 540 | 60 % of 131 |
| 0.9 to 0.95 | 98 % of 190 | 80 % of 113 |
| 0.95 and over | all of 10 | 87 % of 588 |

So 0.9 is worth more from one recognizer than 0.95 from the other. For each, two
scores were taken from this table (`detection.sure_scores`): from the higher one
on the app's box is sure and cyan, under the lower one it is unsure and white
([the rules](box-panel.md#sure-and-unsure-boxes)):

| Recognizer | Unsure under | Right from 0.5 to there | Sure from | Right from there on |
| --- | --- | --- | --- | --- |
| `mobilenet-ssd` | 0.8 | 59 % of 298 | 0.95 | 87 % of 588 |
| `yolox-nano` | 0.6 | 65 % of 341 | 0.75 | 95 % of 960 |

With the app's gliding boxes and the moving view above (121 pictures, six
seconds each), where a name must be found twice and its score is evened out:

| | `yolox-nano` | `mobilenet-ssd` |
| --- | --- | --- |
| Boxes that are cyan | 59 in 100 | 45 in 100 |
| Wrong names among the cyan ones; among the white ones | 1 in 100; 18 in 100 | 11 in 100; 30 in 100 |
| Of all wrong names, those in white; of all right ones | 91 in 100; 37 in 100 | 76 in 100; 49 in 100 |

Photographs again, not the headset's pictures.

## Candidate models

MobileNet-SSD and YOLOX-Nano are implemented. The other rows are candidates
for later evaluation, not installed backends or Frame benchmarks.
The exact weights, export graph and redistribution terms must be checked when
selecting an artifact; a repository license alone does not settle every weight's
terms.

| Candidate | Why consider it | Runtime and tradeoff |
| --- | --- | --- |
| Current MobileNet-SSD | Small working baseline with measured Frame execution | OpenCV DNN CPU; only 20 foreground classes and observed false positives |
| [YOLOX-Nano](https://github.com/Megvii-BaseDetection/YOLOX) | **Implemented**; names things in the app (step `LIVE`) by the owner's choice of 2026-12-24, and elsewhere by `--detector yolox-nano` (the box check has used it since item L38); standard COCO training covers 80 classes | Pinned 0.1.1rc0 ONNX export, letterbox input, grid decoding and class-aware NMS; ONNX Runtime CPU with OpenCV DNN fallback; Apache-2.0 source; Frame runs recorded in E80/E81, E103 and E120; the default of the other commands waits for the boxed stills (D6) |
| [YOLO11n](https://docs.ultralytics.com/models/yolo11/) | Another small 80-class COCO detector with an established export workflow | Export off-device instead of requiring the training stack on Frame; verify ONNX operators/runtime and AGPL-3.0 or applicable commercial licensing |
| [EfficientDet-Lite0](https://ai.google.dev/edge/litert/libraries/task_library/object_detector) | A mobile-oriented alternative, including quantized deployment | Requires a LiteRT/TFLite adapter and verified ARM64 runtime; quantized accuracy and preprocessing need measurement |
| [Grounding DINO](https://github.com/IDEA-Research/GroundingDINO) or [OWLv2](https://huggingface.co/docs/transformers/model_doc/owlv2) | Text-prompted categories such as rug/carpet without the current fixed label list | Much heavier candidates; begin with offline evaluation or an explicit companion-computer experiment before headset deployment |
| A small detector fine-tuned for our target objects | Best route if rugs or a specific set of household objects are essential | Collect/label representative color and grayscale camera images, retain a held-out test set and export a compact model; training happens off-device |

COCO's 80 classes also omit rug/carpet. Switching to a COCO model alone will not
add that category. Use suitable custom training or test an open-vocabulary model
if naming rugs is a requirement. Segmentation models can add object outlines;
a generic segmenter does not automatically supply correct object names. Gaussian
splats concern scene reconstruction and do not replace the detector.

## Replacement procedure

1. Agree on target classes and an annotated evaluation set from representative
   recordings/stills, including rugs and objects previously confused. Measure
   correct classes, missed objects, false positives and box placement.
   `scripts/evaluate_detectors.py` implements the comparison; the committed seed
   set is outdoor regression data, and the representative set is captured on
   Frame ([procedure](../on-device.md#compare-detectors-on-frame-stills)).
2. Add a detector adapter that preserves the method/result boundary above.
   Pin weights and label-map hashes, input dtype/shape, RGB/BGR order,
   normalization, model/runtime versions and licenses. The class owns its
   `model_files()` and structured `preprocessing()` description; registering
   it in `DETECTORS` and pinning its files in `scripts/smoke-assets.json` is
   all the evaluator, smoke check and asset tests need. Record its seed counts
   in `evaluation/seed-expected.json` so CI fails on later regressions. Add the runtime only to
   environments that use it. ONNX Runtime is pinned in the window environment
   for YOLOX; MobileNet-SSD continues to use OpenCV DNN.
3. Perform the new model's own preprocessing/output decoding, score filtering
   and NMS where needed. Invert any letterbox/crop/resize transform before
   returning boxes. Keep the original frame association and owned output image;
   changing a weight filename alone is insufficient.
4. Introduce a shared factory/model selection for both callers and retain
   MobileNet-SSD as the comparison baseline (implemented as
   `create_detector()` and `--detector`). Test decoding, class IDs, finite
   scores, coordinate transforms, empty results and shutdown with the adapter.
5. Compare the models on the same inputs, then benchmark ARM64 startup, memory,
   preprocessing/inference/render times, input age, thermals and passthrough
   behavior. Begin at the existing 5 processed fps target; drop older pending
   input instead of accumulating latency.

CPU is the established inference backend. An ARM64 CPU ONNX runtime or an
[ncnn Vulkan](https://github.com/Tencent/ncnn) adapter is a possible later
deployment choice, subject to graph support and measurement. Vulkan capture
capability does not establish fast or compatible model inference, and GPU
inference may contend with capture and compositing on the headset. Benchmark
capture alone before adding it.
