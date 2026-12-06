# The Stop run: design, card block, expected output and cloud rehearsal

Coordinator's working paper, 2026-12-06. Nothing here touched the headset. Each claim is marked:
**read** (code or documents, file:line; code at main 6589156 unless it says 357b45b), **ran** (run by me on the
fake OpenVR runtime in this container, offscreen), or **not known on the headset**.

The build question. For this run's path the two builds are the same code (**read**: `git diff --stat 357b45b 6589156`
over `sightcircuit/ scripts/ tools/` touches only `camera/first_use.py`, `camera/recognition_report.py`,
`commands/camera_hud.py` (camera validation counts and a docstring), `commands/camera_recognize.py`,
`commands/generate_status.py`, `hud/camera_stage.py` and `sources/camera_helper.py`. None of `hud/display_window.py`,
`hud/display_guide.py`, `hud/synthetic_rows.py`, `hud/synthetic_boxes.py`, `runtime/scope.py`,
`scripts/stage_scope_record.py`, the bridge's sources or the window worker changed). Main moved to ad48f89 while I
worked (the evidence pull request, from another session); `git diff --stat 6589156 ad48f89 -- sightcircuit scripts tools`
is empty, so this holds for it too (**read**). The bridge fix of row L28, which is not on main, would change the
bridge; if decision 9 picks a build with it, this rehearsal is repeated on that build.

## 1. What the code does for a run ended by the window's Stop

### The record

- Step names: `STEPS = {"L-D3": (SYNTHETIC, 120), "L-D4": (CAMERA_LEFT, 40), "L-D5": (CAMERA_LEFT, 100), "B4":
  (SYNTHETIC, 120), "L-D2": (SYNTHETIC, 180)}` (**read**, `sightcircuit/runtime/scope.py:102-103`). There is no
  step for a Stop run; the staging tool refuses any other name (`--step` has `choices=sorted(scope.STEPS)`,
  `scripts/stage_scope_record.py:81`). Of the three synthetic steps only L-D3 names the five boxes: a B4 record runs
  only the targets and an L-D2 record only the picture (`camera_hud.py:2050-2058`, `make_scope`, step chosen by the
  mode). So the Stop run is staged as **`--step L-D3`** with its own approval identifier.
- The record has **no stops field** and no seconds of its own beyond `max_seconds` (**read**, `FIELDS`,
  `scope.py:113-115`). `--max-seconds` exists (`stage_scope_record.py:88-89`) and may be lowered from the step's
  120 s (`scope.py:770-771`). A synthetic boxes run asks the record for its `--seconds` plus 10 s
  (`SYNTHETIC_ALLOWANCE_SECONDS = 10`, `camera_hud.py:172`; `seconds=args.seconds + SYNTHETIC_ALLOWANCE_SECONDS`,
  `camera_hud.py:2057`), and a run over the record's `max_seconds` is refused before the record is spent
  (`scope_duration_over_record`, `scope.py:646-647`).
- What the record enforces at Start, in order, all before it is spent (`_checks`, `scope.py:612-668`): runner,
  source `synthetic`, step L-D3 matching the mode, the layout `head-fixed-box-panel-v1` by object and digest, no
  region/rotation/alignment/presence watch, `seconds + 10 <= max_seconds`, created not in the future, not expired,
  deadline within 240 min, the run ending before the deadline, the checkout's commit, the manifest's digest and that
  the manifest verifies. Then the ledger entry spends it (`_verify`, `scope.py:602-610`).
- **Spent by a Stop: yes, always once Start was granted.** The record is spent at Start (the window's worker
  verifies and consumes it before launching the bridge; `display_window.py:20-23`); a Stop at any later moment
  leaves it spent (**ran**: `scope_record.consumed` true and the ledger entry present in all 18 Stop or bound
  attempts below, including the Stop pressed before the bridge had shown anything).
- **Fewer pauses under L-D3: accepted by the record, which knows nothing of pauses; refused for zero pauses by the
  command line.** `--synthetic-boxes` with `--stops 0` is a usage error before anything is read
  (`synthetic_boxes_need_a_stop`, `camera_hud.py:1949-1952`; `synthetic_boxes.py:47-51`), exit 2, nothing opened
  (**ran**, t357: `camera_hud.py: error: synthetic_boxes_need_a_stop ...`, exit 2). `--stops 1` is accepted
  (`synthetic_rows.schedule`, `synthetic_rows.py:96-125`: 0 to 8 stops, 2 to 10 s each, each segment at least 1 s of
  updates) (**ran**).

