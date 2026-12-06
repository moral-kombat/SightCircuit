<!-- written by the coordinator's watcher from the agent's returned result (detector-study); the agent could not save it itself -->

CANARY ON A MONITOR: CLOUD DETECTOR STUDY (synthetic scenes), 2026-12-06

NOTE ON FILES: the harness refused to let me write the report file detector-study.md ("Subagents should return findings as text, not write report files"), so the whole report is here. Files that do exist: raw table S/canary/detector-study.json (counts, labels, scores and drawn geometry only, no pixels); the same tables as Markdown, made by make_report.py, at S/canary/tables.md; the orientation check at S/canary/orientation-check.json; the scripts in S/canary/study/ (common.py, scenes.py, run_study.py, make_report.py, verify_orientation.py, where_horse.py, probe.py). Nothing in either checkout was changed.

Labels used below: (a) = read in code or documents; (b) = measured by me in the cloud; (c) = not known on the headset. Nothing here touched the headset.

== 1. How the camera half turns a camera frame into "labels" (a) ==
I read the code at main f10b15e. The recognition path is the same in the built commit 357b45b. `git diff --quiet 357b45b f10b15e` reports no difference for region.py, detection.py, convert.py, preprocess.py, frame.py, camera/guided_run.py, camera/guide.py, hud/display_guide.py and commands/camera_guide.py. camera_recognize.py and camera_hud.py differ only by the first-use prime (it converts a blank frame and calls no detector) and by validation counts.
- Detector and threshold. sightcircuit/camera/guided_run.py:67-68 reads `detector: str = DEFAULT_DETECTOR` and `threshold: float = POC_THRESHOLD`. camera_hud.py:1621 builds this Config without passing either. detection.py:270 has `DEFAULT_DETECTOR = "mobilenet-ssd"` and detection.py:273 has `POC_THRESHOLD = 0.5`.
- How region and rotation reach the worker. camera_guide.py:279 has `region = regions.Region(*fractions, rotation=spec.get("rotation", 0))`. camera_guide.py:360-365 calls `camera_recognize.recognize(... threshold=spec["threshold"], detector=spec["detector"], ... region=region,`.
- What happens to each frame. camera_recognize.py:222 has `image, mapping = regions.prepare(frame, self.views[index])`. camera_recognize.py:225 has `result, also = mapping.result(require_result(self.detector.detect(image, self.threshold))), None`.
- Crop. region.py:96 has `left, top = round(self.x0 * width), round(self.y0 * height)`. region.py:187 has `image = view_bgr(view[top:bottom, left:right], order)`.
- Size limit: an area resize, never enlarged. region.py:189-190: `if (width, height) != (right - left, bottom - top): image = cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)`. convert.py:4 has `MAX_PROCESSING_SIDE = 960` and convert.py:9 has `ratio = min(1.0, max_side / max(width, height))`.
- Rotation, applied after the resize. region.py:191-193: `image = cv2.rotate(image, {90: cv2.ROTATE_90_CLOCKWISE, ...`.
- Resize to the model input is a STRETCH, not a letterbox. detection.py:97 says "Input is stretched to 300 × 300 without letterboxing". detection.py:151-152 has `return self.cv2.dnn.blobFromImage(bgr, self.SCALE, size, self.MEAN), None` with size 300x300.
- Cuts inside the network. MobileNetSSD_deploy.prototxt has `nms_threshold: 0.45` at line 3095, and `keep_top_k: 100` and `confidence_threshold: 0.25` at lines 3099-3100.
- Threshold cut. detection.py:79: `if not np.isfinite(row).all() or row[2] < threshold:`.
- The frame's labels. camera_recognize.py:146 has `"labels": result.labels`. frame.py:177 has `return sorted({detection.label for detection in self.detections})`.
- Row G8's reading. hud/display_guide.py:63 has `PAIRED = {FLOW_CANARY: ("--synthetic-picture", guidance.SCRIPT_CANARY, "horse"),`. display_guide.py:478 has `found = label in labels`.
- The application still asks for the print. sightcircuit/camera/guide.py:180-181 has `CANARY_PRINT_TEXT = ("Now hold the printed picture in front of you, near enough that it covers the picture in the " "headset, and keep it there")`. The text is the same at 357b45b.
- Which region is used. docs/guides/camera-hud.md:1500-1502 in tree2 says: "The coordinator names one region for a sitting's camera steps ... and the canary's command takes that one, turned 90". The worked example at camera-hud.md:1512 is REGION=0.07,0.33,0.93,0.97.

