# Adversarial check of the Stop run design (stoprun/design.md)

Coordinator's working paper, 2026-12-06. Nothing here touched the headset. Marks: **read** (code or documents,
file:line; code at main, which moved during the check from 6589156 to ad48f89, 028a4e1 and ca02d42 with
`git diff --stat 6589156 ca02d42 -- sightcircuit scripts tools` empty, and at 357b45b where said), **ran** (by me, on
the fake OpenVR runtime in this container, offscreen), **not known on the headset**.

Verdict: the code facts hold and the run does what the owner added it for, but the block cannot go into the card as
written. Two must_fix: (M1) the card's L-D3 rules still apply to this L-D3-staged run, so a truthful answer can end
the sitting under rule (b); (M2) the block's `pgrep` reading cannot print what the block says to expect.

## 1. Code claims re-checked (read, both builds)

At 357b45b and on main, `git diff 357b45b HEAD` is empty for `runtime/scope.py`, `hud/display_window.py`,
`hud/display_guide.py`, `hud/synthetic_rows.py`, `hud/synthetic_boxes.py`, `camera/guide.py`,
`scripts/stage_scope_record.py` and `tools/overlay_bridge*`. In `commands/camera_hud.py` the only changes are to the
validation counts and a docstring (PASS_COUNTS, `pass_counts`, the validation schema 8 to 9, the `run_camera`
docstring), so they do not touch the synthetic path. Every file:line in design section 1 holds on main:
- scope.py:102-103 (STEPS), :113-115 (FIELDS), :602-610 (`_verify`), :612-668 (`_checks`), :646-647
  (`scope_duration_over_record`), :770-771 (the max_seconds bound);
- stage_scope_record.py:81 and :88-89;
- camera_hud.py:172, :492-494, :1949-1952 and :2054-2058;
- synthetic_boxes.py:47-51 and :55-58; synthetic_rows.py:294-299;
- display_window.py:20-23, :110, :157-168, :355-358, :652-662, :804-807 and :810-813;
- display_guide.py:74-78, :279-287, :290-293 and :346-350; guide.py:108.

At 357b45b, camera_hud.py's lines sit 3 earlier (1946-1949, 2051-2055, the same text). Design's header says
main, so this is a note only.

Two facts the design leaves out (read):
- The desktop window's title is `SightCircuit display step L-D3` (display_window.py:227, `STEP_OF`
  display_guide.py:188). See S2.
- After Stop, a worker that does not end within 15 s gets SIGTERM and then the kill, and the window ends
  `window_worker_unresponsive` (docs/guides/camera-hud.md:1117-1121). See S9.

## 2. My rehearsal (ran)

**Setup.**
- Two scratch copies under `stoprun/check/`:
  - `t357`: `cp -a` of `widepos/tree` at 357b45b (verified with `git -C ... rev-parse`, read-only), with its built
    bridge, helper stand-in and manifest `dfa11bf4…ed88`.
  - `tmain`: `cp -a` of the main checkout without its environments, with `.cache/openvr` and `.cache/sightcircuit`.
    I built the bridge, the presence watcher and the fake helper there; the fake helper went to the helper's path
    as a stand-in. Manifest `49856ed9…7b6d`, commit 028a4e1 (no code change from 6589156).
  - Both manifests still verified at the end.
- Fake runtime: built from `tests/fake_vrclient.py` into `check/vr`, with one call log per attempt.
- Commands: every one is the design block's text, typed by `check/attempt.sh` with the card's later-attempt names
  (`-2`, `-3`, …): the staging, the window, the release (touched 2 s after the last notice page appeared, as Dialog
  B would), then the block's `pgrep` line typed through `bash -c` as a tool types it, the process reading, and the
  extraction with the patched script at `~/acceptance-sitting/` (sha256 `05ae00f6…1d454c4`, `check exit 0`).
