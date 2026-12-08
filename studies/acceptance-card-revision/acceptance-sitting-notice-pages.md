# The acceptance sitting: the notice pages as the code shows them at the pin

For the Frame manager's reference, with the card `acceptance-sitting-card.md`. The owner reads each page in the headset window; you do not read them out unless the owner asks. Each text below is the window's notice page exactly as the code at main 6268a6f (the code of `779f0e76767c9c8f356990fae70d338829fa856e`; the commits between change documents only) produced it in the cloud rehearsal of 2026-12-08, on a fake OpenVR runtime with a fake camera helper, with the card's commands and the region `0.07,0.33,0.93,0.97`. Not a measurement on the Frame.

Under the text of the last page the window shows one line about Start: "Start is off until the Frame manager says go. Please wait" until the release; then "The Frame manager has said go. You can start in N s", then "... You can start now". A page not yet scrolled to its end shows a line asking for that ("Scroll to the end of the notice to go on").

## L-D3, the synthetic boxes (`camera_hud --synthetic-boxes --window`)

### Notice 1 of 1 (1039 characters)

```text
camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the headset, for the bounds shown below. In any scheduled pause the panel must go blank within about a second. The largest box, which is wider than tall, should appear at the top left. No camera is opened and nothing is detected. Nothing is saved but the report of counts and timings, printed on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks. Pressing Start starts this one run; it is not an approval and creates no scope record.

The headset shows five named boxes on a see-through panel, with pauses in which it goes blank. Two questions can be answered during the run, and all four are asked after it. Press Stop at any passthrough change, any green input, or if you want to stop.

Bounds: 90 seconds, 5 updates a second, no camera.
```

## L-D2, the canary (`camera_hud --synthetic-picture --window`)

### Notice 1 of 2 (1157 characters)

```text
sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Press Next to read the next page.

Bounds of this run: 130 seconds, 5 updates a second, picture darknet-horses, 0 scheduled pauses. Bounds of the camera run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0.
```

### Notice 2 of 2 (2034 characters)

```text
camera_hud --synthetic-picture: shows a public test picture on a panel in the middle of the view in the headset, for the bounds shown below, and the picture is gone about a second after its updates stop, at the end or in any scheduled pause. The picture is opaque and covers the middle of the view, about 62 degrees wide, so the wearer sits for this run. It is a public test picture from the project's evaluation set and comes from no camera. A camera run of the kind the previous page calls a recognition command runs beside it: it starts once the picture is up, shows nothing in the headset, and nothing it detects is shown in this window until both runs have ended. Nothing is saved but two reports: this run's report of counts, timings and which picture was shown, together with any counts worked out from the camera run, printed on this terminal and written to the file you named with --report; and the camera run's report, as the previous page describes it for a recognition command, written to the file you named with --camera-report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks. Pressing Start starts this run and, once the picture is up, the camera run; it is not an approval and creates no scope record.

Stay seated. The headset shows a picture of horses over the middle of your view; a camera run without display starts once the picture is up. The screen says what to do: first hands down, looking at the picture; then show the cameras the real copy of the picture. The camera run ends after about 30 seconds and the picture stays until the run ends. Two questions follow the run. Press Stop at any passthrough change, any green input, or if you want to stop. Stop ends both runs.

Bounds of this run: 130 seconds, 5 updates a second, picture darknet-horses, 0 scheduled pauses. Bounds of the camera run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0.
```

## B4, the alignment targets (`camera_hud --synthetic-targets --window`)

### Notice 1 of 2 (1113 characters)

```text
sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Press Next to read the next page.

Bounds of this run: 110 seconds, 5 updates a second. Bounds of the camera run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0.
```

### Notice 2 of 2 (2008 characters)

```text
camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of the view in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, then again after a pause in which the panel must go blank within about a second. The wearer holds the bottle in the box, nearer or farther until it just fills the box from top to bottom, and moves it when the box moves. The boxes are drawn here and come from no camera. A camera run of the kind the previous page calls a recognition command runs beside it: it starts once the first box is up, shows nothing in the headset, and nothing it detects is shown in this window until both runs have ended. Nothing is saved but two reports: this run's report of counts and timings, together with any alignment result worked out from the two runs, printed on this terminal and written to the file you named with --report; and the camera run's report, as the previous page describes it for a recognition command, written to the file you named with --camera-report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks. Pressing Start starts this run and, once the first box is up, the camera run; it is not an approval and creates no scope record.

The headset shows a box at five places in turn; a camera run without display starts once the first box is up. Hold the bottle inside each box, nearer or farther until it just fills it from top to bottom, and move it when the box moves. The camera run ends after about 30 seconds; keep holding until the boxes stop. One question follows the run, then the alignment's numbers. Press Stop at any passthrough change, any green input, or if you want to stop. Stop ends both runs.

Bounds of this run: 110 seconds, 5 updates a second. Bounds of the camera run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0.
```

## L-D4, the first camera boxes (`camera_hud --camera --step L-D4 --window`)

### Notice 1 of 2 (1015 characters)

```text
sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Press Next to read the next page.

Bounds: 200 frames, 40 seconds, 5 frames a second, cameras 0.
```

### Notice 2 of 2 (1221 characters)

```text
camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle of the view in the headset, for the bounds shown below. A box sits on its object only while the head is still; it trails when the head turns. A box is taken down about one second after the camera frame it came from unless a newer frame shows it again. The panel shows no camera image. The command saves no image; its report holds counts, labels, timings and format metadata, printed on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks. Pressing Start starts this one run; it is not an approval and creates no scope record.

Hold the bottle in front of you. The headset draws a box with a name around it; say where it is with the buttons. The screen says when to turn your head away and back, three times, and when to take the headset off at the end. Three questions follow the run. Press Stop at any passthrough change, any green input, or if you want to stop.

Bounds: 200 frames, 40 seconds, 5 frames a second, cameras 0.
```

## L-D5, the 60-second acceptance (`camera_hud --camera --step L-D5 --window`)

### Notice 1 of 2 (1016 characters)

```text
sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Press Next to read the next page.

Bounds: 500 frames, 100 seconds, 5 frames a second, cameras 0.
```

### Notice 2 of 2 (1213 characters)

```text
camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle of the view in the headset, for the bounds shown below. A box sits on its object only while the head is still; it trails when the head turns. A box is taken down about one second after the camera frame it came from unless a newer frame shows it again. The panel shows no camera image. The command saves no image; its report holds counts, labels, timings and format metadata, printed on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks. Pressing Start starts this one run; it is not an approval and creates no scope record.

Keep your head still. Hold the bottle straight ahead for a minute, then at four more places the screen names, then out of view and back, then take the headset off. At each place, say where the box is with the buttons. Four questions follow the run. Press Stop at any passthrough change, any green input, or if you want to stop.

Bounds: 500 frames, 100 seconds, 5 frames a second, cameras 0.
```

## The Stop run (`camera_hud --synthetic-boxes --window`, staged as L-D3, 60 s, one pause)

### Notice 1 of 1 (1039 characters)

```text
camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the headset, for the bounds shown below. In any scheduled pause the panel must go blank within about a second. The largest box, which is wider than tall, should appear at the top left. No camera is opened and nothing is detected. Nothing is saved but the report of counts and timings, printed on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks. Pressing Start starts this one run; it is not an approval and creates no scope record.

The headset shows five named boxes on a see-through panel, with pauses in which it goes blank. Two questions can be answered during the run, and all four are asked after it. Press Stop at any passthrough change, any green input, or if you want to stop.

Bounds: 60 seconds, 5 updates a second, no camera.
```
