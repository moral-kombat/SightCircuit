# What the window shows, to compare (rehearsal of the wide-region positions card)

Cloud rehearsal, 2026-12-06, at the pin 357b45b (S/widepos/tree), offscreen, fake-backend helper under the real one's
name (62 x 32 frames, a synthetic scene; nothing here is a Frame measurement). The card's window block was run
unchanged (`scripts/camera_guide.py` with the card's arguments, through `drive.py`, which only presses buttons).
Times are seconds from the window's opening (its first screen's own clock, `hold_opened_ns`). Log: main.jsonl.

How the driver differs from a person: it clicks each button the moment it becomes live (a person reads first and
takes longer); it ran the card's touch block from a second process at 20 s; it clicked Start 1.2 s after the
release (E105: 15.2 s); it answered the watch at 10.0 s and pressed Close as soon as it was live. The guard
(1.2 s), the notice's 5 s dwell, the 600 s hold bound, the 10 s watch and the 3 s close wait were the product's own
and were not shortened. The window was the offscreen platform's "maximized" 640 x 480; on the Frame it is
maximized on the desktop, so the wrapping differs and nothing scrolls the notice (the product keeps the notice whole).

Buttons are "dead" (shown, greyed, a click does nothing) or "live". A screen's buttons sit in the upper or lower
band in turn (they move between screens on purpose).

### starting_state (from 0.03 s)

Shown, top to bottom:

> Before we start
>
> What do you see in the headset right now?
>

Buttons at 0.03 s: [Colour, stable] dead, [Something else] dead
- 1.27 s: buttons [Colour, stable] live, [Something else] live; changing lines: What do you see in the headset right now?
- **1.27 s: click** {"button": "Colour, stable", "phase_after": "plan"}

### plan (from 1.29 s)

Shown, top to bottom:

> What will happen
>
> This run takes about 30 seconds. No click is needed after Start.
> 
> The screen shows where to hold the bottle: centre, left, right, up, down, each for about 4 seconds.
> 
> Then it asks you to take the bottle out of view.
>

Buttons at 1.29 s: [Next] dead
- 2.53 s: buttons [Next] live; changing lines: 
- **2.54 s: click** {"button": "Next", "phase_after": "notice"}

### notice (from 2.55 s)

Shown, top to bottom:

> Please read
>
> sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step.
>
> At most 30 seconds and 150 frames, 5 frames a second, the left camera.
>
> Looking for: bottle. Guide: positions.
>
> The report will be saved to: artifacts/camera/wide-region-positions-01.json
>
> Clicking Start starts this one run. It is a start, not an approval: the run was approved before this window was opened.
>
> Have the bottle in your hand when you click Start.
>
> Start is off until the Frame manager says go. Please wait
>

Buttons at 2.55 s: [Start] dead, [Cancel] dead
- 3.77 s: buttons [Start] dead, [Cancel] live; changing lines: At most 30 seconds and 150 frames, 5 frames a second, the left camera. | Looking for: bottle. Guide: positions. | The report will be saved to: artifacts/camera/wide-region-positions-01.json | Clicking Start starts this one run. It is a start, not an approval: the run was approved before this window was opened. | Have the bottle in your hand when you click Start. | Start is off until the Frame manager says go. Please wait
- **20.01 s: touch_block_run** {"cmd": "touch artifacts/camera/wide-region-positions-01.go", "exit": 0, "out": ""}
- 20.17 s: buttons [Start] dead, [Cancel] live; changing lines: At most 30 seconds and 150 frames, 5 frames a second, the left camera. | Looking for: bottle. Guide: positions. | The report will be saved to: artifacts/camera/wide-region-positions-01.json | Clicking Start starts this one run. It is a start, not an approval: the run was approved before this window was opened. | Have the bottle in your hand when you click Start. | The Frame manager has said go. You can start in 2 s
- 20.43 s: buttons [Start] dead, [Cancel] live; changing lines: At most 30 seconds and 150 frames, 5 frames a second, the left camera. | Looking for: bottle. Guide: positions. | The report will be saved to: artifacts/camera/wide-region-positions-01.json | Clicking Start starts this one run. It is a start, not an approval: the run was approved before this window was opened. | Have the bottle in your hand when you click Start. | The Frame manager has said go. You can start in 1 s
- 21.37 s: buttons [Start] live, [Cancel] live; changing lines: At most 30 seconds and 150 frames, 5 frames a second, the left camera. | Looking for: bottle. Guide: positions. | The report will be saved to: artifacts/camera/wide-region-positions-01.json | Clicking Start starts this one run. It is a start, not an approval: the run was approved before this window was opened. | Have the bottle in your hand when you click Start. | The Frame manager has said go. You can start now
- **21.37 s: click** {"button": "Start", "phase_after": "run"}
- **21.72 s: helper_process_seen** {"pid": 3680, "cmd": "python -I -c ...exec_helper (the helper's launcher)"}
- **21.77 s: guide_ready** {"ready_after_start_ms": 357.5}
- **21.77 s: mark** {"step": 1, "label": "centre", "after_start_ms": 396.4}
- **25.77 s: mark** {"step": 2, "label": "left", "after_start_ms": 4397.2}
- **29.83 s: mark** {"step": 3, "label": "right", "after_start_ms": 8447.2}
- **33.87 s: mark** {"step": 4, "label": "up", "after_start_ms": 12496.8}
- **37.93 s: mark** {"step": 5, "label": "down", "after_start_ms": 16547.0}
- **41.93 s: mark** {"step": 6, "label": "out_of_view", "after_start_ms": 20547.1}
- **44.97 s: guide_finished** {}