Geometry (b), computed by region.prepare:
- R1 (0.19,0.33,0.83,0.97): crop x 468-2045, y 813-2390 (1577x1577), resized to 960x960, turned, then stretched to 300x300 with no distortion.
- R2 (0.07,0.33,0.93,0.97): crop x 172-2292, y 813-2390 (2120x1577), resized to 960x714, turned to 714 wide by 960 tall, then stretched to 300x300. The picture is therefore widened 1.34 times relative to its height.
- After the turn both crops are 1577 native pixels wide. So a given "cover" (the picture's width over the crop's upright width) is the same picture size in both regions. R2 only adds more space above and below the picture.

== 2. Method (b) ==
- Run settings: .venv-replay/bin/python with PYTHONPATH set to the checkout, under nice -n 19, one process at a time. OMP, OPENBLAS and MKL threads were 1. cv2.setNumThreads(1) was called after the detector's constructor, because the constructor sets 2 (detection.py:112).
- Project functions I imported rather than re-implemented: Frame in contract.FOURCC ("BGR3", stride = width x 3, as first_use.py:38 builds it); region.Region and region.prepare; create_detector("mobilenet-ssd").detect; require_result; Mapping.result.
- One deviation, checked: I called detect at the network's floor of 0.25 so that horse scores below the threshold are visible. Labels are the detections with confidence 0.5 or more. On the first variation of each plain cover I also ran both regions exactly as the worker does (detect at 0.5, then .labels). All 22 of 22 matched.
- Orientation, verified before measuring: scenes are composed upright and turned 90 degrees counter-clockwise into the raw orientation. Red, green and blue markers placed at the upright crop's top-left, top-right and bottom-left came back at the same corners of the detector input, in both regions.
- Frames are 2464x2464. The picture is darknet-horses.jpg (773x512), with its SHA-256 checked against evaluation/seed.json.
- Backgrounds: the seed pictures dog, eagle and kite, plus four synthetic rooms (flat wall above a desk edge at a random height, light gradients). Every frame gets noise with sigma 3.
- Two backgrounds were excluded from all scenes with an object. The seed person picture contains a real horse (seed.json lists horse as present). The giraffe picture alone was labelled "horse" at 0.99 (R1) and 1.00 (R2). Both appear only in the background-alone baseline.
- Monitor: a 16:9 screen, the picture fitted at full height with black bars left and right, a dark bezel 3% of the screen width (5% at the bottom).
- Print: off-white paper with a 6% white border, ink slightly lifted, lit at 0.8-1.0 with a gradient, no bezel.
- Variations: 20 per condition. Backgrounds were used in turn (7 kinds). The picture's centre was shifted by up to ±4% of the crop width on each axis. Each scene was run through both regions.
- Degradations as I modelled them (my choices, not camera properties):
  - yaw 15 and 30 degrees, a perspective warp at a distance of 3 monitor widths;
  - tilt 5 degrees in the image plane;
  - dim: picture x 0.35;
  - bright: x 1.8 + 30, clipped;
  - glare: x 0.55 + 95;
  - bluish: blue x 1.2 + 12, red x 0.78;
  - blur: Gaussian sigma 6 and 14 native pixels, about 1.2 and 2.8 pixels of the 300-pixel input;
  - fine lines: every third row darkened by 35%;
  - moire: coloured bands with a period of 60 px and a depth of 30%.
- Pass rule: "found" means horse is in the labels. A condition passes when at least 19 of 20 variations have it. The threshold is the smallest tested cover from which every larger tested cover passes.
- Degraded series: each started at 0.6 and walked up the grid until both regions passed, then down while either region still passed. So not every larger cover was tested.
- Budget: 2942 detector runs in the kept data. In addition there were about 90 discarded runs from an aborted first start (it still used the horse-bearing backgrounds), 8 probe runs and 3 diagnosis runs. That is about 3040 in all.
- Not measured, for lack of budget: the glare patch and the monitor without a bezel. The code for both is in common.py. The only data with the bezel out of view are the plain covers 1.15 and 1.3, where the bezel lies outside both crops.