- The wearer is my own driver, `check/wearer.py`.
  - It sees only what the fake runtime shows: `SetOverlayRaw` count = the update shown, plus the overlay's visible
    flag. It does not use the window's internals.
  - It presses Stop by the briefing's cue ("count 0150 or higher", then a 0.6 s reaction).
  - It answers every window question truthfully by what it saw; a thing not seen is answered No, as the briefing
    says.
- One attempt at a time. Load averages at each start were 0.17 to 2.18. Another job's run (`l28/rehearse`) shared
  the machine during part of the time.

**Results.** Every attempt met these, in both trees and with and without `FAKE_VR_HIDE_LAG_MS=10`:
- `cleanup.ok`/`bridge_ok` true, `bridge.forced_termination` false, worker and bridge exit 0, retirement attempted
  with its hide confirmed;
- `window.panel_gone` null (no panel question); watch `held`/`unchanged`;
- record spent with its ledger entry present; none of my processes left (my own check, limited to `check/`).

| Tree | Attempt | Scenario | Exit | status/reason | Presented / last count | `end_against_the_pauses` | Truthful window answers (right, see, counter, blank) | already_not_visible / hide confirmed ms | End to shutdown ms | `bridge_left_on_stop` | Block's `pgrep` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 357b45b | c1 | cue 0150 (pressed at count 153, 33.34 s after the first box) | 1 | cancelled/stop_button | 153/153 | after_pause_1 | yes yes yes yes | true / 0.0009 | 1004 | false | 3 lines, exit 0 |
| 357b45b | c1lag | cue, hide lag 10 ms (153, 33.37 s) | 1 | cancelled/stop_button | 153/153 | after_pause_1 | yes yes yes yes | false / 10.15 | 764 | false | 1 line (its own `bash -c`), exit 0 |
| 357b45b | p1 | Stop 0.6 s after the pause's blank (29.97 s) | 1 | cancelled/stop_button | 143/143 | in_pause_1_blank | yes yes **no** yes | true / 0.0008 | 1005 | false | exit 0 |
| 357b45b | p1lag | the same, lag 10 ms (30.98 s) | 1 | cancelled/stop_button | 143/143 | in_pause_1_blank | yes yes **no** yes | true / 0.0006 | 761 | false | exit 0 |
| 357b45b | e1 | Stop as soon as it counts, fake overlay creation delayed 5 s | 1 | cancelled/stop_button | 0/null | nothing_presented | **no no no no** | true / 0.0005 | 1004 | true | 1 line (its own), exit 0 |
| 357b45b | e1lag | the same, lag 10 ms | 1 | cancelled/stop_button | 0/null | nothing_presented | **no no no no** | true / 0.0006 | 761 | true | exit 0 |
| 357b45b | n1 | no Stop | 0 | completed/schedule | 285 | (no B5) | yes yes yes yes | – / 0.0007 | – | – | exit 0 |
| 357b45b | n1lag | no Stop, lag 10 ms | 0 | completed/schedule | 285 | (no B5) | yes yes yes yes | – / 10.17 | – | – | exit 0 |
| main | c1 | cue (153, 33.36 s) | 1 | cancelled/stop_button | 153/153 | after_pause_1 | yes yes yes yes | true / 0.0007 | 1005 | false | exit 0 |
| main | c1lag | cue, lag 10 ms (153, 33.37 s) | 1 | cancelled/stop_button | 153/153 | after_pause_1 | yes yes yes yes | false / 10.10 | 761 | false | exit 0 |
| main | p1 | in the pause (29.90 s) | 1 | cancelled/stop_button | 143/143 | in_pause_1_blank | yes yes **no** yes | true / 0.0006 | 1004 | false | exit 0 |
| main | p1lag | in the pause, lag 10 ms (30.96 s) | 1 | cancelled/stop_button | 143/143 | in_pause_1_blank | yes yes **no** yes | true / 0.0008 | 762 | false | exit 0 |
| main | e1 | before the first box (5 s delay) | 1 | cancelled/stop_button | 0/null | nothing_presented | **no no no no** | true / 0.0008 | 1004 | true | exit 0 |
| main | e1lag | the same, lag 10 ms | 1 | cancelled/stop_button | 0/null | nothing_presented | **no no no no** | true / 0.0007 | 761 | true | exit 0 |
| main | n1 | no Stop | 0 | completed/schedule | 285 | (no B5) | yes yes yes yes | – / 0.0012 | – | – | exit 0 |
| main | n1lag | no Stop, lag 10 ms | 0 | completed/schedule | 285 | (no B5) | yes yes yes yes | – / 10.14 | – | – | 1 line (its own), exit 0 |
| 357b45b | c280 | late edge: cue 0280 (pressed at 283, 59.38 s) | 1 | cancelled/stop_button | 283/283 | after_pause_1 | yes yes yes yes | true / 0.0006 | 1004 | false | exit 0 |
| 357b45b | sig170 | the Frame manager's Ctrl-C at count 170 (the removal path) | 130 | cancelled/signal | 170/170 | **after_pause_1, under "B5. the end by the window's Stop"** | yes yes unanswered unanswered | true / 0.0008 | 1004 | false | exit 0 |

