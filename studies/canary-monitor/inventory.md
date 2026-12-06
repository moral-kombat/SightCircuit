# The canary on a fixed monitor: inventory of what the owner's decision of 2026-12-06 touches

Cloud work only. No headset was touched or asked. Code read in `<checkout>` (main f10b15e);
documents read in the PR 183 checkout `.../scratchpad/ans/tree2` (HEAD 49dfc8a); the card read at
`.../scratchpad/accard3/acceptance-sitting-card.md`. Nothing was changed in either checkout.

Tags used on every claim:
- **(a)** read in code or documents, with file:line and the exact words;
- **(b)** measured by me in the cloud (one single-threaded process under `nice -n 19`, public seed picture only);
- **(c)** not known on the headset.

Classes of each hit (task item 1): **A** document text a reviewed documentation change can edit; **B** text inside
the built application (needs a new build; SV7 and open decision 9 govern that); **C** a report key or field name
that stays and needs one explaining sentence; **D** a test that pins an A or B text.

---

## 0. Built commit against main (the check the task asked for)

(a) `git diff --stat 357b45b main -- sightcircuit/ scripts/` lists seven files: `sightcircuit/camera/first_use.py`,
`sightcircuit/camera/recognition_report.py`, `sightcircuit/commands/camera_hud.py`,
`sightcircuit/commands/camera_recognize.py`, `sightcircuit/commands/generate_status.py`,
`sightcircuit/hud/camera_stage.py`, `sightcircuit/sources/camera_helper.py` (215 insertions, 35 deletions).

(a) `git diff 357b45b main --` on `sightcircuit/camera/guide.py`, `sightcircuit/hud/display_guide.py`,
`sightcircuit/camera/confirmation.py`, `sightcircuit/hud/display_window.py`, `sightcircuit/hud/synthetic_picture.py`,
`sightcircuit/hud/still_panel.py`, `sightcircuit/detection.py`, `sightcircuit/camera/region.py` and
`sightcircuit/camera/guided_run.py` prints nothing (0 lines). **No canary text, no canary question, no
`canary_counts` logic, no threshold, detector, fps or frame cap differs between the built commit and main.**

(a) The `camera_hud.py` diff only adds `prime_ms` to `PASS_COUNTS`/`pass_counts`, a docstring clause and the
validation report's `schema_version` 8 to 9. The `camera_recognize.py` and `recognition_report.py` diffs are #167
("the path's first-use costs paid before anything is launched", schema 5, `prime_ms`, reason
`camera_path_prime_failed`). That change is **not** in the built commit. Its reason, `first_use.py:5-7`: "on a cold
host that took seconds, during which no other Python thread ran, the reader of the helper's stream and the presence
watch's heartbeat reader included (2026-12-03)". Consequence for the canary on 357b45b (reading of code, (c) on the
headset): the first frames after the reader is ready can be delayed by a cold first conversion. That falls in the
panel-alone part and lowers its frame count; it does not touch the print part or the window's cue timing, since the
camera half is a separate worker process.

---

## 1. Every place that words the positive control as a print

### 1.1 Code (class B unless said otherwise)

What the wearer is shown in the acceptance path (the paired window `camera_hud --synthetic-picture --window`) is
decided by `sightcircuit/hud/display_window.py`. It shows `display_guide.PLANS` on the last notice page
(`display_window.py:398`: `text += "\n\n" + " ".join(flows.PLANS[config.flow]) + ...`), and during the run the
camera half's `Guide.view(...).instruction` (`display_window.py:492`) or `CAMERA_DONE_TEXT` (`:490`). After the run
it shows the flow's questions (`FLOW_QUESTIONS`) and the result page (`display_guide.paired_lines`).
`guide.PLANS`/`START_REMINDERS` are used only by `camera_guide`'s own window (`camera_guide.py:683`, `:699`), not by
the paired window.

