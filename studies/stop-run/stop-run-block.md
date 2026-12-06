# The Stop run: final card block, expected output, extraction patch, before sending

Coordinator's working paper, 2026-12-06. This is the final version of `stoprun/design.md` section 3, with every finding
of `stoprun/check.md` decided on its merits. Nothing here touched the headset, and nothing approves a device
operation. `<checkout>` is unchanged; no writing git command was run.

Marks:
- **read**: code or documents, file:line. Code is on main. Main moved to ca02d42 during this work.
  `git diff --stat 357b45b ca02d42 -- sightcircuit scripts tools` touches only `camera/first_use.py`,
  `camera/recognition_report.py`, `commands/camera_hud.py` (validation counts and a docstring),
  `commands/camera_recognize.py`, `commands/generate_status.py`, `hud/camera_stage.py` and
  `sources/camera_helper.py`. None of those is on this run's path. So every line cited holds at 357b45b, the built
  commit; camera_hud.py's lines sit 3 lines earlier there.
- **ran**: run by me on the fake OpenVR runtime in this container, offscreen, under `stoprun/final/`.
- **not known on the headset**.

Placeholders that depend on the build (decision 9) are in angle brackets: `<COMMIT>`, `<MANIFEST_SHA256>`, and the
helper and bridge digests already named in the card's "Pinned revision". `<EXTRACT_SCRIPT_SHA256>` is the patched
script's digest. Today it is `302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8`; re-take it after any
further edit of the script.

## 1. The findings, decided