### run (from 21.39 s)

Each distinct screen (step line | time line | instruction | detail; buttons). Not text, so not listed: a drawn
picture (a yellow dot in a rounded box with an arrow towards the place; for out of view a dashed crossed circle;
after the last step a tick; while starting, three moving dots) and a progress bar filling over each step's 4 s.

- 21.39 s: Step 1 of 6 | Time left: 30 s | Starting the camera reader. Please wait | Waiting 0 s; [Stop] dead
- 21.77 s: Step 1 of 6 | Time left: 30 s | Hold the bottle in the centre of your view; [Stop] dead
- 22.43 s: Step 1 of 6 | Time left: 29 s | Hold the bottle in the centre of your view; [Stop] dead
- 22.63 s: Step 1 of 6 | Time left: 29 s | Hold the bottle in the centre of your view; [Stop] live
- 23.43 s: Step 1 of 6 | Time left: 28 s | Hold the bottle in the centre of your view; [Stop] live
- 24.43 s: Step 1 of 6 | Time left: 27 s | Hold the bottle in the centre of your view; [Stop] live
- 25.43 s: Step 1 of 6 | Time left: 26 s | Hold the bottle in the centre of your view; [Stop] live
- 25.77 s: Step 2 of 6 | Time left: 26 s | Hold the bottle to your left; [Stop] live
- 26.43 s: Step 2 of 6 | Time left: 25 s | Hold the bottle to your left; [Stop] live
- 27.43 s: Step 2 of 6 | Time left: 24 s | Hold the bottle to your left; [Stop] live
- 28.43 s: Step 2 of 6 | Time left: 23 s | Hold the bottle to your left; [Stop] live
- 29.43 s: Step 2 of 6 | Time left: 22 s | Hold the bottle to your left; [Stop] live
- 29.83 s: Step 3 of 6 | Time left: 22 s | Hold the bottle to your right; [Stop] live
- 30.43 s: Step 3 of 6 | Time left: 21 s | Hold the bottle to your right; [Stop] live
- 31.43 s: Step 3 of 6 | Time left: 20 s | Hold the bottle to your right; [Stop] live
- 32.43 s: Step 3 of 6 | Time left: 19 s | Hold the bottle to your right; [Stop] live
- 33.43 s: Step 3 of 6 | Time left: 18 s | Hold the bottle to your right; [Stop] live
- 33.87 s: Step 4 of 6 | Time left: 18 s | Hold the bottle up high; [Stop] live
- 34.43 s: Step 4 of 6 | Time left: 17 s | Hold the bottle up high; [Stop] live
- 35.43 s: Step 4 of 6 | Time left: 16 s | Hold the bottle up high; [Stop] live
- 36.43 s: Step 4 of 6 | Time left: 15 s | Hold the bottle up high; [Stop] live
- 37.43 s: Step 4 of 6 | Time left: 14 s | Hold the bottle up high; [Stop] live
- 37.93 s: Step 5 of 6 | Time left: 14 s | Hold the bottle down low; [Stop] live
- 38.43 s: Step 5 of 6 | Time left: 13 s | Hold the bottle down low; [Stop] live
- 39.43 s: Step 5 of 6 | Time left: 12 s | Hold the bottle down low; [Stop] live
- 40.43 s: Step 5 of 6 | Time left: 11 s | Hold the bottle down low; [Stop] live
- 41.43 s: Step 5 of 6 | Time left: 10 s | Hold the bottle down low; [Stop] live
- 41.93 s: Step 6 of 6 | Time left: 10 s | Take the bottle out of view; [Stop] live
- 42.43 s: Step 6 of 6 | Time left: 9 s | Take the bottle out of view; [Stop] live
- 43.43 s: Step 6 of 6 | Time left: 8 s | Take the bottle out of view; [Stop] live
- 44.43 s: Step 6 of 6 | Time left: 7 s | Take the bottle out of view; [Stop] live
- 44.97 s: Step 6 of 6 | Time left: 7 s | That is all. The run ends by itself; [Stop] live
- 45.43 s: Step 6 of 6 | Time left: 6 s | That is all. The run ends by itself; [Stop] live
- 46.43 s: Step 6 of 6 | Time left: 5 s | That is all. The run ends by itself; [Stop] live
- 47.43 s: Step 6 of 6 | Time left: 4 s | That is all. The run ends by itself; [Stop] live
- 48.43 s: Step 6 of 6 | Time left: 3 s | That is all. The run ends by itself; [Stop] live
- 49.43 s: Step 6 of 6 | Time left: 2 s | That is all. The run ends by itself; [Stop] live
- 50.43 s: Step 6 of 6 | Time left: 1 s | That is all. The run ends by itself; [Stop] live
- 51.43 s: Step 6 of 6 | Time left: 0 s | That is all. The run ends by itself; [Stop] live