== 3. The positive control: horse frames out of 20 (b) ==
Monitor, plain, centred:

| cover | R1 | R2 | median best score R1 / R2 |
|---|---|---|---|
| 1.3 | 20 | 20 | 0.99 / 0.98 |
| 1.15 | 20 | 20 | 1.00 / 0.99 |
| 1.0 | 20 | 20 | 0.99 / 0.95 |
| 0.85 | 20 | 20 | 0.96 / 0.91 |
| 0.7 | 20 | 20 | 0.96 / 0.93 |
| 0.6 | 20 | 20 | 0.95 / 0.82 (R2 lowest 0.53) |
| 0.5 | 17 | 10 | 0.72 / 0.49 |
| 0.4 | 1 | 0 | |
| 0.3, 0.2, 0.1 | 0 | 0 | |

The drop is steep, between 0.6 and 0.4. Other labels at large covers are cow and sheep on the same horses; the backgrounds give dog, bird and person.

Off centre, toward the lower-right corner of R1: 0.6 gives 20/20 in both; 0.45 gives 12/20 in R1 and 1/20 in R2; 0.3 and 0.2 give 0/20.

Degraded, R1/R2 out of 20 at each tested cover:

| condition | 1.3 | 1.15 | 1.0 | 0.85 | 0.7 | 0.6 | 0.5 | 0.4 |
|---|---|---|---|---|---|---|---|---|
| yaw15 | | | | | | 20/20 | 19/9 | 3/0 |
| yaw30 | | | | | 20/19 | 20/18 | 14/1 | |
| tilt5 | | | | | 20/20 | 20/13 | 11/0 | |
| dim | | | | | | 20/20 | 20/18 | 13/0 |
| bright, clipped | | | | | 20/19 | 20/15 | 16/0 | |
| glare, low contrast | | | | | 20/19 | 20/13 | 18/0 | |
| bluish | | | | | 20/20 | 20/15 | 19/3 | 0/0 |
| blur sigma 6 | | | | | 20/20 | 20/16 | 19/0 | 1/0 |
| blur sigma 14 | 20/15 | 17/14 | 8/5 | 0/1 | 0/0 | 0/0 | | |
| fine lines | | | | | 20/20 | 20/15 | 18/3 | |
| moire (as modelled) | | 0/0 | 0/0 | 0/0 | 0/0 | 1/0 | | |

Under blur, tvmonitor appears in many frames. Under moire, tvmonitor and sofa appear.

Print, plain, centred, R1/R2 out of 20: 1.0 gives 20/20; 0.85 gives 20/20; 0.7 gives 20/20; 0.6 gives 20/18; 0.5 gives 19/1; 0.4 gives 0/0; 0.3 gives 1/0. The one hit at 0.3 was on the background, not the print (see section 4).

THRESHOLDS: smallest cover at which horse is found in at least 19 of 20.

| condition | R1 | R2 |
|---|---|---|
| monitor plain | 0.6 (fails at 0.5) | 0.6 (fails at 0.5) |
| yaw15 | 0.5 | 0.6 |
| yaw30 | 0.6 | 0.7 |
| tilt5 | 0.6 | 0.7 |
| dim | 0.5 | 0.6 |
| bright, clipped | 0.6 | 0.7 |
| glare, low contrast | 0.6 | 0.7 |
| bluish | 0.5 | 0.7 |
| blur sigma 6 | 0.5 | 0.7 |
| blur sigma 14 | 1.3 | none up to 1.3 |
| fine lines | 0.6 | 0.7 |
| moire | none up to 1.15 | none up to 1.15 |
| off centre | 0.6 (fails at 0.45) | 0.6 (fails at 0.45) |
| print plain | 0.5 | 0.7 (0.6 gives 18/20) |