| Finding | Decision | Basis |
| --- | --- | --- |
| M1 (the card's L-D3 rules catch the Stop run) | **Applied**, in my own words, in the block and as three line edits in the card | **read**: card:156, :202, :505. The run is staged as L-D3: `scope_record.step` L-D3, window title "Step L-D3". **ran**: truthful answers were `no no no no` (Stop before the first box, t357 e1) and `yes yes no yes` (Stop in the pause, t357 p1) |
| M2 (the `pgrep` line finds its own shell) | **Applied** | **ran**: typed through `bash -c`, the old line printed its own shell and `pgrep exit 0` with nothing running. The bracket form printed nothing, exit 1. During a run the bracket form listed my worker (`…/sightcircuit/commands/camera_hud.py --window-worker …`) and my bridge (`…/artifacts/overlay-bridge/sightcircuit-overlay-bridge …`), so it does find what it is meant to find. **read**: on the headset the window itself is `scripts/camera_hud.py`, and the worker is started as `[sys.executable, <…>/sightcircuit/commands/camera_hud.py, --window-worker]` (camera_hud.py:1699) |
| S1 (after L-D5 when L-D5 does not run) | **Applied** | **read**: docs/live-capture.md:431-436 ("after the last step that runs that day"); docs/guides/camera-hud.md:1764-1767 |
| S2 (the desktop window's title) | **Applied** | **read**: display_window.py:227. **ran**: `window_title` "SightCircuit display step L-D3" in every attempt |
| S3 ("up by five every second") | **Applied** | **ran**, from the fake's call log (t357 n1): update 144 at 31.56 s after the first box, 150 at 32.76 s, 285 at 59.76 s; one per 0.2 s |
| S4 (no Stop while blank vs the passthrough rule) | **Applied** | Wording only |
| S5 (undefined branches in the questions after Close) | **Applied**, with the label consequences set out | Wording |
| S6 (question 5 against "Later than that") | **Applied in part**: both readings are made the same, but in the stricter direction (see section 6) | **read**: card:137 (question 5: a Yes is rule (b)) |
| S7 (B5 printed after a Ctrl-C) | **Applied** | **ran**: with the checker's patched script, a Ctrl-C end (`cancelled`/`signal`) printed B5 with `after_pause_1`. With mine, my new t357 sig170 attempt and the checker's printed no B5; every `stop_button` end printed it |
| S8 (the expected-output file's L-D3 Stop example changes) | **Applied** | **ran**: across the 40 reports of the draft card's rehearsal, the old and new scripts' outputs are identical except for `acceptance-scen/l-d3-2.json`, which gains B5 (20 lines, after section D) |
| S9 (`window_worker_unresponsive` not named) | **Applied** | **read**: display_window.py:98 (`STOP_GRACE_SECONDS = 15.0`, "as long again after it"), :500-509; camera-hud.md:1117-1121 |
| S10 (the rehearsal paragraph used timed presses) | **Applied**, with my own runs | **ran**, section 5 |
| Check N4 (Dialogs and "Part 0 step 9" exist only in the pending revision) | **Corrected**: only Dialogs A to E and "A removal during a step" are pending. "Part 0 step 9" (card:95) and rule (f) (card:165) are in the 524-line draft. Kept as a before-sending item | **read** |
| Check N3 (calling the other Stop ends "not the case asked" is the design's choice) | **Applied**: the block says all four Stop ends answer the owner's question, and that the designed one adds a live panel taken down | **read**: owner-answers item 7; docs/poc-scope.md:203 |

## 2. Edits elsewhere in the card that go with the block

1. **"The sitting's file names"** (card:105-111), a new row:
   `| Stop run | scope-stop-run.json | stop-run.json | none | stop-run.go | acceptance-sitting-stop-run |`
2. **Rule (b)**, the bullet "at L-D3, a No to 'Did the panel go blank in each pause?'" (card:156): add "(at Step 1 only; not at the Stop run, which is staged as L-D3)".
3. **Step 1, "The blank answer"** (card:202): begin it with "At Step 1 (not at the Stop run):".
4. **"If the wearer pressed Stop"**, the last sentence's L-D3 clause (card:505): after "after an early end a `no` is still rule (b); a `yes` is rule (e), since not every pause was reached" add "(at Step 1; the Stop run is read by its own list)".
5. **"A refusal, a retry, a spent record"**, last bullet: after "the wearer's Stop (`cancelled`, `stop_button`, exit 1)" add "(at the Stop run this is the planned end)".
6. **Dialog A's steps' lines** (pending revision): the Stop run "about a minute of the five boxes from the first step; you end it yourself with the window's Stop once the centre box shows count 0150 or higher".
7. **"After the sitting"**, one sentence after the extraction line: "The Stop run's two files are not in that line: it is not a counted run; its extraction, with its own SV7 line, is sent with the step."
8. **The title, the reopening words, condition 1 and condition 9** (card:1, :3, :23, :31): see section 7, items 4 and 5.

## 3. The card block

> ## Step 6: the Stop run (no row; not a counted run)
>
> The owner added it on 2026-12-06 (decision 10). It is one short run of the five synthetic boxes, no camera, which
> the wearer ends with the window's Stop. It shows on the headset that the wearer's own Stop takes the boxes down and
> leaves SteamVR running. It counts toward no row.
>
> When it runs:
> - It comes last: after the last step that runs that day (after L-D5 when it runs; after L-D3 on a day without
>   camera steps). This is rule 6 of route step 6.
> - It does not depend on any step, so a failed step (rule (c)) does not keep it from running.
> - It does not run that day once the sitting has ended under any case of rule (b).
> - While you wait for my answer under rule (e) or (f), it waits too.
>
> **Watch 30 s.**
>
> It runs under its own record, staged as step L-D3, because the record knows only the five step names. The record
> has its own approval name and a bound of 70 s, so that it can run nothing longer than this run. Its files are
> `scope-stop-run.json`, `stop-run.json` and `stop-run.go`; a later attempt takes the `-2` names, as for every step.
>
> **Which rules apply.** The window, the report and the record say L-D3, but three L-D3 lines do not apply to this
> run:
> - rule (b)'s line "at L-D3, a No to 'Did the panel go blank in each pause?'";
> - Step 1's "The blank answer";
> - the L-D3 sentence under "If the wearer pressed Stop".
>
> Step 1's "Read by the rule (L-D3)" list does not apply either. The Stop run is read only by its own list below.
> Every other part of "The rule between steps" holds as for every step. Nothing follows the Stop run, so a failed
> line (rule (c)) or a case of rule (e) means: tell me, and stage nothing.
>
> **The wearer's briefing**, in Dialog A after the step's line: "The five boxes from the first step come back for at
> most a minute. After about half a minute the panel goes blank once, for about two seconds. When the boxes come back,
> the centre box shows a number instead of its name: 'count 0144', 'count 0145', 'count 0146' and so on, going up by
> one five times a second. Once it shows 0150 or higher, press Stop in the window; you have until about 0280. Do not
> press Stop for this test while the panel is blank. For a passthrough change, green input, or if you want to stop,
> press Stop at any moment, as in every step. If you miss the count, the run ends by itself after a minute; that is no
> fault. Afterwards the window asks the four questions of the first step. Answer each by what you saw; answer No to a
> question about something you did not see."
>
> **Staging**, in your shell, on Dialog A's "Go: open the Stop run window". Expect `"status": "written"`,
> `"step": "L-D3"`, `"max_seconds": 70`, `"approval": "acceptance-sitting-stop-run"` and exit 0. The record is valid
> 60 minutes.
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
> **The window**, in the run terminal:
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
> On the desktop, item 2's window for this step is titled "SightCircuit display step L-D3" (the record's step name).
>
> **The release**, in your shell, only on Dialog B's "Ready, release Start":
>
> ```bash
> touch artifacts/camera-hud/acceptance/stop-run.go
> ```
>
> **The notice** is one page, as at L-D3, ending "Bounds: 60 seconds, 5 updates a second, no camera." The run page's
> title is "Step L-D3", as at L-D3. That is the record's step name, not a second L-D3.
>
> **The run**, counted from the first box:
> - the boxes with their names until about 28 s;
> - the panel blank from about 29 s to about 31 s;
> - then the boxes again, with the centre box counting from `count 0144`;
> - the wearer presses Stop at `count 0150` or higher (about 33 s or later).
>
> The page shows "Stopping. Please wait", then the questions page.
>
> **After Stop the window goes on as after any run:**
> - the questions page "Before the watch: what did you see?" with L-D3's four questions (`right_way_up`,
>   `see_through`, `counter_advances`, `blank_in_each_pause`);
> - the 30 s watch;
> - the result page "The run was stopped with Stop. The display was taken down." and Close.
>
> The exit code is 1, which is the planned end here. If the window asks "The run could not confirm that the panel was
> taken down. Is it gone from the headset?", the wearer answers what they see; "It is still there" is rule (b), as in
> every step.
>
> **The questions after Close** (Dialog C):
>
> The first dialog has the table's questions 1, 2, 3 and 5, as after every step. Here question 5 is shown with
> "(the run ended when you pressed Stop)" after it.
>
> The second dialog asks "Did you press Stop, or did the run end by itself?". On "I pressed Stop", do not ask the
> Stop question. Put up this dialog instead:
> - "When you pressed Stop, what did the centre box show?" - "A count, 0150 or higher" / "A count below 0150" / "Its
>   name, no count yet" / "Nothing: the panel was blank" / "I did not see" (`stop_run.centre_box_at_stop`, as picked;
>   none of these labels has a rule).
> - "After you pressed Stop, how soon were the boxes gone?" - "Within about a second" / "Later than that, and they are
>   gone now" / "They are still there" (`stop_run.boxes_gone_after_stop`).
> - "Did you press Stop for the test, or for another reason?" - "For the test, as briefed" / "Passthrough changed or
>   input green" (rule (b)) / "Tracking was not normal" (rule (b)) / "Another reason" (the owner types it; tell me).
>
> What the answers mean:
> - "For the test, as briefed" is the planned end, at whatever count.
> - "Later than that, and they are gone now" is the same observation as question 5's "Yes, and it has gone now", and
>   either one is rule (b): tell me at once with both answers.
> - "They are still there", or question 5's "Yes, and it is still there", is rule (b): the headset comes off.
>
> **If the answer does not match the report**, write both down, tell me, and ask nothing more. For example, the wearer
> says "I pressed Stop" and the report is `completed`/`schedule`, or the wearer says "It ended by itself" and the
> report is `stop_button`. "It ended by itself" with the report `completed`/`schedule` is not a Stop run: nothing
> more is asked; tell me.
>
> **A removal, or your Ctrl-C, during the run** ends it `cancelled`/`signal`. That is read as under "A removal during
> a step" and "A passthrough change, or a Stop", as at every step. It is not an end by the window's Stop, and the
> extraction prints no section B5 for it.
>
> **The readings**: the process reading before the staging and after the watch, and the journal reading (Part 0
> step 9). Also, after Close, type this in your shell (expect no output and `pgrep exit 1`; the brackets keep the line
> from finding your own shell):
>
> ```bash
> pgrep -af '[s]ightcircuit-overlay-bridge|[c]amera_hud[.]py'; echo "pgrep exit $?"
> ```
>
> Any line printed (a bridge, or `camera_hud.py`, which is the window or its worker) is a SightCircuit process left
> after Close: send the lines, stage nothing, rule (e).
>
> **The extraction**, in your shell (a later attempt: its `-2` names):
>
> ```bash
> .venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/stop-run.json artifacts/camera-hud/acceptance/scope-stop-run.json
> ```
>
> **Read by the rule (Stop run).** Nothing follows it in the sitting; the reading says what you tell me.
> - section A: `status` `cancelled`, `reason` `stop_button`, `command.exit_code` 1, `scope_record.consumed` true;
> - section E: `scope_record.approval` `acceptance-sitting-stop-run`;
> - section B5: `end.stop_requested` true, with `derived end_against_the_pauses` and `updates.last_frame_id` (the
>   centre box's last count) sent as printed;
> - section C: `cleanup.ok` and `cleanup.bridge_ok` true, `bridge.forced_termination` false,
>   `bridge.final_report.exit_code` 0, and `bridge.final_report.cleanup_ok`, `overlay_retirement_attempted` and
>   `retirement_hide_confirmed` true;
> - `window.panel_gone` null;
> - `window.watch.state` `held` and `window.watch.answer` `unchanged`;
> - the `pgrep` reading empty;
> - vrserver and vrcompositor the same before and after (process id and start time), and no exit, crash or restart in
>   the journal;
> - the answers after Close as above.
>
> Section B's L-D3 lines (the updates and the pause's fields) are sent, not read: no row reads them here.
>
> **The four window answers.** `right_way_up` and `see_through` are sent as given. `counter_advances` and
> `blank_in_each_pause` are read only when `end_against_the_pauses` is `after_pause_1`. In that case a `no` to the
> blank is a finding against row G9: tell me at once (the sitting is over in any case). At any other end
> (`before_the_first_pause`, `in_pause_1_…`, `nothing_presented`) every answer is sent as given; a `no` is the
> truthful answer and is neither rule (b) nor rule (e).
>
> **What it shows.** Only when `reason` is `stop_button`; otherwise it is not an end by the window's Stop, whatever
> else the output says. By `end_against_the_pauses`:
> - `after_pause_1`: the designed case. The Stop came while live boxes were shown (the count) and took them down.
> - `before_the_first_pause`: the Stop came while boxes were shown, before the count.
> - `in_pause_1_before_its_hide` or `in_pause_1_blank`: the Stop came in the pause.
> - `nothing_presented` (with `end.bridge_left_on_stop` possibly true): the Stop came before anything was shown.
>
> All four are ends by the window's Stop with the record spent. Each answers the owner's question, whether SteamVR
> survives the wearer's Stop, through the readings above. Only the first two also show a panel with boxes taken down
> by Stop.
>
> `completed`/`schedule` (no section B5) is not a Stop run. After it, and after the in-pause and nothing-shown ends,
> a further attempt is a new approval under a new record (`scope-stop-run-2.json`,
> `--approval acceptance-sitting-stop-run-2`). It is offered to the owner only after I have answered.
>
> **Ends of its own.** As at L-D3: `overlay_visible_after_hide` and bridge errors are spent, rule (e). After the press,
> a worker that has not reported within 15 s is sent SIGTERM; if it still gives no report 15 s later, it alone is
> killed and the window ends `window_worker_unresponsive`. The page shows "Stopping. Please wait" all that time. Its
> bridge takes the panel down on its own, and the window may ask the panel question. This end is spent, rule (e), and
> you tell me at once: it is the failure this run exists to rule out.
>
> **Rehearsal** (cloud, fake runtime, at 357b45b and on main). A wearer pressing at the cue ("count 0150 or higher",
> with a 0.6 s reaction) stopped at count 153, 33.4 s after the first box, with this result:
> - exit 1, `cancelled`/`stop_button`, `after_pause_1`;
> - cleanup and retirement as listed, watch `held`/`unchanged`;
> - the result page as quoted, and nothing left for the `pgrep` line.
>
> A press at 0283 (59.4 s) still ended by Stop. With a simulated hide lag of 10 ms the result was the same, with the
> retirement's hide confirmed after about 10 ms. Times are the fake's; none is a Frame measurement.

## 4. The extraction: the patch to `extract_sitting.py`

Without the patch, the script prints sections A, B (L-D3), D, C and E for the Stop run's report, and the record's
section (**ran**). That output does not show where the Stop fell. The patch adds a section B5. It is printed for a
synthetic boxes report only when `reason` or `window.ended_by` is `stop_button`; a signal's end, which also sets
`end.stop_requested`, does not print it (S7). It needs the standard library only and writes nothing.

- Against: `tcc/extract_sitting.py`, sha256 `0630d90244eb04209d03af5e667cd270159d29a64060c318077f57c9f42702af`.
- Result: sha256 `302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8`.
- Files: the patch is `stoprun/final/extract_sitting.final.diff`; the patched copy is
  `stoprun/final/extract/extract_sitting.py`.
- Checks (**ran**): `patch -p1` applies it cleanly to a fresh copy and gives the identical file; ruff E/F/W at line
  length 120 passes.

```diff
--- a/extract_sitting.py
+++ b/extract_sitting.py
@@ -211,6 +211,54 @@
     start_to_first_presented(report, "frame the bridge presented")
 
 
+def stop_end(report):
+    """The end by the window's Stop (the Stop run, or any synthetic boxes run the window's Stop ended; never a
+    signal's end, which also sets end.stop_requested): where the end fell against the pauses, the centre box's last
+    count, and the bridge's take-down and retirement after it. Host monotonic clock throughout. Printed, not judged."""
+    heading("B5. the end by the window's Stop (read at the Stop run; at any other step only sent)")
+    show(report, "window.ended_by", "end.stop_requested", "end.bridge_left_on_stop", "end.elapsed_ms",
+         "updates.acknowledged_presented", "updates.last_frame_id")
+    print("    (updates.last_frame_id: the last update sent; from the first update after the first pause on, the "
+          "centre box showed it as its count, count NNNN)")
+    first, ended = get(report, "window.first_presented_ns"), get(report, "end.ended_ns")
+    line("derived end_after_first_presented_ms", ms_between(ended, first),
+         "end.ended_ns is when the run's driver ended on the stop; the press itself is not recorded")
+    events = get(report, "stops.events")
+    where = ABSENT
+    if type(ended) is int and isinstance(events, list):
+        where = "before_the_first_pause"
+        if get(report, "updates.acknowledged_presented") in (0, None):
+            where = "nothing_presented"
+        for event in events:
+            if not isinstance(event, dict):
+                continue
+            began, seen = event.get("stop_began_ns"), event.get("last_observed_ns")
+            finished = event.get("stop_ended_ns")
+            if not (type(began) is int and type(seen) is int and (finished is None or type(finished) is int)):
+                where = ABSENT
+                break
+            index = event.get("index")
+            if ended < began:
+                break
+            if ended <= seen + 1_000_000_000:
+                where = f"in_pause_{index}_before_its_hide"
+            elif finished is None or ended <= finished:  # stop_ended_ns is null for a pause the end cut short
+                where = f"in_pause_{index}_blank"
+            else:
+                where = f"after_pause_{index}"
+    line("derived end_against_the_pauses", where,
+         "after_pause_N: boxes with the count shown; in_pause_N_blank: the panel already hidden by the pause")
+    show(report, "bridge.take_downs", "bridge.lines.hide_requested", "bridge.lines.overlay_hidden",
+         "bridge.lines.frame_expired", "bridge.final_report.retirement_times.already_not_visible")
+    times = get(report, "bridge.final_report.retirement_times")
+    if isinstance(times, dict):
+        for name in ("hide_called_ns", "hide_returned_ns", "clear_returned_ns", "destroy_returned_ns",
+                     "shutdown_returned_ns"):
+            line(f"derived end_to_retirement.{name[:-3]}_ms", ms_between(times.get(name), ended))
+    else:
+        line("bridge.final_report.retirement_times", times)
+
+
 def paired_camera(report):
     show(report, "window.paired.camera_script", "window.paired.camera_report.saved",
          "window.paired.camera_report.status", "window.paired.camera_report.reason",
@@ -606,6 +654,8 @@
             stop_rule(data)
             if kind == "camera_hud_synthetic_boxes":
                 boxes_l_d3(data)
+                if get(data, "reason") == "stop_button" or get(data, "window.ended_by") == "stop_button":
+                    stop_end(data)
             elif kind == "camera_hud_synthetic_picture":
                 picture_l_d2(data)
             elif kind == "camera_hud_synthetic_targets":
```

## 5. Expected output for the rehearsed cases (ran)

### How it was rehearsed

Two copies:
- `stoprun/final/t357`: a `cp -a` of the checker's copy of `widepos/tree` at 357b45b
  (`git -C widepos/tree rev-parse HEAD` = 357b45b67ee6…, read-only), with its built bridge and helper stand-in. Its
  manifest is `dfa11bf4…ed88`; it verified at every staging.
- `stoprun/final/tmain`: the checker's copy of main at 028a4e1, with no code change up to ca02d42. It has its own
  built bridge, presence watcher and fake helper; its manifest is `49856ed9…7b6d`.

The checker's earlier reports were moved aside, so the attempts used the card's own names: `stop-run.json`, then
`-2` and on.

The fake runtime came from `tests/fake_vrclient.py`. Every command was typed from the block's text by
`stoprun/final/attempt.sh`:
- the staging;
- the window;
- the release, 2 s after the notice page;
- the block's `pgrep` line through `bash -c`, after Close and again 25 s after the window command;
- the process reading;
- the extraction, with the patched script at `~/acceptance-sitting/`.

The wearer was the checker's `wearer.py`. It sees only the fake runtime's uploads and the overlay's visibility,
presses by the briefing's cue, and answers truthfully: No to anything it did not see.

One attempt at a time, between 21:30 and 21:39Z. Load averages at each start were 0.03 to 0.98. Another session's
rehearsal (`l28/rehearse`) was running on this machine at the same time.

| Tree | Attempt | Scenario | Exit | status / reason | Last count | `end_against_the_pauses` | Window answers (right, see, counter, blank) | Result page | `already_not_visible` / hide confirmed ms | End to shutdown ms | `bridge_left_on_stop` | Watch | Record spent / ledger | `pgrep` after Close |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 357b45b | c1 (`stop-run`) | cue: pressed at count 153, 33.38 s after the first box | 1 | cancelled / stop_button | 153 | after_pause_1 | yes yes yes yes | "The run was stopped with Stop. The display was taken down." | true / 0.0007 | 1005.3 | false | held / unchanged | true / present | another session's worker and bridge only, exit 0 |
| 357b45b | e1 (`-2`) | Stop as soon as it counts; the fake's overlay creation delayed 5 s | 1 | cancelled / stop_button | null (0 shown) | nothing_presented | no no no no | as c1 | true / 0.0007 | 1005.4 | true | held / unchanged | true / present | none, exit 1 |
| 357b45b | p1 (`-3`) | 0.6 s after the pause's blank (29.97 s) | 1 | cancelled / stop_button | 143 | in_pause_1_blank | yes yes no yes | as c1 | true / 0.0005 | 1007.1 | false | held / unchanged | true / present | another session's only, exit 0 |
| 357b45b | sig170 (`-4`) | your Ctrl-C at count 170 (the removal path) | 130 | cancelled / signal | 170 | (no B5) | yes yes unanswered unanswered | none (signal) | – / 0.0008 | – | – | watch_skipped / null | true / present | another session's only, exit 0 |
| 357b45b | c1lag (`-5`) | cue, simulated hide lag 10 ms (153, 33.38 s) | 1 | cancelled / stop_button | 153 | after_pause_1 | yes yes yes yes | as c1 | false / 10.12 | 761.0 | false | held / unchanged | true / present | none, exit 1 |
| 357b45b | n1 (`-6`) | no Stop | 0 | completed / schedule | 285 | (no B5) | yes yes yes yes | "The run ended on its bound. The display was taken down." | – / 0.0006 | – | – | held / unchanged | true / present | none, exit 1 |
| main | c1 (`stop-run`) | cue (153, 33.38 s) | 1 | cancelled / stop_button | 153 | after_pause_1 | yes yes yes yes | as c1 | true / 0.0007 | 1004.6 | false | held / unchanged | true / present | none, exit 1 |

In every attempt:
- `cleanup.ok` and `cleanup.bridge_ok` were true, `bridge.forced_termination` false, the bridge exited 0, and the
  retirement was attempted with its hide confirmed;
- `window.panel_gone` was null (no panel question);
- none of my processes was left after Close. My own check was limited to `final/`.
- The `pgrep` lines that did print after Close were all the other session's (`…/l28/rehearse/tree/…`). On the
  headset no other job is expected (**not known on the headset**).
- During a run the same line listed my worker and bridge.

Schedule (**ran**, t357 n1 call log): the last named update (143) at 28.36 s after the first box; the pause's hide at
29.37 s; `count 0144` at 31.56 s, `count 0150` at 32.76 s, `count 0285` at 59.76 s.

Not re-run by me, and taken from the earlier runs:
- the 90 s refusal with this record (`scope_duration_over_record`, unspent; design's run, **read** scope.py:646-647);
- `--stops 0` (usage error, exit 2; design's run, **read** camera_hud.py:1949-1952);
- the press at count 0283 (checker's run c280).

### The full output, the designed case (t357 c1)

Per-run values are placeholders: `<BYTES>`, `<FILE_SHA256>`, `<RUN_ID>` and `<STAGED_UTC>` change with every run;
`<COMMIT>` and `<MANIFEST_SHA256>` are build-dependent. The timings are the fake's and vary.

```text
== file 1: stop-run.json
  bytes = <BYTES>
  sha256 = <FILE_SHA256>
  report_kind = camera_hud_synthetic_boxes
 -- A. the rule between steps (read before staging the next step)
  status = cancelled
  reason = stop_button
  error_type = null
  command.exit_code = 1
  command.refusal = null
  command.remedy = null
  complete = false
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D3
  window.flow = synthetic_boxes
  window.starting_state = colour_stable
  window.ended_by = stop_button
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.263
  window.final_answers.right_way_up = yes
  window.final_answers.see_through = yes
  window.final_answers.counter_advances = yes
  window.final_answers.blank_in_each_pause = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D3 (rows L-D3 and G9)
  updates.requested = 285
  updates.acknowledged_presented = 153
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  config.tile_px = 512,512
  end.elapsed_ms = 33452.836
  stops.requested = 1
  stops.reached = 1
  stops.expired = 1
  stops.within_bound = true
  stops.keepalives_sent = 1
  frame_expired.count = 1
  stops.events.0.expired = true
  stops.events.0.hide_called_within_poll = true
  stops.events.0.hide_returned_within_allowance = true
  stops.events.0.hide_ok = true
  stops.events.0.settled_within_allowance = true
  stops.events.0.api_visible_after_hide = false
  stops.events.0.withdrawal_settled = true
  stops.events.0.settled_by = api_reading
  stops.events.0.texture_cleared = false
  stops.events.0.within_bound = true
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 10.481
  stops.events.0.hide_returned_after_deadline_ms = 10.542
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 381.627    (from the window's Start click to the window reading the first frame the bridge presented)
 -- B5. the end by the window's Stop (read at the Stop run; at any other step only sent)
  window.ended_by = stop_button
  end.stop_requested = true
  end.bridge_left_on_stop = false
  end.elapsed_ms = 33452.836
  updates.acknowledged_presented = 153
  updates.last_frame_id = 153
    (updates.last_frame_id: the last update sent; from the first update after the first pause on, the centre box showed it as its count, count NNNN)
  derived end_after_first_presented_ms = 33403.346    (end.ended_ns is when the run's driver ended on the stop; the press itself is not recorded)
  derived end_against_the_pauses = after_pause_1    (after_pause_N: boxes with the count shown; in_pause_N_blank: the panel already hidden by the pause)
  bridge.take_downs = 1
  bridge.lines.hide_requested = 1
  bridge.lines.overlay_hidden = 1
  bridge.lines.frame_expired = 1
  bridge.final_report.retirement_times.already_not_visible = true
  derived end_to_retirement.hide_called_ms = 0.576
  derived end_to_retirement.hide_returned_ms = 0.589
  derived end_to_retirement.clear_returned_ms = 504.965
  derived end_to_retirement.destroy_returned_ms = 755.164
  derived end_to_retirement.shutdown_returned_ms = 1005.258
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.00066
  bridge.final_report.retirement_times.settle_after_hide_ms = 504.312004
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.126791
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.084655
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = <COMMIT>
  scope_record.manifest_sha256 = <MANIFEST_SHA256>
  scope_record.run_id = <RUN_ID>
  scope_record.approval = acceptance-sitting-stop-run
== file 2: scope-stop-run.json
  bytes = <BYTES>
  sha256 = <FILE_SHA256>
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D3
  source = synthetic
  max_seconds = 70
  presence_watch = false
  rotation = null
  hud_config_id = head-fixed-box-panel-v1
  revision = <COMMIT>
  manifest_sha256 = <MANIFEST_SHA256>
  run_id = <RUN_ID>
  approval = acceptance-sitting-stop-run
  created_utc = <STAGED_UTC>
  deadline_utc = <STAGED_UTC + 60 min>
  region present = false
  alignment present = false
== across the files given
  all 2 files given were read = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = <COMMIT>
    manifest_sha256 = <MANIFEST_SHA256>
```

The block's `pgrep` line after Close: `pgrep exit 1` and nothing else. In this attempt it also listed another
session's worker and bridge on this shared machine; see the table.

### The other cases: the lines that differ from the designed case (t357)

- **Simulated hide lag 10 ms (c1lag, `-5`).** The same apart from these lines:
  - `bridge.final_report.retirement_times.already_not_visible = false`
  - `bridge.final_report.retirement_times.hide_confirmed_after_ms = 10.116897`
  - `bridge.lines.overlay_hidden = <absent>`
  - `derived end_to_retirement.clear_returned_ms = 260.695`, `destroy_returned_ms = 510.847`,
    `shutdown_returned_ms = 760.955`

  The same retirement shape appeared in the design's and the checker's hide-lag runs.
- **Stop before the first box (e1, `-2`).** Section A has the four answers `no`. B5:
  - `end.bridge_left_on_stop = true`
  - `end.elapsed_ms = 0.019`
  - `updates.acknowledged_presented = 0`
  - `updates.last_frame_id = null`
  - `derived end_after_first_presented_ms = <absent>`
  - `derived end_against_the_pauses = nothing_presented`
  - `bridge.lines.overlay_hidden = <absent>`
  - `bridge.lines.frame_expired = <absent>`

  Section C is as in the designed case. Read by the block: an end by Stop before anything was shown. The `no`
  answers are truthful, neither rule (b) nor rule (e).
- **Stop in the pause (p1, `-3`).** `counter_advances = no` and `blank_in_each_pause = yes`. B5:
  - `updates.last_frame_id = 143`
  - `derived end_after_first_presented_ms = 29995.821`
  - `derived end_against_the_pauses = in_pause_1_blank`
  - `bridge.lines.overlay_hidden = <absent>`
  - `derived end_to_retirement.hide_called_ms = 3.41`
- **Ctrl-C at count 170 (sig170, `-4`).** Section A:
  - `status = cancelled`, `reason = signal`, `command.exit_code = 130`;
  - `window.ended_by = signal`;
  - `window.watch.state = watch_skipped`, `window.watch.answer = null`;
  - `counter_advances` and `blank_in_each_pause` `unanswered`.

  No section B5. Sections C and E are as in the designed case.
- **No Stop (n1, `-6`).** `status = completed`, `reason = schedule`, `command.exit_code = 0`,
  `window.ended_by = run`, `updates.acknowledged_presented = 285`, the four answers `yes`. No section B5.

All extraction outputs are in `stoprun/final/out/<tree>-<report>.extract.txt`.

### For the card's expected-output file: the L-D3 example with a Stop, regenerated

Under "The retry on the same record with `-2` names, the wearer pressing Stop about 40 s into the run"
(acceptance-sitting-expected-output.md:1061-1130):
- Change "Sections A and B of `l-d3-2.json`:" to "Sections A, B, D and B5 of `l-d3-2.json`:".
- Insert after its last line (`derived start_to_first_presented_ms = 378.185 …`) these 20 lines (**ran**: the patched
  script on the same file, sha256 `12ab2d86…a6bde`; every other line of the output is unchanged):

```text
 -- B5. the end by the window's Stop (read at the Stop run; at any other step only sent)
  window.ended_by = stop_button
  end.stop_requested = true
  end.bridge_left_on_stop = false
  end.elapsed_ms = 39752.522
  updates.acknowledged_presented = 184
  updates.last_frame_id = 184
    (updates.last_frame_id: the last update sent; from the first update after the first pause on, the centre box showed it as its count, count NNNN)
  derived end_after_first_presented_ms = 39686.875    (end.ended_ns is when the run's driver ended on the stop; the press itself is not recorded)
  derived end_against_the_pauses = after_pause_1    (after_pause_N: boxes with the count shown; in_pause_N_blank: the panel already hidden by the pause)
  bridge.take_downs = 1
  bridge.lines.hide_requested = 1
  bridge.lines.overlay_hidden = 1
  bridge.lines.frame_expired = 1
  bridge.final_report.retirement_times.already_not_visible = true
  derived end_to_retirement.hide_called_ms = 0.466
  derived end_to_retirement.hide_returned_ms = 0.472
  derived end_to_retirement.clear_returned_ms = 504.91
  derived end_to_retirement.destroy_returned_ms = 755.136
  derived end_to_retirement.shutdown_returned_ms = 1005.25
```

Also add a section "Step 6: the Stop run" to that file with the full output above. Change its line 7 ("Script
SHA-256 for these outputs") to `<EXTRACT_SCRIPT_SHA256>`.

## 6. Findings not applied, with reasons

- **S6, in part.** The checker would have both readings ("Later than that", and a Yes to question 5) end nothing
  unless the boxes are still there. I did not take that. Question 5's Yes is rule (b) at every step (card:137), and
  boxes that stay in view after the wearer's Stop are exactly what this run tests for (row L23's panel left up). So
  both readings are rule (b) at the Stop run, the same as everywhere. The sitting is already at its end, so in
  practice this changes only what I put to the owner: whether the passthrough rule's stop applies.
- **S5's label "I want to end the sitting"** is not offered among the Stop run's reasons. Nothing follows the Stop
  run, so the label would change nothing. A typed answer saying it is recorded under "Another reason".
- **Check N4's claim that "Part 0 step 9" and rule (f) exist only in the pending revision** is not taken: both are in
  the current draft (card:95, card:165). Only Dialogs A to E and "A removal during a step" are pending (section 7,
  item 3).
- **The checker's c280 (count 0283), the 90 s refusal and the `--stops 0` refusal were not re-run.** They do not
  depend on any change made here.

## 7. Items for the card's "before sending" list

1. **The script's digest.** In acceptance-sitting-before-sending.md item 2, replace `0630d902…702af` with the patched
   script's `<EXTRACT_SCRIPT_SHA256>` (today `302e7936…c6c8`; re-take it after any later edit). Replace it also in
   line 7 of the expected-output file. Ship `stoprun/final/extract/extract_sitting.py` as the card's script.
2. **The expected-output file.** Make the two changes in section 5: the L-D3 Stop example gains B5, and a new Stop run
   section.
3. **The pending revision first.** The block uses Dialogs A to E and "A removal during a step" from the operator
   points' revision (`accard4/operator-points.md`). Apply that revision before this block goes in.
4. **The owner's reopening.** The card's title, its reopening words ("The owner has reopened the five steps of the
   acceptance sitting (L-D3, L-D2, B4, L-D4, L-D5)", card:3) and condition 1 (card:23) name five steps. The owner's
   answer of 2026-12-06 reopened "the five … and the short Stop run" (docs/poc-scope.md:210). Name the Stop run in
   all three, and in my message.
5. **Days without camera steps.** "Only L-D3 runs" in condition 9 (card:31) becomes "only L-D3 and then the Stop
   run". The same goes for any sentence of my message saying that without the provider only L-D3 runs: the Stop run
   needs no camera (docs/live-capture.md:431-432).
6. **The notice-pages file.** Add the Stop run's page to acceptance-sitting-notice-pages.md (**ran**, as the window
   showed it). It is L-D3's text with the bounds line "Bounds: 60 seconds, 5 updates a second, no camera."
7. **The build.** `<COMMIT>`, `<MANIFEST_SHA256>` and the helper and bridge digests follow decision 9. If the chosen
   build includes the bridge fix of row L28, the bridge changes: rehearse this block again on that build.
8. **Section 2's edits.** The eight edits elsewhere in the card go in with the block; three of them are M1's
   exceptions, at card:156, :202 and :505.
9. **My message** says that the Stop run counts toward no row and comes last, as the owner's rule 6 has it, so the
   Frame manager does not wait for an answer about its place.

## 8. Unknown until the headset

- Whether SteamVR's compositor and server survive an end by the window's Stop on the Frame. That is the run's
  purpose: every end there so far was on schedule or an error (docs/live-capture.md:142-148).
- Whether the panel leaves the view within about a second of Stop. The take-down's and the retirement's times are call
  returns, not what the headset showed; the 10 ms hide lag was only simulated.
- How long the bridge takes to show the first box after Start. That decides how likely a Stop before anything is shown
  is; on the fake it was 0.4 s.
- Whether the wearer can read the count at five changes a second through the headset, and how soon after it the press
  lands. The window of about 27 s is a design figure.
- Whether the run page's Stop button can be reached with the controller's pointer while the panel is up, and whether
  the wearer keeps the centre box in view while aiming at it (the "I did not see" label covers a No).
- Whether the window's worker reports within 15 s of Stop on the Frame. If it does not, the run ends
  `window_worker_unresponsive`.
- Whether anything else on the Frame matches the `pgrep` pattern, and whether any SightCircuit process is left after
  Close there. Also whether the Frame manager's tool types commands through `bash -c`; the bracket form works either
  way (**ran**).
- The journal's lines (steamwebhelper, XRService, session) around the end.
- That the path is unchanged on the build decision 9 picks (section 7, item 7).

## Files

All under `S/stoprun/final/`:
- `attempt.sh`: the block typed as the card has it;
- `extract/extract_sitting.py`: the patched script;
- `extract_sitting.final.diff`: the patch;
- `out/<tree>-<label>.log`: staging, exit, `pgrep` after Close and mid-run, processes, ledger, extraction;
- `out/<tree>-<report>.extract.txt`, `.wearer.json`, `.result.txt` and `.page1.txt`;
- `out/c1.expected.txt`: the designed case with placeholders;
- `ld3scen/old.txt` and `new.txt`: the L-D3 Stop example under both scripts;
- the reports, under `t357/` and `tmain/` in `artifacts/camera-hud/acceptance/`.