### watch (from 51.64 s)

Shown, top to bottom:

> Watch the passthrough
>
> Look around. Is the view through the headset the same as before the run?
>
> 10
>
> Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
>

Buttons at 51.64 s: [Something changed] dead, [Passthrough unchanged] dead
- 52.67 s: buttons [Something changed] dead, [Passthrough unchanged] dead; changing lines: 9 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 52.87 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 9 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 53.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 8 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 54.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 7 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 55.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 6 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 56.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 5 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 57.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 4 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 58.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 3 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 59.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 2 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 60.67 s: buttons [Something changed] live, [Passthrough unchanged] dead; changing lines: 1 | Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0
- 61.67 s: buttons [Something changed] live, [Passthrough unchanged] live; changing lines: 0 | The watch is over. Choose one
- **61.69 s: click** {"button": "Passthrough unchanged", "phase_after": "result"}

### result (from 61.69 s)

Shown, top to bottom:

> Result
>
> The run finished on its bound.
> 150 frames were looked at.
> bottle seen in 18 of 20 seconds while it was held in view.
> centre: bottle in 8 of 20 frames; in the image: down 8.
> left: bottle in 6 of 20 frames; in the image: down 6.
> right: bottle in 9 of 20 frames; in the image: down 9.
> up: bottle in 7 of 20 frames; in the image: down 7.
> down: bottle in 8 of 20 frames; in the image: down 8.
> Image sides are the camera image's as exported, which may not be yours.
> Detection time, 95th percentile: 42 ms.
>
> Report saved to: artifacts/camera/wide-region-positions-01.json
>
> You can close in 3 s
>

Buttons at 61.69 s: [Close] dead
- 62.73 s: buttons [Close] dead; changing lines: Report saved to: artifacts/camera/wide-region-positions-01.json | You can close in 2 s
- 63.73 s: buttons [Close] dead; changing lines: Report saved to: artifacts/camera/wide-region-positions-01.json | You can close in 1 s
- 64.73 s: buttons [Close] live; changing lines: Report saved to: artifacts/camera/wide-region-positions-01.json
- **64.73 s: click** {"button": "Close", "phase_after": "result"}
- **64.74 s: command_exit** {"code": 0, "helpers_seen": 1}

## What the Frame manager's terminal shows

Nothing at all while the window is open (stderr empty, no stdout until the window closes). After Close the command
prints the whole report as indented JSON (camera_guide.py:1680): in this rehearsal 9,669 lines, 213,440 bytes,
identical byte for byte to the saved report (`cmp` exit 0). It scrolls far past any terminal. It holds the helper's
absolute path (`capture.helper.path`) and the report's relative path (`camera_data.report_path`), the export
notice's and consent statement's sentences, and every per-frame record (labels, boxes). Then the prompt returns;
the command's exit code is not printed. A run that is refused before the window prints a 213-line JSON report
and opens nothing.

## The other ends (screens that differ)

- "Something else": result page "Not started, because the view was not colour and stable. Nothing was launched.
  Tell the Frame manager." / "Report saved to: artifacts/camera/wide-region-positions-02.json"; Close after 3 s.
- Cancel on the notice page (live 1.2 s after the page appears, even while Start is held): "Not started. Nothing
  was launched." / "Report saved to: ...-03.json".
- The hold not released (bound shortened to 30 s in the driver only): at the bound the notice page gives way to
  "Not started: the Frame manager did not say go in time. Nothing was launched. Tell the Frame manager."
- Stop during the run: the run screen shows "Stopping. Please wait" for under 0.1 s, then the watch as above, then
  "The run was stopped." with the counts so far and "Steps not reached: right, up, down, out_of_view."
- Stop after "That is all. The run ends by itself" (as in E105): "The run was stopped." and all five places'
  lines; no "Steps not reached".
- "Something changed": "Please confirm" / "You said the passthrough picture changed." with [Go back] [Confirm]
  (both dead 1.2 s); after Confirm the result page is the same as an unchanged run's: nothing on it mentions the
  change.
- Helper launched but no frame read (the first attempt here, without XDG_RUNTIME_DIR): straight from the run screen
  to "The run did not work: error (helper_exit_code)." / "No camera frame was read." / "Tell the Frame manager.";
  no watch is asked.