The schedule as presented (ran, from the fake's call log):
- 143 named updates, the last at 28.3 s after the first box;
- the pause's hide at 29.3 s;
- `count 0144` at 31.5 s, `count 0150` at 32.7 s, `count 0285` at 59.7 s.

That matches the design's 28.4, 29.4, about 31.4 to 31.6, 32.8 and 59.8 s.

The result pages were "The run was stopped with Stop. The display was taken down." and, without a Stop, "The run
ended on its bound. The display was taken down.". The notice is one page ending "Bounds: 60 seconds, 5 updates a
second, no camera." The run page title is "Step L-D3" and the desktop title "SightCircuit display step L-D3".

**Against the design's expected output (section 4), field by field (c1, Stop at 33.3 s rather than 40 s).**
- Same: status, reason, `command.exit_code`, `complete`; the scope_record lines; `window.ended_by`, `panel_gone`, the
  watch lines and the four answers; `updates.requested` 285; `stops.requested`/`reached` 1/1.
- In B5, the same: `stop_requested` true, `bridge_left_on_stop` false, `take_downs` 1, `hide_requested` 1,
  `overlay_hidden` 1, `frame_expired` 1 and `already_not_visible` true. The end-to-retirement times were 0.50, 0.52,
  503.8, 754.0 and 1004.1 ms (design: 0.48, 0.49, 504.7, 754.9 and 1005.1).
- In C, the same: every line. E and the "across" lines: the same, with this tree's commit and manifest.
- Differs only as the press time does: presented 153 (design 186), `end_after_first_presented_ms` 33374 (design
  40005).
- Hide-lag runs: as the design's h1/h2 (already_not_visible false, hide confirmed after about 10.1 ms, end to
  shutdown about 761 to 764 ms).

The design's rehearsal and mine agree on every field of the reports. They differ on two things the design did not
test:
- **The `pgrep` line.** The design checked processes with its own filter limited to its folder, never with the
  block's line. That line always printed at least its own `bash -c` and exit 0. See M2.
- **The answers.** The design's driver answered Yes. A truthful wearer answers No at the early ends, which the card
  then reads under rule (b). See M1.

## 3. Findings

### M1 (must_fix). The card's L-D3 rules apply literally to this L-D3-staged run, and a truthful answer ends the sitting under rule (b)

**Where.**
- In design section 3, "Read by the rule (Stop run)": the sentence "Every other reading follows 'The rule between
  steps' ((b) and (e) as for every step)" and the paragraph on the four window answers.
- The card's rule (b) bullet "at L-D3, a No to 'Did the panel go blank in each pause?'"
  (acceptance-sitting-card.md:156).
