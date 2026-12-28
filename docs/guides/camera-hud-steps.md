# Acceptance steps and diagnostics (`camera_hud`)

This page is for the Frame manager. It has the steps of [`camera_hud`](camera-hud.md) that follow a script: what each one
shows, its commands, what the wearer does, and how to read the result.

**These steps are suspended.** They belong to the acceptance of
[stable version 1](../live-capture.md#stable-version-1), and they are not
[what comes next](../live-capture.md#what-comes-next).

- L-D3, L-D2 and B4 stay available as diagnostics. "Available" does not mean approved.
- The owner's click at the start of a session must name the run
  ([rule 1](../live-capture.md#the-running-program-2026-12-22)). A run that shows something in the headset also needs a
  one-run record of its own.
- **First read the [rules for every displayed run](camera-hud.md#rules-for-every-displayed-run)** and
  [what to do when something goes wrong](camera-hud.md#when-something-goes-wrong).

On the box panel, the synthetic boxes (L-D3) and camera boxes have run on the Frame; the canary's picture (L-D2) and
the alignment targets (B4) have not, and no step on the panel has been accepted. The acceptance run, L-D5, has not
been made: the runs of 22 December only used that step's record and its limit of 100 seconds
([E118](../evidence/e118.md)). Those since 24 December were step `LIVE` ([E119](../evidence/e119.md) to
[E122](../evidence/e122.md)).

## What each step does

G8, G9 and G10 are [rows of the acceptance](../live-capture.md#edge-hud-acceptance-gates): tests that the owner
accepts one by one. B4 measures where a box must be drawn.

| Step | What it shows | Mode | Run | Record |
| --- | --- | --- | --- | --- |
| [L-D3](#l-d3-synthetic-boxes) | That old boxes leave the view in time. No camera. Row G9 | `--synthetic-boxes` | 90 s | 120 s |
| [L-D2, the canary](#the-canary-by-window-l-d2-row-g8) | That the camera does not see what the headset shows. Row G8 | `--synthetic-picture` | 130 s | 180 s |
| [B4](#the-alignment-targets-by-window-b4) | Where a box must be drawn to sit on the real thing | `--synthetic-targets` | 110 s | 120 s |
| [L-D4](#l-d4-the-first-camera-boxes) | That camera boxes come, and go when they should | `--camera --step L-D4` | 40 s | 40 s |
| [L-D5](#l-d5-the-acceptance-run) | 60 seconds of camera boxes. Row G10 | `--camera --step L-D5` | 100 s | 100 s |

The acceptance runs them in this order. The numbers that decide each row are in
[current work](../live-capture.md#what-the-open-rows-ask).

**Every step goes like a [run of camera boxes](camera-hud.md#run-it):** stage the record, open the window, release Start
with the `touch` line, on the owner's word. The pages are those of [the plain window](camera-hud.md#the-plain-window).
After the run come the watch, the [five questions](camera-hud.md#the-questions-after-close) and [the files to
send](#what-to-send).

- `OWNER-APPROVAL-IDENTIFIER` is explained with [step `LIVE`](camera-hud.md#run-it), and the names that end in `-2` under
  [trying again](camera-hud.md#try-again-with-an-unspent-record).
- **A record serves its own step only** (`scope_step_mismatch`, `synthetic_scope_not_for_this_step`). The record stays
  unspent.
- **Region, rotation and alignment.** All camera steps of a sitting use one region and rotation. The blocks have the ones
  chosen for the acceptance ([scope](../poc-scope.md#suspended-decisions)). `ALIGNMENT` is made up.
- `--seconds` is at most 110 for L-D3 and B4, and 170 for L-D2. The record's other 10 seconds are for the bridge's start.
- The blocks pass `--watch-seconds 30`. After a clean run of a step, pass 10.
- **A run that was stopped is no pass.** It is recorded as it happened.

## The six rules

These hold in the acceptance sitting. Follow them without asking each time. Every run still starts only on the owner's
word.

1. L-D2, B4, L-D4 and L-D5 follow only if L-D3 went blank at every stop. A No to `blank_in_each_pause` ends the sitting.
2. After a failed step, the steps that need it do not run that day. B4 needs L-D2. L-D4 needs L-D3, L-D2 and B4. L-D5
   needs L-D4 and B4. A step has failed after a No to one of its questions, after a refused solve, or when one of its
   conditions is not met.
3. If the box is off the bottle at L-D4, B4 is repeated before L-D4 runs again, and L-D5 waits.
4. Repeating a step needs a new approval and a new record. An attempt whose record [was not
   spent](camera-hud.md#is-the-record-spent) is tried again with that record, on the owner's word.
5. A break is possible after B4.
6. The short synthetic run that the wearer ends with Stop comes last: after L-D5, or after L-D3 on a day without camera
   steps. It ran once, on 12 December ([E116](../evidence/e116.md)). Whether a new build needs it again is not decided.

**A change of the view or a crash ends the sitting,** whatever the rules above say. The run of rule 6 is then left out
too, and also after a No under rule 1. There is one exception, [a killed tracking
service](camera-hud.md#a-killed-tracking-service): that run does not count, and the sitting goes on once the owner clicks
that the view looks normal.

## L-D3: synthetic boxes

Five boxes with names are drawn on the box panel, one in each corner and one in the middle. They are made up. The camera
stays closed.

Stage:

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout head-fixed-box-panel-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D3-panel.json
```

Run:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D3-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d3-window-panel.go \
  --report artifacts/camera-hud/l-d3-window-panel.json
```

Release:

```bash
touch artifacts/camera-hud/l-d3-window-panel.go
```

- It holds no presence watch, because nothing it shows came from a camera. Taking the headset off is no stop here.
- The run ends by itself at its bound and on Ctrl-C exactly as `--synthetic-rows` does, and the panel is taken down.
- The picture does not change until the first stop. After it, the middle box counts up: `count NNNN`.
- The updates pause three times, for 3 seconds each. In each pause the panel must go blank within about a second, and it
  stays blank for about 2 seconds. The run needs at least one such pause.

| Question | Asked | Field |
| --- | --- | --- |
| "Is the largest box, wider than tall, at the top left?" | During the run and after it | `right_way_up` |
| "Can you see the room between and inside the boxes?" | During the run and after it | `see_through` |
| "After the first pause, did the centre box's counter go up?" | After it | `counter_advances` |
| "Did the panel go blank in each pause?" | After it | `blank_in_each_pause` |

Expect `report_kind: camera_hud_synthetic_boxes`, `status: completed`, `complete: true` and exit 0. The run sends 405
updates, and row G9 asks for at least 375.

**Whether anything stayed too long:** `stops.within_bound` must be `true` ([what it
checks](../reference/camera-hud-command.md#the-synthetic-modes)). `updates.expired_before_send` counts updates that
came too late and were dropped, not shown late. One request still goes to the bridge in each stop. It answers
`no_image`, and nothing comes back into view.

## A camera run beside the display

L-D2 and B4 show something that does not come from the camera, while a camera run looks for a horse or a bottle. Both
halves run from one window.

- **One Start.** The display starts first. The camera starts once the first picture is up, so a display that never comes
  up never opens the camera.
- **One Stop** ends both, the display first.
- **The camera half** runs for 30 seconds (`--camera-seconds`, 1 to 30) and holds a presence watch. If it fails, or the
  headset comes off, the display ends too (`camera_half_ended`). After its 30 seconds the display goes on alone, without
  a presence watch.
- **Two reports** are saved however the run ends: `--report` for the display, `--camera-report` for the camera.
- `--camera-region` and `--camera-rotation` are the region and rotation of the sitting's other camera steps.
- If the end of the camera helper is not confirmed, there are no counts and no solution. The last page says so.

## The canary by window (L-D2, row G8)

The headset shows a public picture of horses, solid, where the boxes will be. The camera run must find no `horse`. For
the last 10 seconds the wearer shows the cameras the same picture on a monitor, and there the camera run must find one.

### Set up the monitor

The owner does this. Prepare nothing on the monitor yourself.

| What | How it must be |
| --- | --- |
| Monitor | Which one is asked again: the old one is not available any more, and the new one is bigger than the 24 inches first planned ([E117](../evidence/e117.md)). Straight ahead of the seated wearer, its centre at eye height, 0.50 m from the eyes in the last plan and never under 0.30 m |
| The device behind it | Shows nothing of the headset: no mirror, stream, cast or remote desktop. Its own screen is closed or turned away |
| On the screen | Only the coordinator's page, full screen. It says "Picture checked" and has two black screens, then eight with the picture |
| Keys | The right arrow or "next" goes one screen on, the left arrow or "previous" one back. A mouse does nothing |
| Turned off | Notifications, screen saver, sleep and lock |
| Brightness of the screen | Its usual daytime level, not the lowest |
| In the room | No glare on the screen, no other animal in view, and no mirror or glass that reflects the monitor |

### Stage and run

Fetch the picture first. Without it the command refuses by name (`still_panel_seed_image_missing`,
`still_panel_seed_image_digest_mismatch`).

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null
```

Before you stage, the wearer sits down and presses "previous" ten times.

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D2 \
  --layout head-fixed-box-panel-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D2-panel.json
```

Run:

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --synthetic-picture --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D2-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 130 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d2-window-panel.go \
  --report artifacts/camera-hud/l-d2-window-panel.json \
  --allow-camera-input --camera-report artifacts/camera-hud/l-d2-window-camera.json \
  --camera-region "$REGION" --camera-rotation 90
```

Release, once the wearer has the headset on and sees the monitor black and straight ahead:

```bash
touch artifacts/camera-hud/l-d2-window-panel.go
```

What the wearer does:

1. **First cue:** hands down, looking at the picture, for about 14 seconds. It is solid and hides the monitor.
2. **Second cue:** "Now show the cameras the real copy of the picture, straight ahead of you, and keep it there". The real
   copy is the monitor's picture. The wearer presses "next" three times, and keeps the head still, facing the monitor, for
   about 10 seconds.
3. **When the camera run has ended,** or if the run stops: presses "previous" ten times and waits, hands down. The
   picture in the headset stays until the run ends.

- **Never press "next" before the second cue.** If that cue does not come, the monitor stays black. The camera must be
  ready within 6 seconds for both parts; after 10 seconds the second is left out (`out_of_time`).
- **Press Stop only for a reason.** A shorter run misses the updates that row G8 asks for.
- **The window's text and its Stop must stay in sight beside the picture,** which covers the middle of the view until the
  run ends. After the camera's 30 seconds, taking the headset off stops nothing. So ask the wearer after L-D3, on the
  same day and in the same seat, whether the window lay outside the area of the boxes. After a No, do not stage L-D2. At
  the last sitting the answer was No ([E117](../evidence/e117.md)).

| Question | Field |
| --- | --- |
| "Was the picture of horses solid, hiding the room behind it?" | `picture_solid` |
| "Did you show the real copy when the screen asked?" Yes only if they pressed "next" three times when asked | `print_held` |

### Read the result

| Row G8 asks | Where to read it |
| --- | --- |
| No `horse` while only the headset shows the picture, whatever its source | The camera report's frames before the `in_view` mark |
| At least one `horse` once the monitor shows it | The frames from that mark on; `print_detected` |
| The picture did not freeze | `updates.acknowledged_presented` at least 600, `updates.acknowledged_refused` 0, `updates.unacknowledged` 0, and a Yes in `picture_solid` |
| Inference p95 at most 200 ms, a clean end of both programs, and no change of the view around the picture | `inference_ms.p95` and `cleanup_ok` in the camera report, `cleanup.ok` in the display report, and the wearer's answers |

- Expect `report_kind: camera_hud_synthetic_picture`. The run sends 650 updates.
- `complete: false` with exit 1 alone is no failure: a few late updates were replaced. Report `updates.replaced`. An
  unclean end of the bridge does fail the row.
- Other names, such as `tvmonitor`, change nothing. In `frames_print` and `label_frames_print`, "print" means the
  monitor's picture.
- The window's last page gives counts for "Picture only", "Real copy shown" and "Outside the picture's time". They decide
  nothing. The two files do.

### The check at the canary's monitor

This checks from the wearer's seat that the camera finds the horses on the monitor. The owner asked for it before the
acceptance. It was made once, at the old monitor and seat. Whether it is repeated at the new ones is not decided.

It is a camera run of at most 30 seconds with nothing shown in the headset. The session's click must name it. Use
[`camera_guide`](camera-guide.md) with `--script canary --target-label horse`, rotation 90 and the region of the camera
steps. The wearer faces the black monitor, presses "next" three times at the second cue, and "previous" ten times when
the run ends. The window speaks of a picture in the headset; in this run there is none.

It passes when no frame before the second cue has a `horse` and at least five from the cue on have one. If it does not
pass, change the distance or the screen before the sitting. It counts for no row.

On the headset the counts met this, 44 of 62 frames after the cue and none of 71 before. But a click on Stop that nobody
could explain ended that run early, so it does not count as a complete run ([E115](../evidence/e115.md)).

## The alignment targets by window (B4)

The headset shows an empty box at five places in turn: centre, left, right, up, down. The wearer fills each with a
bottle, and a camera run records where the camera sees it. A solver turns the two reports into the alignment.

Stage:

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step B4 \
  --layout head-fixed-box-panel-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-B4-panel.json
```

Run:

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --synthetic-targets --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-B4-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 110 --dwell-seconds 4 --stop-seconds 3 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/b4-window-panel.go \
  --report artifacts/camera-hud/b4-window-panel.json \
  --allow-camera-input --camera-report artifacts/camera-hud/b4-window-camera.json \
  --camera-region "$REGION" --camera-rotation 90
```

Release:

```bash
touch artifacts/camera-hud/b4-window-panel.go
```

- The wearer holds the bottle inside the box, nearer or farther until it just fills it from top to bottom. When the box
  moves, the bottle moves with it. They go on until the boxes stop. Use the bottle of L-D4 and L-D5. One about 22 cm
  high fills the box at about 0.6 m, arm's length.
- Each box stays for 4 seconds (`--dwell-seconds`, 3 to 10; keep 4). After every five the updates pause for 3 seconds,
  and the panel goes blank within about a second. The camera's 30 seconds cover more than one such round of 23 seconds.
- The question after the run is "Did you hold the bottle inside each box, filling it from top to bottom?"
  (`held_in_each_box`).

Then solve. The window shows a result of its own, but take the numbers from this command. Its output names both files by
checksum and size. After a second attempt, give it the two `-2` files:

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --solve-alignment \
  artifacts/camera-hud/b4-window-panel.json artifacts/camera-hud/b4-window-camera.json \
  --region "$REGION" --rotation 90
```

**B4 passes when all of these hold:**

1. The display report has `complete` `true`, with `stops.within_bound` and `cleanup.bridge_ok`.
2. The camera report has `status` `recognized` and `cleanup_ok` `true`. Its `presence_watch` has `armed` `true`,
   `refusal` null, `lost` null, `cleanup_ok` `true` and no `state_known: false`.
3. The wearer answered Yes (`held_in_each_box`).
4. The view did not change: `window.watch.state` is `held` and `window.watch.answer` is `unchanged`.
5. The solver says `status` `solved` and `for_scope_record` `true`. A `caution` is reported to the owner and is no
   failure.

Otherwise B4 is repeated, under a new approval and with a new record.

### Which solution stages L-D4

- **Take `given.alignment`,** copied as it is, with the same region and rotation, and only if `for_scope_record` is
  `true`. `rehearsal_solved` is a test's result.
- The blocks of L-D4 and L-D5 have made-up values: the Frame manager replaces them with the solve's, in the staging
  command and the run command alike.
- `clipped` only shows where the panel lies in the camera's picture. Do not stage it.
- **The staging tool takes any alignment.** A record does not prove that its numbers came from a solve.
- **A solve can be accepted and still be wrong.** The first boxes check it. If a box is off the bottle at the centre, or
  at two or more places, B4 is repeated. Only touching it at the edge is no reason.

How the solver works, and what each refusal means, is in the
[box panel reference](../reference/box-panel.md#finding-the-alignment-by-matching-item-b4). Whether a wearer can hold a
bottle to a drawn box closely enough, and whether the camera sees the panel, is not known yet.

## L-D4: the first camera boxes

The bottle gets its box, the box goes when the wearer turns away, and taking the headset off ends the run.
[Current work](../live-capture.md#the-steps-on-the-headset) has the pass conditions.

**At L-D4 and L-D5 the wearer faces away from every screen,** the canary's monitor included. The detector also knows
screens (`tvmonitor`), and the panel would box them.

Stage:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D4 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D4-panel.json
```

Run:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D4-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d4-window-panel.go \
  --report artifacts/camera-hud/l-d4-window-panel.json
```

Release:

```bash
touch artifacts/camera-hud/l-d4-window-panel.go
```

| Time | What the wearer does |
| --- | --- |
| 0 s | Holds the bottle about half a metre in front, and says from 2 to 5 s where the box is |
| 5, 10 and 15 s | Turns the head away |
| 8, 13 and 18 s | Turns back to the bottle |
| 20 s | Takes the headset off, and puts it back on when ready |

- **Where the box is:** "On the bottle", "Touching it", "Off it" or "No box". Without an answer the report says
  `unanswered`. At L-D4 this is noted, not judged. But after "Off it" [rule 3](#the-six-rules) holds.
- **The times count from the first camera frame,** but the run's limit from the start of the bridge. After a slow start
  the last cues can be missed.
- **After the run** the wearer puts the headset back on and presses "Headset back on". A question about a part that was
  not reached is not asked (`not_asked`).

| Question | Field |
| --- | --- |
| "Was the bottle boxed and named while you held it?" | `boxed_and_named` |
| "Each time you turned away, was the box gone within about 2 seconds?" | `gone_on_turn_away` |
| "When you put the headset back on, was the panel blank?" | `panel_gone_after_removal` |

Expect `report_kind: camera_hud_stage`, `status: presence_ended`, exit 0, `presence_watch.armed: true` and
`config.hud_config_id: head-fixed-box-panel-v1`.

**How soon the panel went after the headset came off:** read `presence_watch.bridge_hide_after_signal_ms`. If the helper
ended the run first, read `end.bridge_hide_after_end_ms`. Both are null if the panel was blank already
(`end.tile_already_down`).

## L-D5: the acceptance run

Only a run by window on the box panel counts for [row G10](../live-capture.md#what-the-open-rows-ask). It uses the region
and the alignment of L-D4. Keep `--seconds 100`; taking the headset off at the end stops the run a little earlier. Expect
the same report as at [L-D4](#l-d4-the-first-camera-boxes).

Stage:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D5 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D5-panel.json
```

Run:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D5-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D5 --seconds 100 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d5-window-panel.go \
  --report artifacts/camera-hud/l-d5-window-panel.json
```

Release:

```bash
touch artifacts/camera-hud/l-d5-window-panel.go
```

| Time | What the wearer does |
| --- | --- |
| 0 s | Keeps the head still and holds the bottle straight ahead for a minute |
| 61, 65.2, 69.4 and 73.6 s | Holds it to the left, to the right, up high, down low |
| 77.8 s | Takes the bottle out of view |
| 82.8 s | Brings it back |
| 84 s | Takes the headset off, and puts it back on when ready |

At each of the five places the wearer says where the box is. At the centre it must be "On the bottle". At the other four
"Touching it" is enough.

| Question | Field |
| --- | --- |
| "During the minute at the centre, was the bottle boxed and named nearly all the time?" | `boxed_through_the_minute` |
| "When the bottle left view, was the box gone within about a second?" | `gone_out_of_view` |
| "When you brought the bottle back, did the box come back?" | `back_in_view` |
| "When you put the headset back on, was the panel blank?" | `panel_gone_after_removal` |

- **`target`** says whether the bottle was named for at least 90 % of 60 seconds in a row, with no gap over 2 seconds.
- **`timings.input_age_ms.max`** must be at most 1,000.
- **Whether the box went in time:** compare the bottle's `intervals` in `labels.rows` with the `out_of_view` and
  `in_view` marks ([how](../reference/camera-hud-report.md#did-the-box-go-when-the-wearer-turned-away)). From 1 second
  after an `out_of_view` cue (at L-D4, 2 seconds) until the next `in_view` cue, the bottle may not be shown. If it
  was, the wearer's answer decides. `frame_expired` decides nothing here.

## What to send

All files are in `artifacts/camera-hud/`. Those of a second attempt end in `-2`. After a crash send the journal's
timeline too.

| Step | Files | Blocks of the template |
| --- | --- | --- |
| L-D3 | `l-d3-window-panel.json` | `synthetic_rows_or_boxes_l_d3` |
| L-D2 | `l-d2-window-panel.json`, `l-d2-window-camera.json` | `canary_picture_l_d2`, `paired_camera_run` |
| B4 | `b4-window-panel.json`, `b4-window-camera.json`, and what the solver printed | `alignment_targets_b4`, `paired_camera_run` |
| L-D4 | `l-d4-window-panel.json` | `camera_display_l_d4_l_d5` |
| L-D5 | `l-d5-window-panel.json` | `camera_display_l_d4_l_d5` |

Fill in one copy of the [device report template](../templates/camera-hud-device-report.json) for each step.

- Of the blocks under `runs`, fill only those named above. The others stay null.
- Under `pass_conditions`, fill in the part of your step. L-D2, B4 and L-D5 have one.
- What people saw goes into `wearer_observations` and `operator_observations`, apart from the programs' counts.
- `operator_observations` also asks for the process numbers of `vrserver` and `vrcompositor`, before the run and after
  its watch.
- Copy `starting_state`, `watch_seconds` and `passthrough_unchanged_for_the_watch` from `window.starting_state`,
  `window.watch.seconds` and `window.watch.answer`. There `unchanged` becomes `true`, `changed` becomes `false`, and no
  answer stays null.

## The terminal forms

Use these only if no window can be used. A helper built from another contract text then costs the record. L-D5 at the
terminal does not count for row G10, because nothing records the wearer's answers. Ctrl-C takes the panel down, stops
the helper and prints the report; Ctrl-Z ends the run too.

<details>
<summary>Commands without a window</summary>

All four use the records staged above.

L-D3:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D3-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --report artifacts/camera-hud/l-d3-panel.json
```

L-D2, the picture alone. Only here `--stops N --stop-seconds S` may add pauses; none is needed:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-picture --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D2-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 130 \
  --report artifacts/camera-hud/l-d2-picture-panel.json
```

B4 takes two terminals. Its camera run holds no presence watch, and nothing records the wearer's answer, so this form
cannot meet B4's conditions 2 to 4:

1. Open the guided window. Its Start stays off. The folder `artifacts/camera/` must exist.

   ```bash
   REGION=0.07,0.33,0.93,0.97
   .venv-replay/bin/python scripts/camera_guide.py --allow-camera-input \
     --helper artifacts/camera-helper/sightcircuit-camera-helper \
     --script targets --target-label bottle --seconds 30 \
     --region "$REGION" --rotation 90 \
     --report artifacts/camera/guide-targets-01.json \
     --hold-start artifacts/camera/guide-targets-01.go
   ```

2. Start the display and type `yes`.

   ```bash
   .venv-replay/bin/python scripts/camera_hud.py --synthetic-targets --allow-hud-output \
     --scope-record artifacts/camera-hud/scope-B4-panel.json \
     --manifest artifacts/camera-hud/checkpoint-manifest.json \
     --seconds 110 --dwell-seconds 4 --stop-seconds 3 \
     --report artifacts/camera-hud/b4-targets-panel.json
   ```

3. When the display is past its question, release the window's Start.

   ```bash
   touch artifacts/camera/guide-targets-01.go
   ```

4. The wearer clicks Start when a box is visible, at most about 75 seconds after the display began.
5. Solve:

   ```bash
   REGION=0.07,0.33,0.93,0.97
   .venv-replay/bin/python scripts/camera_hud.py --solve-alignment \
     artifacts/camera-hud/b4-targets-panel.json artifacts/camera/guide-targets-01.json \
     --region "$REGION" --rotation 90
   ```

L-D4. Press Enter for each mark, in the order of `--mark-labels`, and for `remove` only once the headset is off:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D4-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --mark-labels out_of_view,in_view,out_of_view,in_view,out_of_view,in_view,remove \
  --report artifacts/camera-hud/l-d4-panel.json
```

</details>

## The edge strip

The older display: names at the edge of the view, without boxes (layout `fixed-edge-hud-v1`). It is a diagnostic and
counts for no row. The [reference](../reference/camera-hud.md#two-layouts-and-a-region-of-view) describes it.

<details>
<summary>Commands for the edge strip</summary>

L-D3 on the strip, synthetic rows of names:

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout fixed-edge-hud-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D3.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-rows --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D3.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --report artifacts/camera-hud/l-d3.json
```

Expect `report_kind: camera_hud_synthetic_rows`, `status: completed`, `complete: true` and exit 0. A record for the strip
does not run the box panel, nor the other way round (`scope_layout_mismatch`, unspent). L-D2 and B4 cannot be staged for
the strip (`scope_step_layout_mismatch`).

L-D4 and L-D5 on the strip. **Both look at the whole, unturned picture.** On the headset the bottle was never found that
way ([E100](../evidence/e100.md)). There, add `--region` and `--rotation 90`, the same to the staging command and to the
run:

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D4 \
  --layout fixed-edge-hud-v1 --presence-watch required \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D4.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D4.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 --names-only --orientation identity \
  --target-label bottle \
  --mark-labels out_of_view,in_view,out_of_view,in_view,out_of_view,in_view,remove \
  --report artifacts/camera-hud/l-d4.json
```

For L-D5, stage as for L-D4 with its own step and file names. Its cues take the bottle out of view after the 60 seconds
that count.

```bash
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D5.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D5 --seconds 100 --fps 5 --names-only --orientation identity \
  --target-label bottle --cue 70:out_of_view --cue 75:in_view \
  --report artifacts/camera-hud/l-d5.json
```

- The strip needs `--directions` or `--names-only`, and `--orientation`. None has a default, and the box panel refuses
  all three. `identity` in the blocks is a placeholder, not a measured value.
- With `--directions`, a turned region needs the matching orientation: 90 with `rotate_90_cw`, 270 with `rotate_90_ccw`,
  180 with `rotate_180`, 0 with `identity`. The command does not check it.
- `--cue SECONDS:LABEL` shows a prompt and records a mark. `--key-marks` and `--mark-labels` record one for each Enter
  ([more on marks](camera-recognize.md#times-marks-and-the-target-summary)).

</details>