### The schedule of `--seconds 60 --stops 1 --stop-seconds 3`

(**read**, `synthetic_rows.py:96-125`; `synthetic_boxes.py:55-62`; **ran**, confirmed by the presented counts)
285 updates at 5 a second in two segments of 143 and 142. Updates 1 to 143 show the five boxes with their names
(0 to 28.4 s after the first box). The pause begins at update 143; the panel is hidden when that update's deadline
passes, 1 s later (about 29.4 s); the next update comes 3 s after the pause began (about 31.4 s). From update 144 on
the centre box's name is the update's number, `count 0144`, `count 0145`, ... (`synthetic_boxes.py:55-58`), so count
N is shown about (N-1)/5 + 3 s after the first box: `count 0150` at about 32.8 s, the last, `count 0285`, at about
59.8 s; the run ends on its schedule at 60 s (exit 0, `completed`/`schedule`). The client's own bound is 70 s.

### The pages after Stop, and what each asks

(**read**, `display_window.py`; **ran**, every attempt below met exactly these pages)

1. **The run page** offers Stop from the moment it appears (`show_phase(PHASE_RUN)` offers `TEXT_STOP`,
   `display_window.py:355-358`), but no button counts for `GUARD_MS = 1200` ms after it appears
   (`camera/guide.py:108`). Pressing Stop: `request_stop` disables Stop and the answer buttons, shows "Stopping.
   Please wait" and stops the worker (`display_window.py:652-662`). The run's driver ends on the stop, the client takes
   the panel down and the bridge retires (below); the worker's report becomes `cancelled`/`stop_button`
   (`camera_hud.py:492-493`).
2. **The panel question** ("The run could not confirm that the panel was taken down. Is it gone from the headset?",
   `display_window.py:110`) comes only if the report does not confirm the cleanup (`pages_after_run`,
   `display_window.py:804-807`, `cleanup_confirmed` `display_guide.py:290-293`). Never met in rehearsal
   (`window.panel_gone` null in all attempts).
3. **The questions page**, "Before the watch: what did you see?", always for the boxes flow
   (`after_run`, `display_window.py:810-813`), with all four questions and Next (`display_window.py:362-365`); Next is
   not held until all are answered, so a question can be left `unanswered` (**ran**, b1 and b2). The four
   (`display_guide.py:74-78`): "Is the largest box, wider than tall, at the top left?" (`right_way_up`); "Can you see
   the room between and inside the boxes?" (`see_through`); "After the first pause, did the centre box's counter go
   up?" (`counter_advances`); "Did the panel go blank in each pause?" (`blank_in_each_pause`). For the boxes flow
   every question is "asked" whatever was reached (`asked`, `display_guide.py:346-350`), so after a Stop before the
   pause the last two are still asked.
4. **The watch** (`--watch-seconds 30`): "Look around. Is the view through the headset the same as before the run?",
   started after `run_end`, held through 30 s, then "Passthrough unchanged" / "Something changed"
   (`display_window.py:366-375`). It applies because the record was spent (`display_possible`,
   `display_guide.py:279-287`), also after a Stop before anything was shown (**ran**, b2).
5. **The result page**: "The run was stopped with Stop. The display was taken down." (`result_text`,
   `display_window.py:157-168`; "taken down" only when the cleanup is confirmed), then Close. For an end on the bound:
   "The run ended on its bound. The display was taken down."

### What the reports record

(**read** and **ran**; field names as `extract_sitting.py` prints them)

- `status` `cancelled`, `reason` `stop_button`, `command.exit_code` 1, the process's exit code 1; `complete` false;
  `window.ended_by` `stop_button`; `end.stop_requested` true; `end.bridge_left_on_stop` false when the bridge had
  started showing (true only when the Stop came while the bridge was still starting: **ran**, b2,
  `synthetic_rows.py:294-299`); `end.ended_ns` and `end.elapsed_ms` (when the driver ended on the stop; the press
  itself is not in the report: `window_block` has no stop time, `display_guide.py:395-416`; in rehearsal the driver's
  end came 4 to 6 ms after the press).
- "Which half ended": the boxes have no camera half; `window.paired` is null.
- Cleanup and retirement: `cleanup.ok` and `cleanup.bridge_ok` true; `bridge.forced_termination` false,
  `bridge.worker_exit_code` 0; the bridge's final report: `exit_code` 0, `cleanup_ok` true,
  `overlay_retirement_attempted` true, `retirement_hide_confirmed` true, hide/clear/destroy returned ok,
  `runtime_shutdown_returned` true, with the retirement's times. The Stop's own take-down shows as `bridge.take_downs`
  1 and `bridge.lines.hide_requested` 1; the retirement then hides again and confirms.