- Step 1's "The blank answer" (card:202: "anything else (… a `yes` from a run that ended early): … rule (e)").
- The L-D3 sentence under "If the wearer pressed Stop" (card:505: "after an early end a `no` is still rule (b); a
  `yes` is rule (e)").

**The problem.** The Frame manager reads by what the report shows:
- `scope_record.step` L-D3, `window.flow` synthetic_boxes, the title "Step L-D3";
- an early end every time, since that is the run's design.

The block itself imports (b) and (e) "as for every step" and nowhere sets aside those three L-D3 lines, so they
hold:
- **A truthful No to the blank.** A Stop before the pause, or before anything was shown, is answered No to the
  blank (the briefing even tells the wearer to answer No). Under rule (b) that ends the sitting and has the
  coordinator put to the owner whether the passthrough rule's stop applies. Yet nothing is wrong.
- **A Yes to the blank in the designed case.** The run "ended early", so under Step 1 that Yes is rule (e).

Both contradict the block's own "`no` is the truthful answer and is not a failure".

**Evidence** (ran). With truthful answers, e1/e1lag gave `no no no no` and p1/p1lag `yes yes no yes` on both builds.
c1/c1lag gave `yes` to the blank under `cancelled`/`stop_button`.

**Replacement.**
- In design section 3, "Read by the rule (Stop run)", replace "Every other reading follows "The rule between steps"
  ((b) and (e) as for every step)." with:

  > The rule between steps holds as for every step, except three L-D3 lines, which do not apply to the Stop run
  > although its record and window say L-D3: rule (b)'s line "at L-D3, a No to 'Did the panel go blank in each
  > pause?'", Step 1's "The blank answer", and the L-D3 sentence under "If the wearer pressed Stop". The Stop run's
  > four window answers are read only as this paragraph says. Since nothing follows the Stop run, a failed line
  > (rule (c)) or a case of rule (e) means: tell me, stage nothing.

- Replace the sentence beginning "The four window answers:" with:

  > The four window answers: `right_way_up` and `see_through` are sent as given. `counter_advances` and
  > `blank_in_each_pause` are read only when `end_against_the_pauses` is `after_pause_1`; then a `no` to the blank
  > is a finding against row G9: tell me at once, as under rule (b)'s L-D3 line (the sitting is over in any case).
  > At any other end (`before_the_first_pause`, `in_pause_1_…`, `nothing_presented`) every answer is sent as
  > given, and a `no` is the truthful answer, neither rule (b) nor rule (e).

### M2 (must_fix). The block's `pgrep` reading cannot print "no output and `pgrep exit 1`"

**Where.** Design section 3, "The readings": `pgrep -af 'sightcircuit-overlay-bridge|camera_hud.py'; echo "pgrep
exit $?"` with "(expect no output and `pgrep exit 1`)". Section 2 relies on it too ("no SightCircuit process left
after Close (the reading `pgrep` below prints nothing)").

**The problem.** The Frame manager types its shell commands through a tool that runs them as `bash -c '<the line>'`.
That shell's own command line contains the pattern, so `pgrep -f` lists it: always at least one line, and exit 0.
Each time, the Frame manager reads "a SightCircuit process left". The card covers that under no rule, so it falls to
rule (e). It also cannot tell a real leftover from its own shell.

**Evidence** (ran). In all 18 attempts the line printed at least `NNNN bash -c pgrep -af
'sightcircuit-overlay-bridge|camera_hud.py'; echo "pgrep exit $?"` and `pgrep exit 0`, also when nothing of ours
was running (t357 c1lag and e1, main n1lag: that one line only). With the bracket form below, typed the same way,
only real processes matched (another job's bridge and worker in t357 c1; nothing of its own shell).

**Replacement** (the block and its expectation):

> After Close also, in your shell (expect no output and `pgrep exit 1`; the brackets keep the line from finding your
> own shell):
>
> ```bash
> pgrep -af '[s]ightcircuit-overlay-bridge|[c]amera_hud[.]py'; echo "pgrep exit $?"
> ```
>
> Any line printed (a bridge, or `camera_hud.py`, the window or its worker) is a SightCircuit process left after
> Close: send the lines, stage nothing, rule (e).

Not known on the headset: whether anything else on the Frame matches this pattern.

### S1 (should_fix). "It comes last: after L-D5" when L-D5 does not run

**Where.** Design section 3, the block's first paragraph: "It comes last: after L-D5, or after L-D3 on a day without
camera steps (rule 6 of route step 6). It does not depend on any step, so a failed step (rule (c)) does not keep it
from running".

**The problem.** After L-D4 or B4 fails under rule (c), L-D5 does not run, and the card does not say whether the Stop
run then runs, or when. Route step 6 and the guide say "after the last step that runs that day"
(docs/live-capture.md:431-436; docs/guides/camera-hud.md:1764-1767). The block's parenthetical list of rule (b)
cases is also incomplete: it leaves out tracking, question 5 and "It is still there".

**Replacement:**

> It comes last: after the last step that runs that day (after L-D5 when it runs; after L-D3 on a day without camera
> steps), rule 6 of route step 6. It does not depend on any step, so a failed step (rule (c)) does not keep it from
> running. It does not run that day once the sitting has ended under any case of rule (b), and while you wait for my
> answer under rule (e) or (f) it waits too.

### S2 (should_fix). The window to look for is "SightCircuit display step L-D3"

**Where.** Design section 3, "The notice: one page …" paragraph. The operator points' item 2 has the Frame manager
look for "a window titled 'SightCircuit display step <the step>'" within 30 s, and press Ctrl-C if it is not there.

**The problem.** The block names only the run page's "Step L-D3". At the Stop run, "<the step>" invites the Frame
manager to look for "Stop run", miss the window, and press Ctrl-C.

**Evidence.** Read: display_window.py:227. Ran: window_title `SightCircuit display step L-D3` in every attempt.

**Replacement.** After "…not a second L-D3." add:

> On the desktop, item 2's window for this step is titled "SightCircuit display step L-D3" (the record's step name).

### S3 (should_fix). "going up by five every second" can be read as steps of five

**Where.** Design section 3, the wearer's briefing.

**The problem.** A first-time wearer may expect 0144, 0149, 0154 …. The count goes up by one, five times a second.

**Replacement.** Replace "the centre box shows a number instead of its name, 'count 0144', going up by five every
second." with:

> the centre box shows a number instead of its name: 'count 0144', 'count 0145', 'count 0146' and so on, going up by
> one five times a second.

### S4 (should_fix). "Do not press Stop while the panel is blank" overrides the passthrough rule for a first-time wearer

**Where.** Design section 3, the briefing ("Do not press Stop while the panel is blank."). The design's cue text says
the same ("Never press while the panel is blank").

**The problem.** Read literally, it forbids Stop during a passthrough change or green input in the 2 s blank. The
next sentence ("Press Stop earlier only for the usual reasons") is about earlier, not the blank.

**Replacement:**

> Do not press Stop for this test while the panel is blank; for a passthrough change, green input, or if you want to
> stop, press Stop at any moment.

### S5 (should_fix). The Stop run's questions after Close leave branches undefined

**Where.** Design section 3, "The questions after Close (Dialog C)".

**The problem.**
- "Why did you press Stop?" is asked after "Its name, no count yet" or "Nothing: the panel was blank". Nothing
  says whether it is asked after "A count below 0150".
- The new label "I pressed it as planned, a little early" has no stated consequence.
- "for a reason of its own before the count (typed words …)" cannot be applied from labels.
- A wearer pressing Stop watches the window's button, so "what did the centre box show?" needs an "I did not see"
  label.
- Nothing is said when the answer contradicts the report: "I pressed Stop" with `completed`/`schedule` (a press
  after the end), or "It ended by itself" with `stop_button`.

**Replacement** (the Dialog C paragraph of the block):

> In the second dialog, "Did you press Stop, or did the run end by itself?": on "I pressed Stop" the Stop question is
> not asked yet. Put up instead, in one dialog:
> - "When you pressed Stop, what did the centre box show?" - "A count, 0150 or higher" / "A count below 0150" / "Its
>   name, no count yet" / "Nothing: the panel was blank" / "I did not see" (`stop_run.centre_box_at_stop`).
> - "After you pressed Stop, how soon were the boxes gone?" - "Within about a second" / "Later than that" / "They are
>   still there" (`stop_run.boxes_gone_after_stop`; "They are still there": rule (b), the headset comes off).
> - "Did you press Stop for the test, or for another reason?" - "For the test, as briefed" / "Passthrough changed or
>   input green" (rule (b)) / "Tracking was not normal" (rule (b)) / "Another reason" (the owner types it; tell me).
> "For the test, as briefed" is the planned end at whatever count. If the answer does not match the report (the
> wearer says "I pressed Stop" and the report is `completed`/`schedule`, or "It ended by itself" and it is
> `stop_button`), write both down and tell me; nothing more is asked.

### S6 (should_fix). Question 5 and "Later than that" can give the same observation two readings

**Where.** The card's table, question 5 ("After the run ended, did anything the run showed stay in view?", a Yes is
rule (b)), against the block's "Later than that" (no rule).

**The problem.** Boxes that linger 2 s after the press may be told as "Later than that" (no rule) or as question 5's
"Yes, and it has gone now" (rule (b)). At this run "after the run ended" is ambiguous: the press, or the take-down.

**Replacement.** Add to the block after the Dialog C list:

> At the Stop run, question 5 counts from the moment the wearer pressed Stop. Boxes still in view after about a
> second ("Later than that", or a Yes to question 5) are told to me at once with both answers; they end nothing
> further, since nothing follows, unless they are still there (rule (b)).

### S7 (should_fix). Section B5 is printed for a Ctrl-C end under the heading "the end by the window's Stop"

**Where.**
- extract2/extract_sitting.py, the condition `get(data, "end.stop_requested") is True or get(data,
  "window.ended_by") == "stop_button"`, and the heading;
- the block's "What it shows, by `end_against_the_pauses`".

**The problem.** A removal during the Stop run makes the Frame manager press Ctrl-C ("A removal during a step"), and
that end sets `end.stop_requested` true. B5 then prints "the end by the window's Stop" and `after_pause_1`. The
block's "What it shows" maps `after_pause_1` to "an end by the window's Stop with boxes shown" without looking at
`reason`. The "Read by the rule" list's `reason stop_button` line still fails it, but the two readings point
opposite ways.

**Evidence** (ran). t357 sig170: `cancelled`/`signal`, exit 130, `window.ended_by signal`, and B5 printed with
`end.stop_requested = true` and `derived end_against_the_pauses = after_pause_1`.

**Replacement.**
- In the script, change the condition to `if get(data, "window.ended_by") == "stop_button" or get(data, "reason")
  == "stop_button":`. Re-pin the digest (`<EXTRACT_SCRIPT_SHA256>`).
- In the block, begin "What it shows" with:

  > Only when `reason` is `stop_button` (otherwise it is not an end by the window's Stop, whatever B5 says):

### S8 (should_fix). The expected-output file changes in more than the new block

**Where.**
- Design section 4: "so L-D3's clean runs print nothing new and the card's expected output for L-D3 is unchanged".
- The card's expected-output file, "The retry on the same record with `-2` names, the wearer pressing Stop about
  40 s into the run" (acceptance-sitting-expected-output.md:1061-1130).

**The problem.** That example is an L-D3 report with `window.ended_by stop_button`. With the patched script, its
extraction gains a B5 section, so the file sent with the card no longer matches the script sent with it. The
digest in acceptance-sitting-before-sending.md:20-21 also changes.

**Replacement.** In design section 4, after "…is unchanged" add:

> except the example "The retry on the same record with `-2` names, the wearer pressing Stop" (expected-output
> 1061-1130), which gains a B5 section and is regenerated with the patched script; the digest in
> acceptance-sitting-before-sending.md is replaced by `<EXTRACT_SCRIPT_SHA256>`.

### S9 (should_fix). The Stop path's own failure end is not named

**Where.** Design section 3, "Ends of its own: as L-D3 (…)".

**The problem.** This is the end the Stop run exists to exercise. The guide names its failure: a worker silent 15 s
after Stop is sent SIGTERM, then killed, and the window ends `window_worker_unresponsive`
(docs/guides/camera-hud.md:1117-1121, read). The block does not name it. Rule (e) covers it only through "any error
end".

**Replacement:**

> **Ends of its own:** as L-D3 (`overlay_visible_after_hide`, bridge errors): spent, rule (e). After the press: a
> worker that does not end within 15 s ends the window `window_worker_unresponsive` (its bridge takes the panel down
> on its own; the window may ask the panel question): spent, rule (e), and tell me at once. That is the failure this
> run exists to rule out.

### S10 (should_fix). The block's rehearsal paragraph describes timed presses, not the cue

**Where.** Design section 3, "**Rehearsal**".

**The problem.** The design pressed at 34, 40 and 46 s on a timer. The card asks for a press by the count. "The hide
lag of the headset (10 ms)" states a headset figure that design section 6 itself calls simulated.

**Replacement:**

> **Rehearsal** (cloud, fake runtime, 357b45b and main): a wearer pressing at the cue ("count 0150 or higher", with a
> 0.6 s reaction) stopped at count 153, 33.3 s after the first box: exit 1, `cancelled`/`stop_button`,
> `after_pause_1`, cleanup and retirement as listed, watch `held`/`unchanged`, the result page as quoted. A press at
> 0283 (59.4 s) still ended by Stop. With a simulated hide lag of 10 ms the same, the retirement's hide confirmed
> after about 10 ms. Times are the fake's; none is a Frame measurement.

### Notes

- **N1.** The record's 70 s bound, the `--stops 0` refusal and the 90 s refusal were not re-run by me. They are
  read (scope.py:646-647, camera_hud.py:1949-1952) and stand on the design's ran. So does Next with questions left
  unanswered: read (display_window.py:362-365), not re-run (my wearer answered all four).
- **N2.** In the hide-lag pause runs my wearer saw the blank at the next logged call (about 1 s late; it presses
  0.6 s after its "blank"), so p1lag pressed at 30.98 s. It does not change the outcome (`in_pause_1_blank`).
- **N3.** The owner asked only for an end by the window's Stop that leaves SteamVR running
  (owner-answers-2026-12-06.md item 7; docs/live-capture.md:614-620; docs/poc-scope.md:203). The design's
  "intended case" (boxes shown) and the 30 s watch are the coordinator's refinements, stricter than asked.
  - In the pause and before anything shown, the end is still by Stop with the record spent, and it still bears on
    whether SteamVR survives. Calling these "not the case asked to see" is the design's choice, not the owner's;
    if kept, say so in the block.
  - The block claims nothing about speed, rows or counted runs, and keeps "counts toward no row". It claims
    "takes the boxes down" only through the wearer's answer.
- **N4.** The design and the operator points reference "Dialog A/B/C/D", "Part 0 step 9" and rule (f). These exist
  only in the pending revision (accard4/operator-points.md, "Words and answers by dialog"), not in the 524-line
  draft. The block is usable only after that revision is applied.
- **N5.** My process. I ran one read-only `git --no-optional-locks check-ignore` inside the copy t357 to confirm that
  `.venv-replay/` is ignored, which breaks the "no git command inside a copy" rule. It writes nothing; the copy's
  `.git` is a worktree link (`gitdir: …/worktrees/tree4`). The tools' own git calls in the copies are read-only
  with optional locks off (manifest.py:150-155). In the main checkout I ran only `--no-optional-locks` read-only
  git commands; `git status --porcelain` there is still empty.

## 4. Not known on the headset (in addition to design section 6)

- Whether the Frame manager's own tool runs commands through `bash -c`, though its command logs suggest it does.
  Either way the bracket form works.
- Whether a first-time wearer, aiming the pointer at the window's Stop, keeps the centre box's count in view and can
  answer "what did the centre box show".