| # | file:line | Exact text | Class | When the wearer sees it | What it leads a wearer to do or think with the copy on a monitor |
|---|---|---|---|---|---|
| B1 | `sightcircuit/camera/guide.py:179` | `CANARY_PANEL_TEXT = "Keep your hands down and look straight ahead at the picture. Do not hold up the print yet"` | B | **During** the run, about the first 14 s after the reader is ready (the window's big text) | Speaks of a print the wearer does not have. It gives no word about keeping the monitor dark or out of view. A wearer who knows the plan may look toward the monitor "to be ready", and a lit monitor seen early is a horse in the panel-only part (fails the first line, section 6). |
| B2 | `sightcircuit/camera/guide.py:180-181` | `CANARY_PRINT_TEXT = ("Now hold the printed picture in front of you, near enough that it covers the picture in the " "headset, and keep it there")` | B | **During** the run, from the `in_view` mark, about 10 s | This is the only timing signal for the positive control. With a fixed monitor there is nothing to hold. The wearer must have been told beforehand, outside the application, what this text means for them (turn to the monitor, or someone lights it). Otherwise they may freeze, look for a print, or do nothing. "Near enough that it covers the picture in the headset" cannot be done with a fixed monitor; at desk distance it covers less (section 4). |
| B3 | `sightcircuit/camera/guide.py:184` | `Step("in_view", CANARY_PRINT_TEXT, "centre", ADVANCE_CLOCK, 10000, 6000, "", CANARY_PRINT_TEXT)` | B (the same text, also used as the "recording" text) | During | as B2 |
| B4 | `sightcircuit/hud/display_guide.py:173-176` | `"Stay seated. The headset shows a picture of horses over the middle of your view; a camera run " "without display starts once the picture is up.", "The screen says what to do: first hands down, looking at the picture; then hold the printed copy " "up. The camera run ends after about 30 seconds and the picture stays until the run ends. Two " "questions follow the run.", ...` | B (a plan sentence; by `display_guide.py:151-155` an instruction, changed by review only, not an owner-approved notice) | **Before** the run, on the last notice page above the bounds | It tells the wearer a print will be held up. A wearer briefed for a monitor reads a contradiction on the page in front of Start. |
| B5 | `sightcircuit/hud/display_guide.py:94` | `("print_held", "Did you hold the printed picture up when the screen asked?", (YES, NO), False)` | B (text) and C (key `print_held`) | **After** the run, one of the two questions | With no print, the honest answer is **No**. The card's reading requires it Yes (card line 264: "`picture_solid` and `print_held` `yes`"). A truthful wearer would fail a run whose counts passed, or would answer Yes to a question that is false as worded. |
| B6 | `sightcircuit/hud/display_guide.py:547-549` | `f"Picture only: {canary['label_frames_panel_only']} of {canary['frames_panel_only']} camera " f"frames had a {canary['label']}. Print held: {canary['label_frames_print']} of " f"{canary['frames_print']}. Outside the picture's time: {canary['frames_outside_picture']}."` | B (the words "Print held") and C | **After** the run, on the result page | "Print held: N of M" names the part after the mark. The wearer may read it as "frames in which a print was seen". Harmless once explained; it also counts frames after "That is all" (guide 1536-1538). |
| B7 | `sightcircuit/hud/display_guide.py:428-429` | `"The camera run has ended. The picture stays up until the run ends: keep your hands " "down and wait"` | B; no print word | During, after the camera half ends | No conflict. If the monitor is still lit and in view, nothing is counted any more (the camera has ended), so no harm. |
| B8 | `sightcircuit/camera/guide.py:218-222` | `"The headset shows a picture of horses. First keep your hands down and look at it, about 14 seconds.", "When the screen says so, hold the printed copy of the picture in front of you, near enough that it covers " "the picture in the headset, for about 10 seconds. Keep the headset on."` | B | Only in `camera_guide --script canary`'s own window (plan screen, before Start). **Not shown in the acceptance path** | none in the sitting |
| B9 | `sightcircuit/camera/guide.py:230` | `SCRIPT_CANARY: "Have the printed picture beside you, face down, when you click Start.",` | B | Only in `camera_guide`'s own window; **not shown** in the paired window | none in the sitting |
| B10 | `sightcircuit/camera/guide.py:593-594` | `f"{target} seen in {...} of {...} seconds " "while it was held in view."` | B; generic, not canary-specific | `camera_guide`'s own result screen only; the paired window uses `paired_lines` | none in the sitting |
| B11 | `sightcircuit/commands/camera_guide.py:1518-1519` | `"canary: the " "panel's picture alone, then its print held in view (camera_hud --synthetic-picture, " "item L21), no click"` | B (operator's `--help`) | Never the wearer; the operator's terminal on `--help` | none |
| B12 | `sightcircuit/commands/camera_guide.py:73-75` | `` ``canary`` (item L21): the panel's picture of horses alone for about 14 seconds, the wearer's hands down, then its printed copy held in view for about 10 seconds `` | module docstring (not shown) | Never | none (code comment; changes with any later build) |
| B13 | `sightcircuit/camera/guide.py:174-178` | `# ... then a printed copy of the same picture held in view, near enough that it covers the headset's picture, for the run's last ten seconds (row G8's positive control). The panel-alone span is marked ``out_of_view`` (no print in view) when the reader is ready, the print ``in_view``; a 30 s run whose reader is ready within 4 s fits both (14 s and 10 s).` | comment | Never | none. Note that "within 4 s" here disagrees with the guide's "within 6 s" (`camera-hud.md:1486`); see 5.3. |
| B14 | `sightcircuit/hud/display_guide.py:26-28` | `` ``canary_picture``, step L-D2's picture with the camera half's ``canary`` script (the panel alone, then the print held in view) `` | docstring | Never | none |
| B15 | `sightcircuit/hud/display_guide.py:455-460` | `` split at the camera half's ``in_view`` mark (the print held up) ... ``no_label_while_panel_only`` and ``print_detected`` say only what the counts say. `` | docstring | Never | none |

No print wording (read, (a)): `sightcircuit/camera/confirmation.py` (the picture notice `:79-88` and the paired page
`:200-245` speak of "a public test picture" and "a camera run ... beside it", never of a print, and they are
owner-approved: `:76-78` "Approved by the owner as written on 2026-11-30 ... pins it sentence for sentence"),
`sightcircuit/commands/camera_hud.py` (its `--synthetic-picture` help `:1794-1795` names no print),
`sightcircuit/commands/camera_recognize.py`, `sightcircuit/hud/synthetic_picture.py`, `sightcircuit/hud/still_panel.py`
(only "The step's canary shows a picture of a class absent from the room", `still_panel.py:3`). **The decision needs
no change to an owner-approved notice.**

### 1.2 Report keys and field names (class C: they stay, with one explaining sentence)

| file:line | Exact text |
|---|---|
| `sightcircuit/hud/display_guide.py:447-448` | `CANARY_KEYS = ("label", "basis", "frames", "frames_panel_only", "label_frames_panel_only", "frames_print", "label_frames_print", "frames_outside_picture", "no_label_while_panel_only", "print_detected")` |
| `sightcircuit/hud/display_guide.py:483-484, 490` | `counts["frames_print"] += 1`, `counts["label_frames_print"] += found`, `"print_detected": counts["label_frames_print"] > 0` |
| `sightcircuit/hud/display_guide.py:94` | question key `print_held` (copied into the report's `window.final_answers`) |
| `sightcircuit/hud/display_guide.py:548` | the result page's "Print held: ..." |
| `docs/templates/camera-hud-device-report.json:1018, 1019, 1022` | `"frames_print": null`, `"label_frames_print": null`, `"print_detected": null` |
| `docs/templates/camera-hud-device-report.json:1076-1079` | `"l_d2_canary": { "picture_solid": null, "print_held": null, ...` |
| card `acceptance-sitting-card.md:264` | `` `window.paired.canary.label_frames_print` at least 1 (`print_detected` true); `picture_solid` and `print_held` `yes` `` |

Explaining sentence needed (A): "`frames_print`, `label_frames_print`, `print_detected` and the result page's
'Print held' name the part of the camera run from the `in_view` mark to its end, whatever showed the picture; at
L-D2 by the owner's decision of 2026-12-06 the copy is a fixed monitor." For `print_held` a sentence alone is not
enough. The question's words (B5) ask about a printed picture held up, so the card must also say how the answer is
read (for example: the wearer answers Yes if they did the monitor action when the screen asked, and the Frame
manager writes down that the question's words speak of a print). Otherwise the answer is read under a question
that, as worded, is false of what was done.

### 1.3 Documents (class A), as on main shortly (tree2)

| # | file:line | Exact text |
|---|---|---|
| A1 | `docs/live-capture.md:858` (row L-D2, "What runs") | "the wearer is seated; a printed copy held in view for the last 10 s as the positive control." |
| A2 | `docs/live-capture.md:858` (row L-D2, acceptance) | "no horse while only the panel shows it; the print detected at least once;" |
| A3 | `docs/live-capture.md:1460` (row G8) | "reports no `horse` while only the panel shows it and at least one `horse` when a printed copy is held in view (the positive control)" |
| A4 | `docs/live-capture.md:831` (row L21) | "the camera-side script (`camera_guide --script canary`: the panel alone about 14 s, then the print about 10 s)" and "the guided window gets its camera-side script (the panel alone, then the print held in view); the procedure is written, with a run of at least 130 s (120 s asks for exactly 600 updates, no margin) and a print held near enough to match the picture's size" |
| A5 | `docs/live-capture.md:822` (row L12) | "any reading of the horse, the print or the bottle" (a statement of what the fourth review did not show; historical, can stay) |
| A6 | `docs/live-capture.md:164` (SV3) | "G8 accepted as written (step L-D2)" (no print word; it follows G8's wording, so once G8 is edited SV3 means the edited row) |
| A7 | `docs/guides/camera-hud.md:1447-1448` | "During the run: the camera half's script as text (the panel alone, then the print; or hold the bottle in the box)," |
| A8 | `docs/guides/camera-hud.md:1453-1455` | "for the canary, the counts: camera frames taken while only the picture was shown and how many had a horse, the same while the print was held," |
| A9 | `docs/guides/camera-hud.md:1477-1480` | "Preparation: print the picture the panel shows, `.cache/sightcircuit/evaluation/darknet-horses.jpg` (where the fetch puts it, checksum-pinned), and put the print beside the wearer, face down, before Start." |
| A10 | `docs/guides/camera-hud.md:1483-1485` | "then about 10 s with the printed copy held in view, near enough that it covers the headset's picture (the positive control)." |
| A11 | `docs/guides/camera-hud.md:1487-1489` | "a reader ready within 10 s still begins the print step, which is cut short by the run's end, and a later one leaves the print out (`out_of_time`: the step needs 6 s left to begin)." |
| A12 | `docs/guides/camera-hud.md:1531-1532` | "its `in_view` mark (the print held up) split the frames into panel-only and print;" |
| A13 | `docs/guides/camera-hud.md:1535-1538` | "and the print is detected when one print frame has a `horse`. Two edges of the reading: "Print held" counts the frames to the camera run's end, up to about 25 after the screen's "That is all";" |
| A14 | `docs/guides/camera-hud.md:1580` | "the canary's counts ("Picture only: … Print held: … Outside the picture's time: …")" (quotes B6; keep, with the C sentence) |
| A15 | `docs/guides/camera-guide.md:233-237` | "`--script canary` ... "Keep your hands down and look straight ahead at the picture. Do not hold up the print yet" for about 14 s, marked `out_of_view` when the reader is ready, then "Now hold the printed picture in front of you, near enough that it covers the picture in the headset, and keep it there" for about 10 s, marked `in_view`." (quotes B1/B2 exactly; keep the quotes, add a sentence) |
| A16 | `docs/guides/camera-hud.md:994-998` ("The canary's picture") | no print word; it routes to "the canary by window". Nothing to change there. |

Searched and found no print wording for the canary (a): `docs/poc-scope.md` (its canary rows 177, 187 and 195 speak
of the picture, the paired page and "no freeze"), `docs/on-device.md`, `README.md`, `docs/README.md`, `docs/status.md`,
`docs/status-data.json`, `docs/reference/*.md` (`reference/camera-hud.md:918-924, 1037` speak of the picture and "the
canary's counts" only), and the other guides. A new scope row in `docs/poc-scope.md` recording the decision is
missing (the decision is not recorded in tree2; `grep -i monitor` finds nothing about it).

### 1.4 The coordinator's draft card (class A for this purpose: a reviewed edit, no build)

| file:line | Exact text |
|---|---|
| card:40 | "The printed seed picture (Part 0 step 5) face down beside the seat, for L-D2." |
| card:71 | "**The seed picture.** Expect `c8f0a677…dcb4`. Print it on paper (a public test picture, not camera data) and lay the print face down beside the seat." (The checksum check at card:74 stays. Under the decision, the monitor's device must show this file, verified.) |
| card:234 | "The window (the wearer seated, the print face down beside them; ..." |
| card:256 | "**The run:** the screen asks first for hands down, looking at the picture (about 14 s), then to hold the printed copy up so that it covers the headset's picture (about 10 s);" and "**The window's questions:** ... "Did you hold the printed picture up when the screen asked?" (`print_held`)." |
| card:264 | "`window.paired.canary.label_frames_print` at least 1 (`print_detected` true); `picture_solid` and `print_held` `yes`" |
| card:266 | "Print held: 0 of 79." (rehearsal line; keep) |
| card:41, 220 | the screen rule; see section 2 |

The card has no separate briefing or dialog-label section. The task's example label "Read it; no screen in view" is
**not in the card** or anywhere in the scratchpad (grep). The card's only wearer-facing words about screens are card:41
and the owner question at card:220.

### 1.5 Tests (class D)

| Test | Assertion | Pins |
|---|---|---|
| `tests/test_paired_window.py:1038` `test_both_flows_give_the_window_its_pages_its_companion_and_a_display_worker_without_the_camera` | `:1046` `self.assertEqual(shown, " ".join(page) + tail)`, with `PICTURE_TAIL` at `:960-967` literally "...then hold the printed copy up. The camera run ends after about 30 seconds..." | B4, word for word |
| `tests/test_display_window.py:1025-1120` (`PlanSentenceTests`) | every count in `PLANS` tied to the flow's data ("Two questions follow the run" to `FLOW_QUESTIONS`) | B4's counts; a reworded canary plan with the same counts passes, a new count fails until tied |
| `tests/test_paired_window.py:84` `test_the_flows_their_steps_and_the_canarys_camera_script` | `:102` `self.assertEqual(guide.view(T0 + 19_000 * MS).instruction, guidance.CANARY_PRINT_TEXT)`; step labels and `record_ms` 14000/10000; `:96` `sum(record_ms) + 4000 <= 30 000` | B2 by constant, not by words; the timing |
| `tests/test_paired_window.py:297` `test_start_comes_after_both_notices_and_starts_the_display_first_and_the_camera_on_its_first_update` | `:318` `window.big.text() == guidance.CANARY_PANEL_TEXT`; `:321` `(window.big.text(), camera.marks) == (guidance.CANARY_PRINT_TEXT, ["out_of_view", "in_view"])`; `:323` the shown set | B1/B2 by constant; mark and text in the same tick |
| `tests/test_paired_window.py:104` `test_the_canarys_counts_split_the_frames_at_the_print_inside_the_pictures_time` | `:116-117` the whole `canary_counts` dict with `frames_print`, `label_frames_print`, `print_detected` | C keys |
| `tests/test_paired_window.py:578` `test_the_canarys_block_and_page_and_the_camera_reports_statement` | `:596-597` `label_frames_print` 1; `:599-600` every `paired_lines` line on the page | C and B6 by function |
| `tests/test_camera_hud_command.py:772` | `assertLessEqual({name for name, *_ in flows.FLOW_QUESTIONS[flow]}, set(wearer[step]))` for `l_d2_canary` | C: `print_held` must stay in the template |

No test pins the words of B5 (the `print_held` question), B1 or B2 literally (grep for "printed picture", "Do not
hold up", "face down" in `tests/`: none). A wording change of B1, B2 or B5 in a new build would break no test. A
change of B4 breaks `test_paired_window.py:1046` until `PICTURE_TAIL` is updated.

---

## 2. The rule on screens

| # | file:line | Exact text | Forbids a monitor showing only this public picture from another device? |
|---|---|---|---|
| S1 | `docs/live-capture.md:1460` (G8, last clause) | "no screen showing the Frame's output in the cameras' view" | **No**, as worded, provided the device is not showing the Frame's output (no mirror, no cast, no remote desktop, no copy of the window). If the picture were shown on a screen driven by the Frame itself (the Frame's desktop extended or fullscreen), it is "the Frame's output" and is forbidden. |
| S2 | `docs/live-capture.md:850-851` (rules before the device-step table) | "No screen showing the Frame's desktop, the replay window or the SteamVR mirror may be in the cameras' view during a run." | **No** as worded: it names three kinds, none of which this is. |
| S3 | `docs/guides/camera-hud.md:272-274` | "**No screen in the cameras' view.** No screen showing the Frame's desktop, the replay window or the SteamVR mirror may be in the cameras' view during a run." | The bold heading read alone forbids **every** screen; the sentence under it limits the rule to the three kinds. A Frame manager reading the heading would refuse the monitor. |
| S4 | card:41 | "No screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it, during any run." | **No** as worded. |
| S5 | card:220 | "Before the release, ask the owner "Is any screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it?" and note the answer (`operator_observations.no_screen_showing_the_frames_output_in_the_cameras_view`; G8's last clause is recorded by no run)." | The honest answer with the canary's monitor in view is "No", so the question does not catch it. Nor does it record the monitor's state (dark or out of view for the first part), which is now a condition of the run. |
| S6 | `docs/templates/camera-hud-device-report.json:1128` | `"no_screen_showing_the_frames_output_in_the_cameras_view": null` | field name (C); consistent with S1 |
| S7 | `docs/on-device.md`, `docs/guides/camera-guide.md`, `docs/guides/camera-recognize.md` | no screen rule found (grep for "screen", "mirror ... view") | not applicable |

**The clause each needs (A).** S1 (G8) and the L-D2 row: say what replaces the print, for example "...and at least
one `horse` when the same public picture is put in the cameras' view (the positive control): by the owner's
decision of 2026-12-06 a fixed monitor showing only that picture, fullscreen, from a device not connected to the
Frame, dark or out of the cameras' view until the `in_view` cue". G8's screen clause itself can stay ("the
Frame's output"). S2 and S3: add "A monitor that shows only the canary's public picture (`darknet-horses.jpg`,
checksum-verified), fullscreen, from another device that shows nothing of the Frame, is allowed at L-D2 only,
dark or outside the cameras' view until the screen's cue". S3's heading should be narrowed to match its
sentence ("No screen showing the Frame's output in the cameras' view"). Card S4/S5: add a second question before
the L-D2 release about the canary's monitor: what it shows, which device drives it, nothing else on it (no
notification, no taskbar, no other window), and that it is dark or out of view until the cue.

**Why the rule exists, as far as the documents say (a).** No document gives the reason in words. What they give:
G8's title is "G8. coexistence and no feedback (camera)" (`live-capture.md:1460`); the scope says that on the camera
route "'no detections from the HUD's own footprint' is replaced by the measured absence of feedback (row G8 ...)"
(`poc-scope.md:111-113`); and all three named screens show the Frame's own output (its desktop, the replay window, the
SteamVR mirror). The inference (mine, not a document's) is that the rule keeps the Frame's output from reaching the
cameras by another path, which would confound the feedback check. That a screen in view also changes what a detector
or observer sees is on record in two other contexts: `reference/hud-observation.md:351` ("229 contours, then 2,680
with a screen in view", the marker observer) and `reference/hud-development.md:241-242` ("the detector reported the
black footprint region itself as `tvmonitor`", a cloud result). Private content is not given as a reason anywhere I
found. Pixels are never saved in any case (section 3).

---

## 3. What is recorded

(a) The rule: `docs/live-capture.md:127-128` "Nothing is saved beyond counts, labels, boxes, timings and format
metadata." `docs/guides/camera-hud.md:1814-1819`: "It holds counts, labels, timings and format metadata ... It never
holds a pixel, a still, a preview or a calibration value. Labels and their display intervals are Camera Data under
the SDK agreement; the owner's consent of 2026-11-16 (decision 14) allows them to be shown to the wearer and saved
as counts, labels, boxes, timings and format metadata." The card's consent line, card:12: "Only counts, labels,
boxes, timings and format metadata are saved or sent."

(a) What a monitor in view can change: the camera report's per-frame record holds `"labels": result.labels` and up to
20 `detections` with boxes (`camera_recognize.py:146-148`, `MAX_LISTED_DETECTIONS = 20` at `:120`), and the report's
`labels_seen`. MobileNet-SSD's twenty classes include `tvmonitor` (`detection.py:26-27`: "... sofa train tvmonitor").
A monitor (lit or dark) may add `tvmonitor`, with its score and box, to some frames' labels and detections, and to
`labels_seen`. That is a label with a score and a box: **inside what may be saved.** E109 already recorded
`tvmonitor` among other names shown (`evidence/e109.md`, table, "Other names shown ... `tvmonitor` 0.58 s").
Nothing else changes. `canary_counts` reads only whether `"horse"` is in each frame's labels
(`display_guide.py:478`), so another label changes no count. The display report's `window.paired.canary` holds
counts only (`PAIRED_CAMERA_DATA`, `display_guide.py:425`). No new field is written.

(b) In my cloud probe (section 4.4), the picture on a plain background never gave `tvmonitor` at any score above 0
(no bezel or screen was simulated). (c) Whether the headset's camera sees a lit or dark monitor as `tvmonitor`, and
whether that competes with `horse` in the same region, is not known.

---

## 4. Geometry (from documents and code; no calibration content exists in the repository)

### 4.1 The panel (a)

`sightcircuit/hud/contract.py:461-468`: `layout_id "head-fixed-box-panel-v1"`, `width_px 512`, `height_px 512`,
`panel_width_m 0.9`, `distance_m 0.75`, `x_m 0.0`, `y_m 0.0`. `docs/reference/box-panel.md` ("Why these numbers"):
"2·atan(0.45 / 0.75) is 61.9°, the middle of the view" and "**The camera's field of view is not measured**, so the
panel's angular size cannot be derived from it and is not a calibration". The picture is letterboxed into 512x512
(`still_panel.py:121-127`, scale = min(512/773, 512/512)). The seed picture is 773x512 px (read from the JPEG
header of `.cache/sightcircuit/evaluation/darknet-horses.jpg`, (b)), so on the panel it is 512x339 px: **61.9°
wide and 43.3° tall** in the wearer's view (computed from those numbers; (c) whether the Frame draws it at that
angle).

### 4.2 The panel's footprint in the camera's picture (a)

No document gives numbers. `docs/live-capture.md` decision 12: "How large the footprint is will be known only once
B4 runs on the headset." The only related observation: E109 (`evidence/e109.md`) ran L-D4 with `--region
0.19,0.33,0.83,0.97 --rotation 90 --alignment 1,1,0,0,0`, that is the region mapped onto the whole panel without
scaling, and the wearer answered "Box position: "Overlapping, but offset". Offset: "Above". Size: "About the same"."
This is a coarse hint that that region spans roughly the panel's angle in the wearer's view, offset vertically.

### 4.3 How many degrees each candidate crop spans (an estimate, uncertain)

**Region to upright crop** (a: `region.py:174-196` crops the native frame, resizes to at most 960, then turns it 90°
clockwise; upright across = 1 - y, upright down = x, as `evidence/e105.md` states "`(1 - y, x)`"):

| Region (x0,y0,x1,y1) | Upright across (from y) | Upright down (from x) | Detector input |
|---|---|---|---|
| 0.19,0.33,0.83,0.97 | 0.03 to 0.67: **0.64** of the frame, centre 0.35 | 0.19 to 0.83: **0.64**, centre 0.51 | 960x960 then stretched to 300x300 (`detection.py:97-98`, "stretched to 300 × 300 without letterboxing") |
| 0.07,0.33,0.93,0.97 | 0.03 to 0.67: **0.64**, centre 0.35 | 0.07 to 0.93: **0.86**, centre 0.50 | about 714x960 then stretched to 300x300: the picture is **squashed vertically** by 0.64/0.86 = 0.74 |

**The two candidates have the same across span.** They differ only down. The across centre, 0.35, is where the
wearer's centre hold sat: E105 centre (0.32, 0.55) upright, E106 near (0.38, 0.48).

**Degrees per frame side, from the bottle's boxes** (the only scale in the documents). The bottle is "about 7 × 22
cm" (`camera-hud.md:749`; `synthetic_targets.py:39`, "0.22 * 0.75 / (0.9 * 0.3125) = 0.59 m"):
- E106 near hold ("about half a metre", the removal script): long side 0.348 of the frame, "cut at the region's raw
  left edge". 22 cm at 0.45 to 0.55 m is 27.5° to 22.6°, giving **at most 65 to 79° per frame side** (an upper bound,
  since the box was cut).
- E106 far hold, 0.234 of the frame, "1.3 to 1.5 times as far as the near one: roughly arm's length". At 0.60 to
  0.75 m, 20.8° to 16.7°, giving **71 to 89° per frame side**.
- E105 centre, 0.35 of the frame, distance not stated; no use.

Taking about 70 to 85° per frame side near the middle of the frame, assumed uniform over the crop (the camera model
is `kb_polar_spline`, a fisheye family, per `evidence/e102.md:116`; real spacing is not uniform and is not in the
repository):

| Region | Across | Down |
|---|---|---|
| 0.19,0.33,0.83,0.97 | 0.64 × 70–85 ≈ **45–55°** (E109's "About the same" points to up to ~62°) | the same, **45–55° (to ~62°)** |
| 0.07,0.33,0.93,0.97 | **45–55° (to ~62°)** | 0.86 × 70–85 ≈ **60–73° (to ~83°)** |

Uncertainty: about ±25 % at least. The bottle size is a nominal 7 × 22 cm. The distances are the instructed ones
("about half a metre"), not measured. The detector's box is not the bottle's outline. The fisheye spacing is
unknown. The left camera sits a few centimetres from the eyes (parallax at 0.4 m not computed). **(c) None of this
is measured on the headset.**

**What follows from this (estimate):** the crop across (about 45–62°) is no wider than the panel (61.9°). If the
crop is centred near the wearer's straight ahead (E105/E106 suggest it is), **the camera's crop lies behind the
opaque panel in the wearer's view.** A copy that fills the crop is hidden from the wearer by the panel. The wearer can
judge "near enough that it covers the picture in the headset" only from the copy's edges showing around the panel.
For a fixed monitor, the wearer cannot see whether its picture is in the crop.

### 4.4 Cloud probe: how much of the crop the picture must fill (b)

`.../scratchpad/canary/scale_probe.py`, output in `scale_probe.out`. MobileNet-SSD (the pinned model, OpenCV DNN,
one thread, threshold 0.5 as the camera half uses) on the seed picture scaled to a fraction of a plain canvas's
width and centred. The canvas is 960x960 for the square region, 714x960 for the tall one (stretched to 300x300 like
the real input). Backgrounds were grey 40, 127 and 200. Best `horse` score:

| Picture width / crop width | 1.0 | 0.8 | 0.66 | 0.5 | 0.4 | 0.33 | ≤0.25 |
|---|---|---|---|---|---|---|---|
| square (0.19,0.33,0.83,0.97) | 0.996–0.997 | 0.966–0.969 | 0.938–0.953 | **0.480–0.609** (passes on 2 of 3 backgrounds) | 0 | 0.28–0.30 | 0 |
| tall (0.07,0.33,0.93,0.97) | 0.991–0.992 | 0.938–0.950 | **0.430–0.589** (passes on 1 of 3) | 0.27–0.34 | 0.26–0.37 | 0 | 0 |

`tvmonitor` was 0.000 in every case. In this idealised case (a perfect digital copy, no fisheye, no screen glare, no
exposure change, no bezel, no room around it) the picture must fill **about two thirds or more of the crop's width
for the square region, and about four fifths or more for the tall region**, to pass 0.5 reliably. (c) What the
headset's camera makes of a lit monitor is not known. Real conditions can only be worse than this.

### 4.5 Table: monitors, distance, and share of the crop (computed; the crop's degrees are the 4.3 estimate)

The picture is fitted to a 16:9 screen by height (773/512 = 1.51 < 1.78). The 24-inch screen is 0.531 × 0.299 m,
so the picture is **0.451 m wide**. The 27-inch screen is 0.598 × 0.336 m, so the picture is **0.508 m wide**.
Distance d for an angular width θ: d = (w/2)/tan(θ/2). "Share of crop" = θ / crop-across, for crop-across 45° / 50°
/ 62°.

| Picture as wide as | θ | 24-inch: distance | 27-inch: distance | Share of crop width (45° / 50° / 62°) |
|---|---|---|---|---|
| the panel in view | 61.9° | **0.38 m** | **0.42 m** | 1.38 / 1.24 / 1.00 (fills the crop) |
| three quarters of it | 46.4° | 0.53 m | 0.59 m | 1.03 / 0.93 / 0.75 |
| half of it | 31.0° | 0.81 m | 0.92 m | 0.69 / 0.62 / 0.50 |
| a third of it | 20.6° | 1.24 m | 1.39 m | 0.46 / 0.41 / 0.33 |

At usual desk distances: the 24-inch at 0.6 / 0.7 / 0.8 / 1.0 m spans 41.2° / 35.7° / 31.5° / 25.4°, shares
0.92–0.66 / 0.79–0.58 / 0.70–0.51 / 0.57–0.41. The 27-inch spans 45.9° / 39.9° / 35.2° / 28.5°, shares 1.02–0.74 /
0.89–0.64 / 0.78–0.57 / 0.63–0.46.

Read against 4.4 (an estimate on an estimate): for the square region the picture should be within about 0.5–0.6 m
(24-inch) or 0.55–0.7 m (27-inch). For the tall region, within about 0.45–0.55 m (24-inch) or 0.5–0.6 m (27-inch),
and centred in the crop. A monitor at the back of a desk (0.7–1.0 m) is at or below the probe's failing shares,
before any real-world losses. The owner's option text says the same in words: "from a desk it fills less of the
view". The vertical squash of the tall region (4.3) lowers the score at the same width (4.4).

---

## 5. Timing and counting from the code

### 5.1 When the `in_view` mark is recorded against the text change (a)

- The window's clock: `display_window.py:94` `TICK_MS = 50`. Each tick, `tick_run` (`display_window.py:483-494`) first
  calls `self.camera.tick(now)` and then sets the big text from `self.camera.instruction(now)`.
- `camera.tick` (`camera_hud.py:1489-1494`): `for label, monotonic_ns in self.guide.advance(now_ns):
  self.worker.mark(label, monotonic_ns)`. `Guide.advance` (`guide.py:309-338`) records the mark with
  `"monotonic_ns": now_ns`, the tick's time, when the step begins. `Guide.view` (`guide.py:340-363`) shows the new
  step's text from that same `now_ns`.
- So **the mark and the text change are on the same 50 ms tick, the mark's time being the tick's clock reading, taken
  just before `setText`.** The text is on the glass at the window's next repaint after that (not measured on the
  headset). Pinned in the cloud by `test_paired_window.py:321` (text and marks change together).
- The wearer's reaction (read the text, then act) comes after the mark. Frames in that reaction time count to the
  print part (5.4).

### 5.2 How long each part lasts, and when the reader is late (a)

- `guide.py:182-185`: `Step("out_of_view", ..., ADVANCE_CLOCK, 14000, 1000, ...)` and `Step("in_view", ...,
  ADVANCE_CLOCK, 10000, 6000, ...)`: record 14 s (needs 1 s left), then 10 s (needs 6 s left).
- The budget is counted from the camera half's start (`camera_hud.py:1432`, `Guide(..., started_ns=now_ns)`;
  `guide.py:302-303` `remaining_ms = max_seconds*1000 - elapsed`). The camera half starts when the bridge has
  presented the picture's first update (`display_window.py:47-52`). The steps start only once the reader's `ready`
  is accepted (`guide.py:312`, `camera_hud.py:1451-1454`).
- With the reader ready at r seconds after the camera half's start: `out_of_view` at r, `in_view` at r + 14 if 30 -
  (r + 14) ≥ 6, that is **r ≤ 10 s**. Both parts whole if r + 24 ≤ 30, that is **r ≤ 6 s** (the guide,
  `camera-hud.md:1486`). The code comment `guide.py:178` and the test `test_paired_window.py:91-96` say "within 4 s"
  (4 s of slack checked); the 2 s difference is the comment's margin, not a different rule.
- **r > 10 s:** `out_of_time` (`guide.py:315-318`). There is no `in_view` mark, the screen says `TEXT_OUT_OF_TIME`
  "There is not enough time left for the next step. The run ends by itself" (`guide.py:197`), and
  `canary_counts` has `print_ns = None`, so **every frame in the picture's time counts as panel-only**
  (`display_guide.py:480-488`): `print_detected` false. A monitor lit on a clock or by a helper anyway would then put
  horses in the panel-only part.
- After `in_view`'s 10 s, the screen says `TEXT_FINISHED` "That is all. The run ends by itself" (`guide.py:196`,
  `:357-358`), but the camera keeps running to its own bound. Frames after the mark still count to the print part
  (5.4).

### 5.3 Frames per second and frames per part (a, then estimate)

- `recognition_report.py:35` `DEFAULT_FPS = 5`; `guided_run.py:114` `max_frames = min(MAX_FRAMES, seconds * fps)`, so
  30 × 5 = **150 frames** (card:254, "150 frames, 30 seconds, 5 frames a second, cameras 0"). The Processor takes only
  the latest frame and drops frames older than `MAX_DISPLAY_AGE_MS` (1000 ms) as stale (`camera_recognize.py:211-215`,
  `contract.py:90-91`).
- Measured on the headset once, for another step: E109 "148 emitted and processed at 4.93 a second" (a, a recorded
  device result for L-D4, not the canary).
- Estimate: panel-only ≈ 14 s × 5 ≈ **70 frames**; the print part takes the rest up to 150, ≈ **80 frames** (≈ 10 s
  cued plus ≈ 6 s after "That is all"). The cloud rehearsal on fake frames gave "Picture only: 0 of 71 ... Print held:
  0 of 79" (card:266). (c) Not known on the headset. On the built commit a cold first conversion can stall the
  first frames (section 0).

### 5.4 What makes "horse" one of a frame's labels (a)

- Detector: the camera half's `guided_run.Config` defaults, `detector: str = DEFAULT_DETECTOR`, `threshold: float =
  POC_THRESHOLD` (`guided_run.py:67-68`). `camera_half_config` (`camera_hud.py:1621-1627`) passes neither, so the
  defaults stand: `DEFAULT_DETECTOR = "mobilenet-ssd"` and `POC_THRESHOLD = 0.5` (`detection.py:270, 273`). The camera
  half's `--threshold` option does not exist; `camera_hud --threshold` is "--camera" only (`camera_hud.py:1851`).
- Model: "Pascal VOC MobileNet-SSD through OpenCV DNN on CPU (20 foreground classes)" (`detection.py:95`), input
  "stretched to 300 × 300 without letterboxing" (`:97`). The prototxt's DetectionOutput: `nms_threshold: 0.45`,
  `top_k: 100`, `keep_top_k: 100`, `confidence_threshold: 0.25` (read from the pinned asset).
- `decode_ssd` (`detection.py:66-92`) keeps every row with score ≥ 0.5, a foreground class and a non-empty box.
  There is **no per-class threshold and no top-k beyond the network's 100.**
- `labels` is the sorted set of all kept detections' labels (`frame.py:176-177`), recorded whole per frame
  (`camera_recognize.py:146`). Only the listed `detections` are cut at 20 (`:147`, `MAX_LISTED_DETECTIONS = 20`).
- With a region, the crop is detected and the boxes mapped back; the labels are unchanged (`camera_recognize.py:220-226`).

### 5.5 What the wearer sees, and where (a and c)

- (a) The window is "a window on the Frame's desktop, worked with the controller's pointer"
  (`camera-hud.md:1070-1071`). During the run it shows "Step L-D2", "The run is on." (`display_window.py:115`) and the
  cue in its big label (`display_window.py:489-494`). The canary's picture is "opaque and covers the middle of the
  view, about 62 degrees wide" (`confirmation.py:82-83`).
- (c) **No document or code says where the window appears in the headset relative to the head-fixed panel, or whether
  the opaque panel hides it.** The card says only "If no window appears in the headset within 30 seconds" (card:122).
  Whether the wearer can read the cue at all while the picture is up has not been observed on the headset. The canary
  by window has never run there (G8 "Not run", `live-capture.md:1460`). If the window is behind the panel, the wearer
  never sees the `in_view` cue, and the positive control depends on it.

---

## 6. The pass line's logic (a: `display_guide.py:453-490`)

- A frame counts at all only if every frame has an `observed_ns` integer, a `labels` list of strings and no
  `run_detector_failed`. **Any frame that breaks this makes `canary_counts` return `None`** (no counts), and the
  result page then has no canary line (`:465`, `:477`).
- `frames_outside_picture`: frames with `observed_ns` outside [first, last presented update]. They judge nothing.
- `frames_print` / `label_frames_print`: frames inside the picture's time with `observed_ns >= print_ns`, the `in_view`
  mark's time (`:481-484`).
- `frames_panel_only` / `label_frames_panel_only`: every other frame inside the picture's time, **including all of
  them when there is no `in_view` mark** (`:485-487`).
- "No horse while only the panel shows it" = `no_label_while_panel_only` = `frames_panel_only > 0 and
  label_frames_panel_only == 0` (`:489`). **One frame with `horse` before the mark fails it.** Causes with a monitor:
  the monitor lit and in the crop before the cue, for example lit early, never darkened, the head turned toward it
  early, or a reflection of it; an operator lighting it on a clock while the reader was late (5.2); the `in_view` step
  never reached (r > 10 s) while the monitor was lit anyway; or any other horse in view. A dark monitor that the
  detector calls `tvmonitor` does not fail it (section 3).
- "The print detected at least once" = `print_detected` = `label_frames_print > 0` (`:490`). **One frame with
  `horse` at or after the mark is enough.** Every frame from the mark to the camera run's end counts, including the
  wearer's reaction time after the cue and the ≈ 6 s after "That is all" (guide `camera-hud.md:1536-1538`). So a copy
  in the crop at any moment after the cue, until the camera ends, can satisfy it. Frames without a horse in that part
  harm nothing.
- Neither line decides the row: "It decides nothing about the row" (`display_guide.py:459-460`); the card reads both
  together with `print_held` `yes` (card:264).

---

## Summary of what the decision touches

1. **Documents (A), editable by a reviewed docs change:** rows L-D2 and G8, and the L21 row, in
   `docs/live-capture.md`; the rule paragraph `live-capture.md:850-851`; the guide's screen bullet
   (`camera-hud.md:272-274`, whose heading says more than its sentence); the guide's "canary by window" (preparation,
   the 10 s part, the reading, "What the window shows"); `camera-guide.md:233-237` (needs one sentence beside the
   quotes); a new scope row in `docs/poc-scope.md`; the card's lines 40, 41, 71, 220, 234, 256 and 264.
2. **Application text (B), unchanged since 357b45b and needing a new build to change:** the run's two cues (B1, B2)
   during the run; the plan sentence on the last notice page before the run (B4); the `print_held` question after the
   run (B5); "Print held" on the result page (B6). B5 is the one with a consequence: a truthful No fails the card's
   reading. Under SV7 and open decision 9 these stay as built unless decision 9 brings a new build. No owner-approved
   notice mentions a print.
3. **Keys (C):** `frames_print`, `label_frames_print`, `print_detected`, `print_held`, "Print held". Keep them, with
   one sentence (and a reading rule for `print_held`).
4. **Tests (D):** only `test_paired_window.py:1046` (via `PICTURE_TAIL`, `:960-967`) pins print words literally (B4);
   the others pin constants and keys.
5. **Risks shown by code and geometry (not tried on the headset):** the crop lies behind the opaque panel, so the
   wearer cannot see the monitor's picture in the crop. At desk distance the picture fills about 0.4–0.8 of the crop's
   width, against a cloud threshold of about 0.66 (square region) or 0.8 (tall region) on ideal input. The cue that
   times the control may be hidden by the panel (where the window sits is not documented). A monitor lit before the
   mark fails the first line. A late reader (r > 10 s) leaves no print part at all.