- The scope record block: `status` `granted`, `consumed` true, `step` L-D3, `approval` as staged.
- The window block: `final_answers`, `watch.state`/`answer`, `panel_gone` null, `start_hold`, `first_presented_ns`.

## 2. The design

**The shortest honest form**: one pause is the fewest the command allows; with it the window's four questions all
have a truthful answer, the counter gives the wearer a silent cue, and the Stop falls on boxes that are visibly live
(a frozen panel would show a count that does not change). `--seconds 60` keeps it "about a minute" as the owner's
option text said, and gives a window of about 27 s for the press after the cue, so a late press is unlikely.

- Record: `--step L-D3 --max-seconds 70 --approval acceptance-sitting-stop-run --valid-minutes 60`. The 70 s is
  the run's 60 s plus the 10 s the client asks for; it makes the record useless for anything longer (an L-D3 window of
  90 s typed with this record is refused unspent: **ran**, t357 r1, `refused`, `command.refusal`
  `scope_duration_over_record`, `consumed` false, `watch.state` `run_not_started`).
- Run: `--synthetic-boxes --seconds 60 --stops 1 --stop-seconds 3 --window --watch-seconds 30`.
- **The cue**: press Stop **once the centre box shows `count 0150` or a higher number**. In time that is about 33 s
  after the boxes appear, after the panel has gone blank once (about 29 to 31 s) and come back with the count. Any
  press from `count 0144` to about `count 0280` ends the run by Stop while boxes are shown.
- **Too early, boxes shown, before the pause** (the centre box still shows its name): still an end by Stop with
  boxes shown, which is what the owner asked to see; the two pause questions are then answered No (the wearer saw no
  pause and no count) and are not read as failures. The extraction shows `end_against_the_pauses`
  `before_the_first_pause`.
- **Inside the pause** (panel blank): an end by Stop, but with nothing shown at the moment of the press; the
  extraction shows `in_pause_1_before_its_hide` or `in_pause_1_blank`. It does not show the intended case.
- **Before anything is shown**: an end by Stop with the record spent and nothing shown (`nothing_presented`).
  On the fake the first box came 0.4 s after Start, inside the Stop button's 1.2 s guard, so this case needed a 5 s
  delay injected into the fake's overlay creation to occur (b2). On the headset the bridge's start takes longer
  (not known how long), so it can happen there.
- **Too late**: the run ends by itself at 60 s, `completed`/`schedule`, exit 0, result "The run ended on its bound."
  Not a Stop run; nothing is wrong with it.
- For the three cases that are not the intended one (inside the pause, nothing shown, too late): no second attempt
  that day without my answer and a new approval of the owner under a new record (rule (f), owner rule S(4)); the run
  comes last, so nothing waits on it.
- **A clean end, in fields**: `status` `cancelled`, `reason` `stop_button`, exit 1, `window.ended_by` `stop_button`,
  `end.stop_requested` true; `cleanup.ok` true and `cleanup.bridge_ok` true; `bridge.forced_termination` false;
  `bridge.final_report.exit_code` 0, `cleanup_ok` true, `overlay_retirement_attempted` true,
  `retirement_hide_confirmed` true; `window.panel_gone` null; `window.watch.state` `held` with `answer` `unchanged`;
  no SightCircuit process left after Close (the reading `pgrep` below prints nothing); vrserver and vrcompositor with
  the same process ids and start times before the staging and after the watch; no exit, crash or restart in the
  journal from the release to the end of the watch; and the wearer's answers after Close (no passthrough change, no
  green input, tracking normal, nothing stayed in view, boxes gone within about a second after Stop).
- It **counts toward no acceptance row** and is not a counted run (`docs/live-capture.md:109-112`; scope row
  `docs/poc-scope.md:203`). Its files are not added to the SV7 line of "After the sitting"; its extraction is sent
  on its own (its own two files print their own SV7 line).

## 3. The card block (in the draft's form and voice)

Placeholders that depend on the build are in angle brackets: `<COMMIT>`, `<MANIFEST_SHA256>`,
`<EXTRACT_SCRIPT_SHA256>` (the extraction script with the addition in section 4), and the helper and bridge digests
already named in the card's "Pinned revision".

Edits elsewhere in the card that go with it:

- **"The sitting's file names"**, a new row: `| Stop run | scope-stop-run.json | stop-run.json | none | stop-run.go |
  acceptance-sitting-stop-run |`.