Where yaw15, dim, bluish and blur sigma 6 pass at 0.5 in R1 while plain gives 17/20 at 0.5, that is within the sampling noise of 20 variations. It does not show those conditions help.

== 4. The first part, where no horse is allowed: horse frames out of 20, R1/R2 (b) ==
- Background alone, all 9 backgrounds: 1/20 and 1/20. Both hits are the giraffe picture, which is why it was excluded from the other scenes.
- Monitor dark (black screen inside the bezel), cover 1.0: 0/20 and 0/20. tvmonitor was labelled in 16 and 14 frames.
- Monitor dark, cover 0.5: 1/20 and 0/20. I re-created that frame with where_horse.py: the horse box lies on the eagle background below the monitor, not on the screen.
- Monitor covered (grey, navy and black cloth, cardboard), cover 1.0: 0/20 and 0/20.
- Picture small and centred: cover 0.05 gives 0/20. In the plain sweep, 0.1 and 0.2 give 0/20 with no horse score of 0.25 or more at all. 0.3 gives 0/20 but horse scores reach 0.31 (R1) and 0.46 (R2). 0.4 gives 1/20 in R1 (score 0.58 on a plain room, so it is the picture itself).
- Off centre in the corner: 0.3 and 0.2 give 0/20.
- Cut by the crop's side, cover 1.0, by the fraction of the picture's width inside the crop: 0.6 gives 20/20; 0.4 gives 20/20; 0.2 gives 19/20 and 16/20; 0.0 (picture just outside, bezel and bars inside) gives 0/20 and 0/20. Nothing was tested between 0 and 0.2.
- Steep angle, cover 1.0: yaw 60 degrees gives 20/20 and 20/20 (median scores 0.94 and 0.97). Yaw 75 degrees gives 5/20 and 5/20 (scores up to 0.73).
- Background false positives: three single horse frames on the eagle background (dark monitor at 0.5, print at 0.3, moire at 0.6) were re-created with where_horse.py. In each, the horse box lies on the eagle below the object, not on the picture. In those scenes a "horse" came from the room material, not from the canary picture.

What must hold to be safely not found (0 of N), for both regions:
- the picture's width at most 0.2 of the crop's upright width. 0.3 also gave 0/20, but horse scores up to 0.46 were seen; 0.4 already gave 1/20;
- or the picture entirely outside the crop. As little as 20% of its width inside gave 19/20 (R1) and 16/20 (R2);
- or the screen dark or covered: 0/20 at cover 1.0.
An angle does not protect: 60 degrees was always found and 75 degrees was found in 5/20. R1 and R2 do not differ in these limits, because the crops have the same upright width. The difference is only that R2's crop reaches further above and below.

== 5. Monitor compared with print (b) ==
Within this model the two are not materially different. Thresholds are R1 0.6 (monitor) against 0.5 (print), and R2 0.6 against 0.7. Both drop sharply below 0.5-0.6. The print lacks emission effects only because I modelled none for it. The monitor-specific effects that matter are strong blur and moire, which I do not know on the headset.

== 6. What this shows and what it cannot ==
Shown (b): through the project's own crop, rotation, size limit, stretch and detector, this public picture is reliably labelled horse only when its width is at least about 0.6 of the crop's upright width (0.7 for R2 under most mild degradations). It is not labelled at 0.4 or less. Strong blur raises the need to 1.3 or more (R1) or beyond what I tested (R2). Moire bands as I modelled them suppress it completely at every tested size. A dark or covered screen gave no horse. But the picture is found at 60 degrees, and when only 20% of it is inside the crop. So "out of the cameras' view" for the first 14 s must mean wholly outside the crop, or dark or covered, or no more than 0.2 of the crop's width.

