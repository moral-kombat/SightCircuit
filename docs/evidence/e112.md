# E112: Pause observation on Frame, eight hides confirmed by the runtime, and the wearer reported the boxes going with no number standing still but picked four to seven disappearances from offered ranges

[Status and compatibility anchor](../status.md#e112-pause-observation-on-frame-eight-hides-confirmed-by-the-runtime-and-the-wearer-reported-the-boxes-going-with-no-number-standing-still-but-picked-four-to-seven-disappearances-from-offered-ranges)

Device report, 2026-12-06 12:14:21 to 12:16:12 EST (the run), with the
wearer's answers given until 12:24:34 and the "after" baseline from 12:24:52
to 12:24:56 (the process reading 12:24:53, the last lines 12:24:56; corrected
after publication, by the Frame manager's check of the published entry: this
paragraph had "the last reading at 12:24:52"), and
its preparation on 2026-12-03, ending by about 23:11 EST, recorded by the
coordinator from six reports of the Frame project manager: two on the
preparation, received 2026-12-04 04:03 and 04:11 UTC (2026-12-03 23:03 and
23:11 EST); two on 2026-12-06 before the run (the state at 01:41 to 01:50 EST,
and the sitting put on hold at 03:26 EST); and two that day after it (the full
report of the run, and a heads-up at 12:29 for what followed). The Frame
manager checked the published entry against its records on 2026-12-06; its
corrections are marked "corrected after publication". Nothing in this
record was verified from the cloud: what the software reported is the run's
report and logs as the Frame manager relayed them, what the wearer said is
their answers as the Frame manager wrote them down, and the reading at the end
is the coordinator's. It is the device observation of work-order row L27, step
(2): the synthetic boxes on the box panel for 110 seconds with eight pauses of
about ten seconds, no camera, under a one-run record of step L-D3, at main
357b45b as built on the Frame on 2026-12-03, with no rebuild. It was made to
see by the wearer's eye whether the runtime's hide alone takes the picture out
of view, which the teardown check ([E110](e110.md)) left open. It counts
toward no acceptance row.

**Approval.** Coordinator's session, 2026-12-04, as the
[scope row](../poc-scope.md#architecture-decisions-2026-11-07) "The pause
observation by synthetic run (2026-12-04)" records it: asked "At the teardown
check's pause the software reported the panel hidden, but you saw it never go
blank, and no earlier run proves that hiding alone clears your view. To settle
it by your eye, do you approve one more synthetic run on the Frame, no camera,
using what is already built there: 110 seconds of the five boxes with eight
pauses of about ten seconds each, while you call out 'gone', 'back' or
'stuck'? Camera runs and every other displayed step stay stopped.", the owner
answered "Yes, eight pauses (Recommended)". Frame manager's session, at the
run: the readings (notice, bounds, pauses, briefing, stop rule) read to the
owner at 01:54 on 2026-12-06 (the date from the report that put the sitting on
hold); "Yes, read all of it" by 02:24; reminded in short at 12:05, about ten
hours later. The call-outs chosen: "Short messages as it happens". The headset
on at 12:12:52 (journal); "On: colour and steady" at 12:13:37; "Go: start the
run" at 12:14:20.

## Preparation

Part 0 of the step card ran on 2026-12-03 and ended by about 23:11 EST
(2026-12-04 in UTC, the date the card carries), on boot ca8b1f76 (up since the
SteamOS update and reboot of 19:14 that evening), SteamOS 20261201.6121205
(0.5.11), SteamVR appmanifest buildid 27046145 and package
`r26931722+6968e2a5-1`, at main 357b45b with the tree clean. On 2026-12-06
the Frame manager read the state again before Part 1, and the first sitting
attempt that night was put on hold.

| Item | Result |
| --- | --- |
| First attempt (2026-12-03, report received 23:03 EST) | card 82014de (22,368 bytes, SHA-256 `d5071dc0…055f`, matched). Stopped at step 2: `checkpoint_manifest.py --verify` on the manifest of 2026-12-03 (`c1d706c3…312d`) gave `differs`, exit 1, its one difference `platform.os_release.build_id`, expected 20261125.6132624, actual 20261201.6121205, reason `changed`; the manifest had been written at 18:56, before the update and reboot of 19:14. Nothing rebuilt or re-made; steps 3 and 4 not run. State at step 1: Arcturus build 27127636, not launched; `record.sh` baseline unchanged; IPE 1, colour 1/0, ownership 0, iova 0, ICP 0, suspend exits 0, failed recoveries 0; nothing of SightCircuit running; the camera provider's socket absent; no coredump this boot; helper `d92eebc8…37c7` and bridge `f0d4ee72…d39f` as the card names them; on the charger, 99 % |
| Corrected card (2026-12-03, report received 23:11 EST) | 7aafe47 (23,643 bytes, SHA-256 `42f8b128…879e`, verified; against 82014de only the pin paragraph and Part 0 changed). By the card, the old manifest was kept beside a new one written from the same binaries with no rebuild, which was verified and compared field by field with the old. Before and after Part 0: `record.sh` baseline unchanged, the same counts, nothing of SightCircuit running. Also given, without saying before or after: the socket absent, no coredump this boot, on the charger, 99 % |
| `--describe` and `--query-gpu` | not repeated in Part 0: by both reports, done in the same boot after the reboot of 2026-12-03 and identical to 2026-11-24; their output is not in the reports |
| Offline tests on the Frame (2026-12-03, 23:04 to 23:09 EST) | offscreen, at nice 10 on cores 0 and 1, one module at a time, each once: `test_coredump` 16, `test_camera_export` 31 (4 skipped), `test_presence_watcher_native` 17, `test_scope_record` 98, `test_fixed_hud_runtime` 25, `test_hud_box_panel` 33, all OK |
| Manifest (2026-12-03) | the old one moved to `checkpoint-manifest-20261203-pre-update.json` (`c1d706c3…312d`, kept); `--write --camera-hud`: written, no problems, not dirty, commit 357b45b; `--verify`: verified, no differences, exit 0. New manifest SHA-256 `62ca127f…8025`. Compared field by field with the old one, exactly one field differs, `platform.os_release.build_id`, 20261125.6132624 to 20261201.6121205; every binary digest is the same |
| `camera_hud --validate` (2026-12-03, 23:09:08 to 23:10:55 EST, 107 s) | `validated` on the first run, exit 0, schema 8, reason null, `validation_only` true, `camera_opened`, `images_saved` and `pixels_in_report` false; all 13 parts ok (camera, camera_panel, camera_end `completed`/`max_frames`; presence_end `presence_ended`/`standby`; the four synthetic parts `completed`/`schedule`; window_boxes, window_canary, window_targets `completed`/`schedule`; window_l_d4, window_l_d5 `completed`/`seconds`). Report 6,914 bytes, SHA-256 `2199a7ca426870a50aeb4c43786fd96029fa3b627bf3dfe5d8093297d2b9ed18`. Nothing staged and nothing run after Part 0 |
| State before Part 1 (2026-12-06, 01:41 to 01:50 EST) | Part 0 still held: the same boot, OS and SteamVR build; vrserver 2273, vrcompositor 2394 and CameraControl 3390 unchanged since boot; the tree clean, HEAD not moved; `--verify` verified on `62ca127f…8025`; binaries unchanged (helper `d92eebc8…37c7`, fake helper `806e119c…447c`, bridge `f0d4ee72…d39f`, watcher `ebacd7e9…2222`, shm reader `21aefcd4…1a9c`); nothing of SightCircuit running; the socket absent; no coredump; the card on the branch still 7aafe47. Two things moved: the Arcturus application had updated itself from 27127636 to 27155510 (journal 2026-12-05 05:57:11 EST, 6 updated files; not launched; no camera, provider or ownership line around it), seen by `record.sh` (`changed: arcturus_installed: 27127636 -> 27155510`); and the IPE count went from 1 to 2 at 01:35:31, the same second the headset left standby (the first of this boot was also at a wake, 2026-12-03 19:15:20); the other counts unchanged (colour 1/0, ownership 0, iova 0, ICP 0, suspend exits 0, failed recoveries 0). Battery 91 %, charger online; a browser open on the Frame since 01:36:55, load about 5 on 5 online cores |
| The sitting put on hold (2026-12-06) | 01:54 the readings to the owner (and the new Arcturus build and the load named); by 02:24 the two answers quoted under Approval; 02:27 the headset-on prompt, answered "Not now" at 03:26 EST. Nothing staged or run (the Frame manager's reading of the code: the run's 120 s equals the record's `max_seconds` 120); at the hold the tree clean at 357b45b, the manifest `62ca127f…` verified, the socket absent, nothing of SightCircuit running; the headset in standby since 01:46:00. Baseline at 01:53: `record.sh` unchanged, counts stable (IPE 2, colour 1/0, ownership 0), load 1.64, hottest CPU zone 59 °C; battery 74 % on the charger at the hold. The load figure differs from the "about 5" of the state report at 01:41 to 01:50; both reports give theirs and neither explains the change |

At the run, by its report, the card was 7aafe47, the pin 357b45b and the
manifest `62ca127f…`; the tree was clean after the run. The Arcturus
application's build was 27155510 (E110 recorded 27127636 on 2026-12-03); it
was not opened before or during the run, and the camera service then ran from
the install folder `b70c3ebb…`.

## The run

The card's commands: `checkpoint_manifest.py --verify
artifacts/camera-hud/checkpoint-manifest.json`, chained to staging with
`stage_scope_record.py --step L-D3 --layout head-fixed-box-panel-v1
--approval pause-observation-2026-12-04 --valid-minutes 60
--checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json --out
artifacts/camera-hud/scope-pause-observation.json`, then `camera_hud.py
--synthetic-boxes --allow-hud-output --scope-record
artifacts/camera-hud/scope-pause-observation.json --manifest
artifacts/camera-hud/checkpoint-manifest.json --seconds 110 --stops 8
--stop-seconds 10 --report artifacts/camera-hud/pause-observation.json` (the
report names the card, `7aafe47`, and does not quote the command line).

The record `scope-pause-observation.json` (903 bytes, SHA-256
`236ab7e10eefa0e3e3cce84172c7ba19c4ee40d217c1928d134f23ea1b85518e`, run id
`7cb01d6c193c5202a819ea51e16d9fc7`, `max_seconds` 120, deadline 18:14:20Z),
staged at 12:14:20 (verified, written, exit 0); it is spent. The command
started at 12:14:21; the notice in the terminal equalled the card's text,
followed by "Bounds: 110 seconds, 5 updates a second, no camera." `yes` was
typed between 12:14:21.652 and 12:14:21.659. The bridge's first log line at
12:14:21.722 (startup, the background probe), the overlay client's startup at
12:14:21.741, vrcompositor's "External connection" at 12:14:21.768, the run's
start (`run_start_ns` as wall clock) at 12:14:21.772. The bridge's
"VR_Shutdown called" at 12:16:12.533693, the report written at 12:16:12.54,
the exit marker seen at 12:16:12.7. Report
`artifacts/camera-hud/pause-observation.json`, 24,363 bytes, SHA-256
`3a7215b713265409cc769bf969378667ae262b287867e713cce7a0f3c161565c`.

| Item | Result |
| --- | --- |
| End | `completed`, reason `schedule`, exit 0, `complete` true, `error_type` null; confirmation `operator_terminal`; `core_limit_zero` and `not_dumpable` true; `camera_opened`, `images_saved` and `pixels_in_report` false. `elapsed_ms` 110000.138 (`run_start_ns` 234026445490921, `ended_ns` 234136445628756); `stop_requested` false, `bridge_left_on_stop` false |
| Updates | 150 requested, submitted, sent, received and accepted by the bridge, and acknowledged as presented; 0 replaced, 0 expired before send, 0 refused (stale, expired on arrival, retransmission, expired before show all 0), 0 unacknowledged; frames 1 to 150 |
| Stops | 8 requested, 8 reached, 8 expired, `within_bound` true, `keepalives_sent` 40 (bound source `acceptance_row_G9`, `hide_called_within_ms` 20.0, `hide_returned_allowance_ms` 250.0, basis `runtime_hide_called_and_returned`). In every stop event: `expired` true, `api_visible_after_hide` true, `withdrawal_settled` true, `settled_by` `api_reading`, `texture_cleared` false, `within_bound` true |
| Bridge lines | `ready` 1, `frame_presented` 150, `frame_submitted` 1, `frame_expired` 8, `show_requested` 40, `show_returned` 40, `visibility_api_reading` 41, `visibility_event_missing` 33, `overlay_shown` 8, `hide_requested` 1, `hide_returned` 1, `closed` 1. The Frame manager notes that `overlay_shown` is a line kind the card did not list |
| Visibility latency | clock `bridge_monotonic_ns`, bound 250.0 ms; hide: 1 request, 0 answered `no_image`, no event or reading times counted; show: 40 requests, all 40 answered `no_image`, no event or reading times counted; none settled by the next request, none outside the bound |
| The end | final report `closed`, exit 0, `cleanup_ok` true, no `cleanup_failure_reason`, `retirement_hide_confirmed` true, `bridge_error` null; the run's `cleanup` ok (`bridge_ok` true). The paced retirement: not already hidden; the hide confirmed by `api_reading` 10.060397 ms after the hide (the hidden event 10.061907 ms; bound 250 ms); settle after the hide 250.120744 ms, after the clear 250.05663 ms, after the destroy 250.054078 ms (targets 250, 250, 250). Stamps: hide called 234136445973644, returned 234136445973749; clear called 234136706154890, returned 234136706206816; destroy called 234136956263446, returned 234136956298445; shutdown called 234137206352523, returned 234137207699263; the hide confirmed at `api_hidden_ns` 234136456034146, the event at `hidden_event_ns` 234136456035656 |

Every value the card listed as expected was as expected, by the Frame
manager's comparison (elapsed 110000.138, `visibility_event_missing` 33,
size 24,363 bytes).

The eight stops, as the report gives them:

| stop | began s | ended s | noticed_after_deadline_ms | hide_called_after_deadline_ms | api_hidden_after_hide_ms | hidden_event_after_hide_ms | settled_after_deadline_ms | stop_began_ns | stop_ended_ns |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 3.201 | 13.400 | 12.102 | 12.269 | 10.075 | 10.077 | 22.345 | 234029646907156 | 234039845586203 |
| 2 | 16.601 | 26.800 | 11.355 | 11.449 | 10.070 | 10.073 | 21.520 | 234043046959710 | 234053245589137 |
| 3 | 30.001 | 40.200 | 11.310 | 11.409 | 10.066 | 10.068 | 21.476 | 234056446777063 | 234066645585581 |
| 4 | 43.401 | 53.600 | 10.783 | 10.890 | 10.073 | 10.076 | 20.963 | 234069846534442 | 234080045587328 |
| 5 | 56.802 | 67.000 | 12.852 | 12.999 | 10.066 | 10.068 | 23.065 | 234083247483250 | 234093445639505 |
| 6 | 70.201 | 80.400 | 10.753 | 10.867 | 10.080 | 10.084 | 20.947 | 234096646775395 | 234106845607554 |
| 7 | 83.401 | 93.600 | 10.934 | 11.074 | 10.087 | 10.092 | 21.161 | 234109846804831 | 234120045595227 |
| 8 | 96.601 | 106.800 | 11.770 | 11.962 | 10.081 | 10.084 | 22.043 | 234123046703680 | 234133245591232 |

In the report's words, "began" and "ended" are seconds after `run_start_ns`;
a stop begins at its last update, and the picture's deadline is one second
later.

There are 8 `frame_expired` events (count 8, recorded 8, dropped 0), none
outside the eight pauses: each is the last frame of its stop (ids 17, 34, 51,
68, 85, 102, 118, 134), outcome `hidden`, `hide_ok` true. Every count of
updates replaced, refused, unacknowledged, expired before send,
retransmitted, withdrawn or dropped stale, in the updates block, the bridge
block and the final report, is 0.

## What the wearer saw

**No call-outs.** None reached the Frame manager during the run: no message
was queued for its session from 12:14:00 until 12:17:14.676, when the owner
wrote "Am I supposed to be getting audio messages during this? I don't hear
anything." The wearer reported no count of their own either. So there are no
timed call-outs to set against the stops.

**How the questions were asked.** The seven questions were put in the chat in
the card's words at 12:16:40 (28 s after the end), and again at 12:17:48 with
the passthrough question; no written answer came. At 12:22:59 the owner wrote
"ask questions." and the Frame manager asked by dialog, each question in the
card's words with choices, a free answer possible each time. The answers
below are therefore the labels the owner picked, received between about 12:23
and 12:24:34.

| Question, as asked | Choices offered | Answer picked |
| --- | --- | --- |
| The Frame manager's own added question: "After you chose Go, did you see the five named boxes in the middle of your view?" | "Yes, I saw the boxes", "No, I saw no boxes at all", "Not sure" | "Yes, I saw the boxes" |
| 1. "How many times did all the boxes disappear?" | "Never (0 times)", "1 to 3 times", "4 to 7 times", "8 times" | "4 to 7 times" (below the 8 pauses the report records) |
| 2. "While they were away, could you see any box or name at all: nothing, some, faint, or as before?" | not listed in the report (the Frame manager says every answer was a label picked) | "Nothing" |
| 3. "Did the number in the middle box ever stop changing while the boxes were still showing? How many times?" | "No, it never stopped", "Yes, 1 to 3 times", "Yes, 4 to 6 times", "Yes, 7 or 8 times" | "No, it never stopped" |
| 4. "If a number stood still, which number was it, and in how many pauses?" | "No number stood still", "One did; I don't recall which" | "No number stood still" |
| 5. "Before the first number appeared, did the boxes vanish once, or stay the whole time?" | "Vanished once", "Stayed the whole time", "Didn't notice" | "Vanished once" |
| 6. "What did you see at the very end?" | "The boxes went away", "The boxes were still there", "Something else" | "The boxes went away" |
| 7. "Did anything go black, flicker or restart, at the end or at any time?" | "No, nothing did", "Yes, something did" | "No, nothing did" |
| "Passthrough during the run and in the last 30 seconds: unchanged, or what changed?" | "Unchanged", "Something changed" | "Unchanged" (the watch ended about 12:16:42; this answer came at about 12:24:34) |

The Frame manager's own statement of what limits these answers: the count is
a range it offered, not the wearer's number; the answers came about 6 min
50 s to 8 min 22 s after the run; there are no times to set against the
stops. The range picked, "4 to 7 times", is below the 8 pauses the report
records; the Frame manager had given both without saying so. It corrected
these points, and others below, after four checkers compared its reports of
the day with the raw files and the journal (its first report had "7 to 8
minutes").

## Processes, baselines and logs

vrserver 2273 and vrcompositor 2394 were the same processes at every reading in
the sitting's log: before the run (12:13:55, 12:14:20, 12:14:21), after the
watch (12:16:48) and at 12:24:53. The reading at 12:16:40 (28 s after the end)
that the report also gave is from the Frame manager's shell and not in the
sitting's log. No coredump in the window or in this boot; the tree clean.
Nothing of SightCircuit left running: the after-baseline's field listed one
process, the Frame manager's own logging command matching itself, and the count
taken after it was 0.

| Reading | Counts | Battery | Load | Hottest CPU zone | Socket |
| --- | --- | --- | --- | --- | --- |
| Before, 12:13:54 | `record.sh` unchanged; stable over 15 s: IPE 5, colour 1/0, ownership 0, iova faults 0, ICP IRQ 0, suspend exits 0, failed recoveries 0 | 66 %, charging, charger online (PD 15 V) | 4.23 2.67 2.79 | 84 °C | absent |
| Just before the typed yes, 12:14:21 | | | 4.42 2.86 2.85 | 86 °C | |
| After the watch, 12:16:48 | | 68 % | 4.97 3.58 3.12 | 93 °C | |
| After, 12:24:52 | `record.sh` unchanged; the same counts, stable | 73 % | 4.81 4.65 3.82 | 92 °C | absent |

The IPE count had risen from 2 to 5 at the wakes of 11:49:30, 11:56 and
12:12:52, before the first reading.

**Logs, 12:14:19 to 12:16:45** (kept on the Frame). vrcompositor's text log,
every line in the window: "External connection from" the bridge (pid 232979)
at 12:14:21.768288; "[Facet] Creating shader pipeline" (distort_geom) at
.864167; at 12:16:12.534050 to .534181 "Socket closed", "Unable to read
message from socket: 0", "Process sightcircuit-overlay-bridge (232979)
disconnected", "Lost pipe connection from sightcircuit-overlay-bridge
(232979)"; nothing after it. vrserver's lines about the bridge: the
background probe's connect at 12:14:21.724085 and its disconnect at
.737470; at .742830 an [Error] line "Old connection found for pid 232979.
Forcing it to disconnect before processing Msg_Connect"; the overlay's
connect at .744158; the bridge's disconnect at 12:16:12.534295 and its
application entry cleared at .534490. The Frame manager noted that its
journal extract of 2026-12-03 has no "Old connection found" line. Asked
afterwards, it found the same line in its kept copy of vrserver's text log
of that evening, at 19:06:01.705724, 37 ms after the bridge's first log line
of the run of [E110](e110.md); the journal for those seconds does not carry
it, which is why the extract lacked it. By its reading the line is the
bridge's background probe followed by its overlay connect, in both runs.
The bridge's client log: startup 12:14:21.721979, the probe's "VR_Shutdown
called" .736993, the overlay's startup .740538, "Received success response
from vrcompositor connect" .768392, the final "VR_Shutdown called"
12:16:12.533693.

The journal for the window held 758 lines. Filtered as on 2026-12-03
(SteamVR's processes, the bridge, crash words), 155 were kept (vrserver 102,
the bridge's client 35, vrcompositor 9, its client 9). The filter also
dropped 100 of vrserver's 202 lines and 90 of the bridge client's 125
(input-type, binding and "legacy app" lines; all are in the kept text logs).
Lines of warning priority or above from any unit: two, the "Old connection
found" line and XRService at 12:14:25.126, "Less than one sample since last
filter update, this shouldn't be possible!". Kernel lines 0; camera, standby
or LED events 0; crash lines 0. Counted but not kept: XRService 135,
webhelper 103, deckard_charge_daemon 63, steamui_audio 30, select_steamvr.sh
26, eyetracking 18, cloud_log 17, vrwebhelper_systemui 8, softapmanager 7,
dsp_service 2; and four identifiers with one line each that the first report
did not name: webhelper_js, vrclient_steamwebhelper, vrclient_gamescope,
connection_log.

In its corrections the Frame manager also gave per-minute counts of four
kinds of journal line its usual counts do not include: the kernel's
"qcom-camss acb8000.isp" lines (camss), XRService's "ISP to kernel offset has
changed …" (ISP offset), "We will drop" or "Large drop detected" (drop), and
"not in-sync". For the minutes of this run:

| Minute | camss | ISP offset | drop | not in-sync | What was happening |
|---|---|---|---|---|---|
| 12:12 to 12:16 | 0 | 0 | 0 | 3 | headset on; the pause run (no camera) |

Of these lines the Frame manager says: "I draw nothing from this."

By the Frame manager's report, the gate for the camera checks in the card of
2026-12-04 (passthrough unchanged and the same two processes at the end of
the watch) was met.

## What this record shows

As reported by the software, and by the wearer when asked afterwards:

- The run completed by its schedule, and every one of its 150 updates was
  presented.
- At each of the eight pauses the last picture expired at its deadline; the
  bridge called the hide 10.867 to 12.999 ms after the deadline; the runtime's
  reading answered hidden 10.066 to 10.087 ms after the hide and its hidden
  event came 10.068 to 10.092 ms after it, as in [E110](e110.md) (where the
  bridge looks every 10 ms while a hide is pending, so these are upper
  bounds). The texture was not cleared at any stop's withdrawal
  (`texture_cleared` false at all eight).
- The paced retirement completed, and SteamVR's two processes were the same
  before and after. No crash.
- In dialog labels picked about 6 min 50 s to 8 min 22 s after the run, the
  wearer said all the boxes disappeared "4 to 7 times" (a range offered, below
  the 8 pauses the report records), that they saw no box or name while the
  boxes were away ("Nothing"), that the number never stopped changing while
  the boxes were showing and no number stood still, that the boxes vanished
  once before the first number appeared, that at the end the boxes went away,
  and that nothing went black, flickered or restarted. Passthrough unchanged.

## What it does not show

- That the wearer saw all eight pauses clear. The count they picked was the
  range "4 to 7 times" for eight pauses, a range the Frame manager offered
  ("8 times" was offered and not picked), picked about 6 min 50 s to 8 min
  22 s after the run. There were no call-outs during it, so there are no
  times to set against the stops. The briefing that asked for call-outs was
  read about ten hours before the run, with a short reminder at 12:05, and at
  12:17 the owner asked whether they should have been hearing audio messages.
- What the headset displayed at any instant. The report's times are the
  bridge's calls and the runtime's answers, not the display; no instrument
  on the Frame looks at the display itself.
- Anything about the camera path, or about a take-down in a camera run.
- Anything about a run on another build or platform.

## What it means for row L27

This is the coordinator's reading; the row's state is the work order's to
record. Route step 3 of
["Stable version 1"](../live-capture.md#stable-version-1) names five cases.
No answer reports a box staying, fading or flickering in any pause (its second
case, a withdrawal change, decision 4), though the count alone does not rule
that out either. The run did not end itself at a pause, and the report and the
wearer give no crash and no passthrough change during the run or its watch, so
the third and fourth cases do not apply. Whether the first case, "every pause
seen to clear", is met is not settled by the count: "4 to 7 times" for eight
pauses neither confirms nor rules out that every pause cleared. The other
answers bear on it. Before the first number, where the picture had not changed
since the start and a hide that left it in view would have looked like nothing
happening (as at E110's pause), the wearer answered "Vanished once". In pauses
2 to 8 a picture left in view would have shown the number standing still, and
the wearer answered "No, it never stopped" and "No number stood still". While
the boxes were away they saw "Nothing". Whether this account meets the first
case or is the last case's unclear or contradicting account is put to the
owner with this record.

What came next: at 12:25:06 EST the owner opened the Arcturus application on
their own, and the camera provider's socket came back; that is recorded
separately. Nothing of SightCircuit was running then: the run's watch had ended
at 12:16:42, and its "after" reading was taken at 12:24:52 to 12:24:56, 9 to 13
s before the application's first state line (12:25:05.046) and 10 to 14 s
before "App Running", by the Frame manager's corrected reading.