- **Dialog A's steps' lines**: the Stop run "about a minute of the five boxes from the first step; you end it yourself
  with the window's Stop once the centre box shows count 0150 or higher".
- **"A refusal, a retry, a spent record", last bullet**: after "the wearer's Stop (`cancelled`, `stop_button`, exit
  1)" add "(at the Stop run this is the planned end)".

> ## Step 6: the Stop run (no row; not a counted run)
>
> The owner added it on 2026-12-06 (decision 10): one short run of the five synthetic boxes, no camera, which the
> wearer ends with the window's Stop, to show on the headset that the wearer's own Stop takes the boxes down and leaves
> SteamVR running. It counts toward no row. It comes last: after L-D5, or after L-D3 on a day without camera steps
> (rule 6 of route step 6). It does not depend on any step, so a failed step (rule (c)) does not keep it from running;
> it does not run after the sitting has ended under rule (b) (a passthrough change, a crash, a No to the blank at
> L-D3, the owner asking to stop), and while you wait for my answer under rule (e) it waits too. **Watch 30 s.**
>
> It runs under its own record, staged as step L-D3 (the record knows only the five step names) with its own approval
> name and a bound of 70 s, so that it can run nothing longer than this run. Its files:
> `scope-stop-run.json`, `stop-run.json`, `stop-run.go`; a later attempt `-2` names, as for every step.
>
> **The wearer's briefing**, in Dialog A after the step's line: "The five boxes from the first step come back for at
> most a minute. After about half a minute the panel goes blank once, for about two seconds. When the boxes come back,
> the centre box shows a number instead of its name, 'count 0144', going up by five every second. Once it shows 0150
> or higher, press Stop in the window. You have until about 0280. Do not press Stop while the panel is blank. If you
> miss it, the run ends by itself after a minute; that is no fault. Press Stop earlier only for the usual reasons: a
> passthrough change, green input, or if you want to stop. Afterwards the window asks the four questions of the first
> step: answer each by what you saw, and a question about something you did not see is answered No."
>
> Staging, in your shell, on Dialog A's "Go: open the Stop run window" (expect `"status": "written"`, `"step": "L-D3"`,
> `"max_seconds": 70`, `"approval": "acceptance-sitting-stop-run"`, exit 0; the record is valid 60 minutes):
>
> ```bash
> .venv-replay/bin/python scripts/checkpoint_manifest.py \
>   --verify artifacts/camera-hud/checkpoint-manifest.json &&
> .venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
>   --layout head-fixed-box-panel-v1 --max-seconds 70 \
>   --approval acceptance-sitting-stop-run --valid-minutes 60 \
>   --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
>   --out artifacts/camera-hud/acceptance/scope-stop-run.json
> ```
>
> The window, in the run terminal:
>
> ```bash
> .venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
>   --scope-record artifacts/camera-hud/acceptance/scope-stop-run.json \
>   --manifest artifacts/camera-hud/checkpoint-manifest.json \
>   --seconds 60 --stops 1 --stop-seconds 3 \
>   --window --watch-seconds 30 --hold-start artifacts/camera-hud/acceptance/stop-run.go \
>   --report artifacts/camera-hud/acceptance/stop-run.json
> ```
>
> The release, in your shell, only on Dialog B's "Ready, release Start":
>
> ```bash
> touch artifacts/camera-hud/acceptance/stop-run.go
> ```
>
> **The notice: one page**, as at L-D3, ending "Bounds: 60 seconds, 5 updates a second, no camera." The window's
> title during the run is "Step L-D3", as at L-D3: the record's step name, not a second L-D3.
>
> **The run.** From the first box: the boxes with their names until about 28 s; the panel blank from about 29 s to
> about 31 s; then the boxes again, the centre box counting from `count 0144`; the wearer presses Stop at `count 0150`
> or higher (about 33 s or later). The page shows "Stopping. Please wait", then the questions page.
>
> **After Stop the window goes on as after any run**: the questions page "Before the watch: what did you see?" with
> L-D3's four questions (`right_way_up`, `see_through`, `counter_advances`, `blank_in_each_pause`), the 30 s watch,
> the result page "The run was stopped with Stop. The display was taken down." and Close; exit 1, which is the planned
> end here. If the window asks "The run could not confirm that the panel was taken down. Is it gone from the
> headset?", the wearer answers what they see; "It is still there" is rule (b), as in every step.
>
> **The questions after Close** (Dialog C): the table's questions 1, 2, 3 and 5, as after every step. In the second
> dialog, "Did you press Stop, or did the run end by itself?": the Stop question is **not** asked here when the answer
> is "I pressed Stop"; instead, in one dialog:
>
> - "When you pressed Stop, what did the centre box show?" - "A count, 0150 or higher" / "A count below 0150" / "Its
>   name, no count yet" / "Nothing: the panel was blank" (`stop_run.centre_box_at_stop`, as picked).
> - "After you pressed Stop, how soon were the boxes gone?" - "Within about a second" / "Later than that" / "They are
>   still there" (`stop_run.boxes_gone_after_stop`; "They are still there": rule (b), the wearer takes the headset
>   off).
> - "Why did you press Stop?" is asked only if the wearer pressed it for a reason of its own before the count (typed
>   words, or after "Its name, no count yet" or "Nothing: the panel was blank" ask it with the Stop question's labels
>   plus "I pressed it as planned, a little early"); the Stop question's rule (b) labels apply as everywhere.
>
> "It ended by itself" with the report `completed`/`schedule`: not a Stop run; nothing more; tell me.
>
> **The readings**: the process reading before the staging and after the watch, and the journal reading (Part 0
> step 9). After Close also, in your shell (expect no output and `pgrep exit 1`):
>
> ```bash
> pgrep -af 'sightcircuit-overlay-bridge|camera_hud.py'; echo "pgrep exit $?"
> ```
>
> The extraction, in your shell (a later attempt: its `-2` names):
>
> ```bash
> .venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/stop-run.json artifacts/camera-hud/acceptance/scope-stop-run.json
> ```
>
> **Read by the rule (Stop run)** (nothing follows it; the reading says what you tell me): `status` `cancelled`,
> `reason` `stop_button`, `command.exit_code` 1, `scope_record.consumed` true, `scope_record.approval`
> `acceptance-sitting-stop-run`; in section B5 `end.stop_requested` true and `derived end_against_the_pauses`
> `after_pause_1` (the designed case) or `before_the_first_pause` (boxes shown, before the pause), with
> `updates.last_frame_id` (the centre box's last count); in section C `cleanup.ok` and `cleanup.bridge_ok` true,
> `bridge.forced_termination` false, `bridge.final_report.exit_code` 0, `bridge.final_report.cleanup_ok`,
> `overlay_retirement_attempted` and `retirement_hide_confirmed` true; `window.panel_gone` null; `window.watch.state`
> `held` and `window.watch.answer` `unchanged`; the `pgrep` reading empty; vrserver and vrcompositor the same before
> and after; the answers after Close as under Dialog C. Section B's L-D3 lines (updates, the pause's fields) are sent,
> not read for a row. The four window answers: `right_way_up` and `see_through` are sent as given; `counter_advances`
> and `blank_in_each_pause` are read only when `end_against_the_pauses` is `after_pause_1` (then a `no` to the blank
> is a finding against row G9: tell me at once; it does not end anything further, since nothing follows); before the
> pause, inside it or with nothing presented, `no` is the truthful answer and is not a failure.
>
> **What it shows, by `end_against_the_pauses`**: `after_pause_1` or `before_the_first_pause`, an end by the window's
> Stop with boxes shown; `in_pause_1_before_its_hide` or `in_pause_1_blank`, an end by Stop inside the pause;
> `nothing_presented` (with `end.bridge_left_on_stop` possibly true), an end by Stop before anything was shown;
> `completed`/`schedule` (no section B5), not a Stop run. In the last three a further attempt is a new approval under a
> new record (`scope-stop-run-2.json`, `--approval acceptance-sitting-stop-run-2`), offered to the owner only after I
> have answered. Every other reading follows "The rule between steps" ((b) and (e) as for every step).
>
> **Rehearsal** (cloud, fake runtime, both builds): Stop at 34, 40 and 46 s after the first box gave exit 1,
> `cancelled`/`stop_button`, `after_pause_1` with counts 156, 186 and 216, cleanup and retirement as listed, watch
> `held`/`unchanged`, the result page as quoted, no process left. With the hide lag of the headset (10 ms) the same,
> the retirement's hide confirmed after about 10 ms.
>
> **Ends of its own**: as L-D3 (`overlay_visible_after_hide`, bridge errors): spent, rule (e).