The band between "safely not found" (0.2) and "reliably found" (0.6) is narrow. A monitor on a desk that fills less of the view (the owner's option text: "from a desk it fills less of the view") will fall below 0.6 unless it is large or near.

Not shown, (c) not known on the headset:
- the scenes are synthetic, not the Frame's camera;
- nothing about the camera's exposure on an emissive screen, flicker or rolling bands, real moire (my moire depth and period are arbitrary, and so is its killing effect), focus at the sitting's distance, white balance, noise or compression;
- the camera's field of view, so I cannot turn a cover fraction into a monitor size or distance in metres;
- where the region lies relative to straight ahead (region.py:21-22 reads "Nothing here knows which way up the camera image is, or where "straight ahead" falls in it");
- whether the left camera sees the panel area at all;
- the glare patch and "without the bezel" were not measured.
Also from the documents (a): the application's wording asks for a print (guide.py:180-181), and row G8 asks for "no screen showing the Frame's output in the cameras' view". A monitor showing the public picture from another device is not the Frame's output, but whether that reading holds is for the owner and coordinator to decide, not this study.

## The agent's structured result

```json
{
 "key_points": [
  "(a) Camera half path: Frame BGR3 -> region.prepare: crop (region.py:186-187), INTER_AREA resize to longest side <= 960, never enlarged (region.py:188-190, convert.py:4,9), then a 90-degree clockwise turn after the resize (region.py:191-193) -> mobilenet-ssd STRETCHED to 300x300 (detection.py:97,151-152), network floor 0.25, NMS 0.45 (prototxt 3095,3100), threshold 0.5 (guided_run.py:68, detection.py:273,79) -> labels = sorted set of labels (frame.py:177); G8 counts 'horse' in labels (display_guide.py:63,478). Same code at the built commit 357b45b.",
  "(b) Both regions have the same upright crop width (1577 native px). R2's detector input is 714x960, stretched to 300x300, so the picture is widened 1.34 times relative to its height.",
  "(b) Positive control, monitor plain: horse found in at least 19/20 from cover 0.6 (picture width / crop upright width) in both regions; 0.5 gives 17/20 (R1) and 10/20 (R2); 0.4 gives 1/20 and 0/20.",
  "(b) Under yaw 30, tilt 5, clipped brightness, glare, bluish cast, blur sigma 6 and fine lines: R1 still needs 0.5-0.6, R2 needs 0.7. Blur sigma 14: R1 needs 1.3, R2 not reached by 1.3. Moire as modelled: 0/20 at every cover up to 1.15.",
  "(b) Print plain: R1 0.5, R2 0.7 (0.6 gives 18/20). Not materially different from the monitor in this model.",
  "(b) First part: dark screen 0/20 and covered screen 0/20 at cover 1.0. Safely not found (0/20, no horse score >= 0.25) at cover <= 0.2; 0.3 gave 0/20 but scores up to 0.46; 0.4 gave 1/20.",
  "(b) Side cut: as little as 20% of the picture's width inside the crop gave 19/20 (R1) and 16/20 (R2); picture fully outside the crop gave 0/20. Steep angle does not protect: yaw 60 gave 20/20, yaw 75 gave 5/20.",
  "(b) Room material can itself give a false horse: the giraffe seed picture alone was labelled horse at 0.99 and 1.00; three single eagle-background hits were boxes below the object, not on the picture. The person and giraffe seed pictures were therefore excluded from all scenes with an object.",
  "(c) Nothing about the headset camera's exposure, flicker, moire, focus, field of view or where the region lies is known; cover fractions cannot be turned into metres.",
  "Not measured (budget): glare patch and 'without bezel'. About 3040 detector runs in all (2942 kept). The harness refused the .md report file, so the report is returned as text; detector-study.json, tables.md and the scripts are in the scratchpad canary folder."
 ],
 "unsure": [
  "The degradation strengths (dim factor, glare, blur sigmas, moire depth and period) are my modelling choices; in particular the complete failure under moire depends on the 30% depth and 60 px period chosen and may be pessimistic or optimistic for a real screen.",
  "Thresholds rest on a coarse grid (0.7, 0.6, 0.5, 0.4) with 20 variations each; a step either way is within sampling noise, e.g. R1 at 0.5 passed in some degraded series (19/20) though plain gave 17/20.",
  "Between 0 and 0.2 of the picture inside the crop (side cut) nothing was tested; the safe side limit is stated only as 'wholly outside'.",
  "Degraded series did not test every cover above the first passing one (the walk went up from 0.6).",
  "The about-90 runs of the aborted first start are an estimate (log showed 82 completed, plus part of one more condition)."
 ]
}
```