Under "After the sitting", one sentence: "The Stop run's two files are not in that line: it is not a counted run;
its extraction is sent with the step."

## 4. The extraction: what must be added to `extract_sitting.py`

As it stands, the script prints for the Stop run's report sections A, B (L-D3), C and E, and the record's section
(**ran**). That shows status, reason, the record spent, the watch, the answers, the cleanup and the retirement, but
not where the Stop fell. The addition is a section B5, printed for a synthetic boxes report whose
`end.stop_requested` is true or whose `window.ended_by` is `stop_button` (so L-D3's clean runs print nothing new and
the card's expected output for L-D3 is unchanged). The exact patch is
`S/stoprun/extract_sitting.stop-run.diff`
(51 lines, against `tcc/extract_sitting.py` sha256 `0630d902…702af`); the patched script is
`S/stoprun/extract2/extract_sitting.py`
(sha256 `05ae00f6…1d454c4`, standard library only, writes nothing). It prints: `window.ended_by`,
`end.stop_requested`, `end.bridge_left_on_stop`, `end.elapsed_ms`, `updates.acknowledged_presented`,
`updates.last_frame_id`; `derived end_after_first_presented_ms` (`end.ended_ns` minus `window.first_presented_ns`);
`derived end_against_the_pauses` (one of `nothing_presented`, `before_the_first_pause`,
`in_pause_N_before_its_hide`, `in_pause_N_blank`, `after_pause_N`, from `end.ended_ns` against each pause's
`stop_began_ns`, `last_observed_ns` + 1 s and `stop_ended_ns`, which is null for a pause the end cut short);
`bridge.take_downs`, `bridge.lines.hide_requested`, `bridge.lines.overlay_hidden`, `bridge.lines.frame_expired`,
`bridge.final_report.retirement_times.already_not_visible`; and `derived end_to_retirement.{hide_called, hide_returned,
clear_returned, destroy_returned, shutdown_returned}_ms`. The card's Part 0 step 7 digest becomes the patched script's
(`<EXTRACT_SCRIPT_SHA256>`), and its expected-output file gains the block below.

### Expected output (section B5 and the lines read; rehearsal t357 a2, Stop 40 s after the first box)

```text
  status = cancelled
  reason = stop_button
  command.exit_code = 1
  complete = false
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.step = L-D3
  window.ended_by = stop_button
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.final_answers.right_way_up = yes
  window.final_answers.see_through = yes
  window.final_answers.counter_advances = yes
  window.final_answers.blank_in_each_pause = yes
  updates.requested = 285
  updates.acknowledged_presented = 186
  stops.requested = 1
  stops.reached = 1
 -- B5. the end by the window's Stop (the Stop run)
  window.ended_by = stop_button
  end.stop_requested = true
  end.bridge_left_on_stop = false
  end.elapsed_ms = 40103.881
  updates.acknowledged_presented = 186
  updates.last_frame_id = 186
  derived end_after_first_presented_ms = 40005.042
  derived end_against_the_pauses = after_pause_1
  bridge.take_downs = 1
  bridge.lines.hide_requested = 1
  bridge.lines.overlay_hidden = 1
  bridge.lines.frame_expired = 1
  bridge.final_report.retirement_times.already_not_visible = true
  derived end_to_retirement.hide_called_ms = 0.479
  derived end_to_retirement.hide_returned_ms = 0.486
  derived end_to_retirement.clear_returned_ms = 504.743
  derived end_to_retirement.destroy_returned_ms = 754.922
  derived end_to_retirement.shutdown_returned_ms = 1005.072
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = <COMMIT>
  scope_record.manifest_sha256 = <MANIFEST_SHA256>
  scope_record.approval = acceptance-sitting-stop-run
 a staged one-run scope record: step = L-D3, max_seconds = 70, approval = acceptance-sitting-stop-run
== across the files given
  all 2 files given were read = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
```

(The parenthesised notes the script prints after some lines are left out here; the full output of this attempt is
`S/stoprun/expected-a2.txt`,
134 lines.) On the headset `already_not_visible` may read false and the retirement's hide confirm after about 10 ms
(the hide-lag runs); the timings are the fake's.

## 5. The rehearsal (ran)

**How.** Two copies: `stoprun/t357` (a `cp -a` of the checkout at 357b45b in `widepos/tree`, with its built bridge,
its helper stand-in and its manifest `dfa11bf4…ed88`, which verified) and `stoprun/tmain` (a `cp -a` of the main
checkout at 6589156 without its two environments; I built the bridge, the fake helper copied to the helper's path as
a stand-in, as the 357b45b tree has, and the presence watcher there, and wrote its manifest `698ad490…7e021a`, which
verified). Fake OpenVR runtime built from `tests/fake_vrclient.py` into `stoprun/vr`. Every command was the card
block above, typed through `stoprun/run_one.sh` with a per-attempt suffix in the names (`scope-stop-run-a1.json`,
`stop-run-a1.json`, ...); the checkout's `.venv-replay/bin/python` in each copy is a stand-in that runs the window
through `stoprun/drive_window.py` (the draft rehearsal's driver, adapted: Stop pressed a set number of seconds after
the window learned of the first presented frame, or as soon as Stop counts). The release was typed 1 s after the
notice page appeared. The driver answers the window's questions Yes unless told No (only b2 was told No), so the
answers below are the driver's, not what a wearer would truthfully say in b1 and p1. One attempt at a time; load
average 0.1 to 0.9 on this machine at each start. Both copies' manifests still verified at the end.

| Tree | Attempt | Scenario | Pages met | Exit | status / reason | Presented / last count | `end_against_the_pauses` | Answers (right, see, counter, blank) | cleanup ok / bridge ok | Retirement: attempted / hide confirmed / already hidden / confirm ms | End to shutdown ms | Watch | Record spent / ledger | Left |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 357b45b | a1 | Stop 34.0 s after first box | run, questions, watch, result | 1 | cancelled / stop_button | 156 / 156 | after_pause_1 | yes yes yes yes | true / true | true / true / true / 0.0008 | 1004 | held / unchanged | true / present | 0 (see note) |
| 357b45b | a2 | Stop 40.0 s | same | 1 | cancelled / stop_button | 186 / 186 | after_pause_1 | yes yes yes yes | true / true | true / true / true / 0.0005 | 1005 | held / unchanged | true / present | 0 |
| 357b45b | a3 | Stop 46.0 s | same | 1 | cancelled / stop_button | 216 / 216 | after_pause_1 | yes yes yes yes | true / true | true / true / true / 0.0006 | 1005 | held / unchanged | true / present | 0 |
| 357b45b | p1 | Stop 29.9 s (in the pause) | same | 1 | cancelled / stop_button | 143 / 143 | in_pause_1_blank | yes yes yes yes (driver) | true / true | true / true / true / 0.0011 | 1005 | held / unchanged | true / present | 0 |
| 357b45b | b1 | Stop as soon as it counts (0.71 s after first box) | same | 1 | cancelled / stop_button | 5 / 5 | before_the_first_pause | unanswered unanswered yes yes (driver) | true / true | true / true / true / 0.0008 | 1005 | held / unchanged | true / present | 0 |
| 357b45b | b2 | Stop before the first box (fake overlay creation delayed 5 s) | same | 1 | cancelled / stop_button | 0 / null | nothing_presented | unanswered unanswered no no | true / true | true / true / true / 0.0005 | 1004 | held / unchanged | true / present | 0 |
| 357b45b | n1 | not stopped | same | 0 | completed / schedule | 285 / 285 | (no B5) | yes yes yes yes | true / true | true / true / true / 0.0008 | n/a | held / unchanged | true / present | 0 |
| 357b45b | h1 | hide lag 10 ms, Stop 35.0 s | same | 1 | cancelled / stop_button | 161 / 161 | after_pause_1 | yes yes yes yes | true / true | true / true / false / 10.11 | 761 | held / unchanged | true / present | 0 |
| 357b45b | h2 | hide lag 10 ms, Stop 41.0 s | same | 1 | cancelled / stop_button | 191 / 191 | after_pause_1 | yes yes yes yes | true / true | true / true / false / 10.12 | 763 | held / unchanged | true / present | 0 |
| 6589156 | a1 | Stop 34.0 s | same | 1 | cancelled / stop_button | 156 / 156 | after_pause_1 | yes yes yes yes | true / true | true / true / true / 0.0007 | 1005 | held / unchanged | true / present | 0 |
| 6589156 | a2 | Stop 40.0 s | same | 1 | cancelled / stop_button | 186 / 186 | after_pause_1 | yes yes yes yes | true / true | true / true / true / 0.0006 | 1006 | held / unchanged | true / present | 0 |
| 6589156 | a3 | Stop 46.0 s | same | 1 | cancelled / stop_button | 216 / 216 | after_pause_1 | yes yes yes yes | true / true | true / true / true / 0.0006 | 1004 | held / unchanged | true / present | 0 |
| 6589156 | p1 | Stop 29.9 s (in the pause) | same | 1 | cancelled / stop_button | 143 / 143 | in_pause_1_blank | yes yes yes yes (driver) | true / true | true / true / true / 0.0007 | 1005 | held / unchanged | true / present | 0 |
| 6589156 | b1 | Stop as soon as it counts (0.83 s) | same | 1 | cancelled / stop_button | 5 / 5 | before_the_first_pause | unanswered unanswered yes yes (driver) | true / true | true / true / true / 0.0006 | 1004 | held / unchanged | true / present | 0 |
| 6589156 | b2 | Stop before the first box (5 s delay) | same | 1 | cancelled / stop_button | 0 / null | nothing_presented | unanswered unanswered no no | true / true | true / true / true / 0.0005 | 1005 | held / unchanged | true / present | 0 |
| 6589156 | n1 | not stopped | same | 0 | completed / schedule | 285 / 285 | (no B5) | yes yes yes yes | true / true | true / true / true / 0.0007 | n/a | held / unchanged | true / present | 0 |
| 6589156 | h1 | hide lag 10 ms, Stop 35.0 s | same | 1 | cancelled / stop_button | 161 / 161 | after_pause_1 | yes yes yes yes | true / true | true / true / false / 10.15 | 762 | held / unchanged | true / present | 0 |
| 6589156 | h2 | hide lag 10 ms, Stop 41.0 s | same | 1 | cancelled / stop_button | 191 / 191 | after_pause_1 | yes yes yes yes | true / true | true / true / false / 10.11 | 761 | held / unchanged | true / present | 0 |

In every attempt: `window.ended_by` matched the end (`stop_button`, or `run` for n1), `window.panel_gone` null (the
panel question never came), `bridge.forced_termination` false, `bridge.worker_exit_code` 0,
`bridge.final_report.exit_code` 0, `end.bridge_left_on_stop` false except b2 (true: the bridge was still creating
its overlay when the Stop came, and retired by itself), the result page "The run was stopped with Stop. The display
was taken down." (n1: "The run ended on its bound. The display was taken down."). In the Stop attempts the end came
0.3 to 1.8 ms before the retirement's hide call; the pause's own fields (`hide_called_within_poll`,
`hide_returned_within_allowance`, `hide_ok`, `settled_within_allowance`, `within_bound`) were true wherever the pause
was reached, `api_visible_after_hide` true in the hide-lag runs and false otherwise. Note on t357 a1: my process
check then listed one bridge of another job on this machine (`l28/review-native/...`, not under `stoprun/`); I
restricted the check to `stoprun/` from a2 on, and none of mine was left in any attempt.

Also ran: a 90 s window with this record was refused at Start unspent (`scope_duration_over_record`, exit 1, result
"The run was refused before anything was launched (fixed_hud_output_not_approved). Tell the Frame manager.");
`--stops 0` is a usage error, exit 2, nothing opened; restaging onto an existing record path is refused
(`scope_record_path_invalid`, exit 1).

Files: logs `stoprun/out/<tree>-<attempt>.log` (staging, exit, processes, ledger, extraction), drivers' press logs
`stoprun/out/<tree>-stop-run-<attempt>.drive.json`, result and notice pages beside them, reports in
`stoprun/<tree>/artifacts/camera-hud/acceptance/`, the table's source `stoprun/table.jsonl`.

I ran one `git status --porcelain` in the main checkout early on (without `--no-optional-locks`); it printed nothing
and can at most have refreshed the index's stat data. Every other git call was read-only with optional locks off
(the tools' own, and `rev-parse`, `diff --stat`, `worktree list`).

## 6. What stays unknown until the headset

- Whether SteamVR's compositor and server survive an end by the window's Stop on the Frame (the run's purpose); every
  end there so far was on schedule or an error (`docs/live-capture.md:142-148`).
- How long the bridge takes to show the first box after Start on the Frame, so how likely a Stop before anything is
  shown is; on the fake it was 0.4 s.
- Whether the wearer can read the centre box's count at 5 changes a second through the headset, and how soon after
  the count the press lands (the cue's window of about 27 s is a design figure).
- Whether the panel leaves the view on the Frame within about a second of Stop (the take-down and the retirement's
  hide are call times, not what the headset showed); the hide's real lag (about 10 ms by the headset's earlier
  readings) was only simulated.
- Whether the run page's Stop button is reachable with the controller's pointer while the panel is up, beside the
  panel, without the wearer moving the window.
- Whether any SightCircuit process is left after Close on the Frame, and the journal's lines (steamwebhelper,
  XRService, session) around the end.
- That the code path is unchanged on whatever build decision 9 picks: with the bridge fix of row L28 the bridge
  changes, and this rehearsal is repeated on that build.
