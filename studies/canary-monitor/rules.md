# Check of procedure.md section 4 (a) to (e) against the rules and the documents

Cloud work only: I read documents and code and ran the documentation checks and the test modules named below in a
scratch copy. Nothing touched the headset, and nothing here approves a run, opens a gate or accepts a row. Tags:
**(a)** read in code or documents (file:line, exact words); **(b)** measured by me in the cloud; **(c)** not known
on the headset.

## What I checked first (facts the findings rest on)

- (b) `<checkout>` is at main **6589156** (#183 merged), not f10b15e. `git diff --stat 49dfc8a 6589156`
  is empty, so tree2 (HEAD 49dfc8a) holds exactly main's files. `git diff --stat 357b45b 6589156 -- sightcircuit`
  lists 7 files (first_use.py, recognition_report.py, commands/camera_hud.py, commands/camera_recognize.py,
  commands/generate_status.py, hud/camera_stage.py, sources/camera_helper.py). None of the files the procedure
  quotes is among them, so its code quotes hold for the built commit 357b45b.
- (a) The code quotes are exact: `sightcircuit/camera/guide.py:179-181` (the two cues),
  `sightcircuit/hud/display_guide.py:173-176` (plan sentence), `:94` (`"Did you hold the printed picture up when the
  screen asked?"`), `:428-429`, `:478-490` (`canary_counts`), `confirmation.py:82-83`, `region.py:186-187`,
  `guided_run.py:68`, `detection.py:273`, `contract.py:461-468` (`panel_width_m: float = 0.9`,
  `distance_m: float = 0.75`). `print_held` is not in `QUESTION_CUES` (`display_guide.py:101-102`), so the window
  asks it after every canary run, the late-reader run included.
- (b) `sha256sum .cache/sightcircuit/evaluation/darknet-horses.jpg` gives
  `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4`, as `evaluation/seed.json:47` pins it; the file is
  773 × 512 px.
- (b) The owner's question, the label "Fixed monitor", the option text, the Frame-manager question "can i display
  this fullscreen on a monitor instead?" and the three option labels not picked are in the 4(a) row **character for
  character** as in `owner-answers-2026-12-06.md`, Batch 6 (I checked by script; no non-ASCII character in either).
- (a) Computed checks of section 0.6: 2·atan(0.45/0.75) = 61.9°; 0.75/0.9 = 0.83; 16:9 picture width 1.51 × screen
  height; 24-inch 0.45 m → 0.38 to 0.52 m; 27-inch 0.51 m → 0.43 to 0.58 m; 55-inch 1.03 m → 0.88 to 1.19 m. All as
  written.

## Edits applied in the scratch copy, and the checks

Copy: `cp -a .../scratchpad/ans/tree2 .../scratchpad/canary/rules-copy`. Applied by
`.../scratchpad/canary/tools/apply_edits.py` (each old text found exactly once, whitespace-insensitive): 4(a) the
scope row after the row "The engineering assessment's pull request (2026-12-06)"; 4(b) L-D2 "What runs", L-D2
acceptance, G8, the exit-criteria paragraph, the L12 later-build item (not the optional sentence after line 851);
4(c) the preparation, the procedure, the sentence on the built words (as its own paragraph before "The picture then
stays up until"), the reading paragraph, the screen bullet (not the optional camera-guide sentence). Only
`docs/live-capture.md`, `docs/guides/camera-hud.md` and `docs/poc-scope.md` differ from tree2 (`diff -rq`, pycache and
`artifacts/` excluded). A character diff of rows L-D2, G8 and L12 shows changes only inside the quoted spans.
To let the guide-pinning tests run, I copied the built bridge `artifacts/overlay-bridge/` into the copy's ignored
`artifacts/`.

Results (b), each run alone under `nice -n 19`, single-threaded:

| Command (in rules-copy) | Result |
|---|---|
| `python3 scripts/check_docs.py` | `Documentation links and compatibility anchors are valid.` exit 0 |
| `python3 scripts/generate_status.py --check` | no output, exit 0 |
| `python -m unittest tests.test_gates` (reads the gate table of live-capture.md) | `Ran 7 tests in 16.332s OK` |
| `python -m unittest tests.test_workflows` (work-order structure, routes) | `Ran 20 tests in 0.240s OK` |
| `python -m unittest tests.test_check_docs` | `Ran 14 tests in 0.040s OK` |
| `python -m unittest tests.test_generate_status` | `Ran 17 tests in 0.121s OK` |
| `python -m unittest -v tests.test_camera_hud_command.GuideAndTemplateTests` (pins the guide's sentence "No screen showing the Frame's desktop, the replay window or the SteamVR mirror may be in the cameras' view", the guide's 15 commands and the template) | without the bridge: 3 skipped; with it: `Ran 3 tests in 0.065s OK` |
| `python -m unittest tests.test_camera_hud_command` (whole module) | `Ran 66 tests in 13.118s OK (skipped=42)` (the skips need the fake helper, seed images in the copy or the OpenVR SDK; none of them reads a document) |

Nothing failed. No test pins the old print wording of the rows or the guide (grep over `tests/`; the only print
text pinned is the code's plan sentence, `tests/test_paired_window.py:963`, `PICTURE_TAIL`, which no edit here
changes). Disclosure: `check_docs.py` and `test_workflows` run `git ls-files` inside the copy themselves (read-only,
as the task required these commands); and I ran `git status --short` once in each checkout (read-only; both clean),
which git may use to refresh its index stat cache. No other git command touched either checkout or the copy.

---

## must_fix

### M1. The scope row does not say what the decision leaves open (4(a))

Where: 4(a), the row "The canary's copy on a fixed monitor (2026-12-06)".
Problem: it says the window's words are not changed and that no run, gate or row is approved, but not that the
answer leaves open how the monitor is kept dark or out of view (the procedure's own question 1 in 4(e)), the
distance (an estimate in the guide, not the owner's), whether a check run comes first (question 2 in 4(e)), or the
build (decision 9). It also gives the `print_held` reading as if it came with the answer; it is the coordinator's
reading.
Replacement: before "None of it has been tried on the headset." insert:

> The answer does not decide how the monitor is kept dark or out of the cameras' view until the cue, how near the wearer sits to it, whether a camera check of the monitor runs before the sitting, or which build the sitting uses (decision 9 of [stable version 1](live-capture.md#stable-version-1), still open); how the window's question is answered in the sitting is the coordinator's reading, which the wearer is given before the run, not part of the owner's answer.

(If questions 1 and 2 of 4(e) are answered before the pull request, record those answers in this row in the same
form instead of naming them as open.)

### M2. The guide fixes a method the owner is being asked to choose (4(c) against 4(e) question 1)

Where: 4(c), preparation ("Until the window's second cue the monitor is dark: a slide show ... which the wearer
pulls away at the cue."), procedure ("the wearer faces the dark monitor ... does not click", "presses "next" twice
(or pulls the board away)", "The two black slides mean ..."), the built-words sentence ("pressed "next" (or pulled
the board away)").
Problem: 4(e) question 1 asks the owner to choose "Black until you click", "Covered until you uncover it" or "Beside
you until you turn". The guide edit writes K with C as a fallback before that answer. If the owner picks one, the
guide must carry that one only (the card already says "The coordinator keeps only the variant the owner chooses");
if the owner picks T, the guide's "straight ahead", "faces the dark monitor" and the clicks are false.
Replacement: apply 4(c) only after the answer, with these changes.
- If "Black until you click": delete "Where that cannot be set up, the picture is fullscreen in a viewer behind a
  stiff opaque board at least 5 cm larger than the whole monitor, which the wearer pulls away at the cue. "; replace
  "A lower brightness is not dark (a dimmed picture was still found in the cloud), and a cloth or a board smaller
  than the screen does not hide it." with "A lower brightness is not dark (a dimmed picture was still found in the
  cloud)."; delete " (or covered)", " (or pulls the board away)" and " (or pulled the board away)".
- If "Covered until you uncover it": replace from "Until the window's second cue the monitor is dark:" through
  "which the wearer pulls away at the cue." with
  > Until the window's second cue the monitor is covered: the picture is fullscreen in a viewer, with nothing else on the screen, behind a stiff opaque board at least 5 cm larger than the whole monitor on every side, which cannot slip and which the wearer pulls away to the floor at the cue.

  replace "is black (or covered) and straight ahead" with "is covered, with no light of the picture showing through
  or around the board, and straight ahead"; replace "the wearer faces the dark monitor, which the headset's picture
  now hides, and does not click" with "the wearer faces the covered monitor, which the headset's picture now hides,
  and leaves the board where it is"; replace "presses "next" twice (or pulls the board away)" with "pulls the board
  away to the floor"; delete "The two black slides mean that one stray click before the cue leaves the screen dark; "
  and capitalise the following "any" to "Any"; replace "the monitor stays dark" with "the board stays where it is";
  replace "pressed "next" (or pulled the board away)" with "pulled the board away".
- If "Beside you until you turn": the preparation's placement and method sentences and the procedure need new text
  (none exists in procedure.md for the guide), written and reviewed before the pull request; at least:
  > The monitor stands at the wearer's side, at least 90 degrees from straight ahead, showing the picture fullscreen, so that it is out of the cameras' view until the cue; the wearer sits on a swivel chair, and at the second cue turns slowly to face it and stops when its edges show equally on both sides of the headset's picture, the eyes then between 0.85 and 1.15 times the picture's width from the screen.

## should_fix

### S1. Nobody confirms the checksum on the monitor's device (4(d) dialog question 1)

Where: 4(d), dialog question 1 ("Canary monitor"), and the [C] variant sentence.
Problem: Part 0 step 5 and the guide preparation require the SHA-256 checked on the monitor's device ("the two
must match"; "its SHA-256 checked on that device"), but the Frame manager "see[s] none of this" and no dialog asks.
Replacement: in question 1, after "It is driven by a device that shows nothing of the Frame." insert
"The picture's file on that device gave the same SHA-256 as on the Frame (c8f0a677…dcb4)." The [C] wording of
question 1 keeps that sentence.

### S2. "Allowed at L-D2 only" contradicts setting the monitor up before the sitting (4(d), card line 41)

Where: 4(d), new line 41.
Problem: L-D3 runs before L-D2, and the procedure (K4, Part 0 step 5) sets the show up, black on slide 1, before the
headset goes on, so the monitor stands in view during L-D3. The sentence also reads as if the monitor were one of
the forbidden screens, which by G8's clause ("no screen showing the Frame's output in the cameras' view",
`docs/live-capture.md:1460`) it is not.
Replacement:
> No screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it, during any run. The canary's monitor is not such a screen: it shows only the canary's picture, from a device that shows nothing of the Frame; it may stand in view, black (or covered), from the start of the sitting, shows the picture only from L-D2's second cue, and is switched off before B4 is staged.

### S3. The L12 item extends the owner's rule on plan sentences to the cues and the question (4(b))

Where: 4(b), the L12 later-build item: "the new words are instructions and a question, changed by review and not by
the owner's approval of a notice, and".
Problem: (a) the owner's answer of 2026-12-03 (`docs/poc-scope.md:196`, `display_guide.py:151-155`) is about the plan
sentences (`display_guide.PLANS`) only. No document says who approves new words for the cues (`guide.py:179-181`)
or the question (`display_guide.py:94`).
Replacement:
> the plan sentence is an instruction, changed by review alone by the owner's answer of 2026-12-03; the cues and the question are not notices either, and no decision yet says who approves their new words; and

### S4. The reading paragraph places the picture at the mark (4(c))

Where: 4(c), reading paragraph: "its `in_view` mark (the second cue, when the monitor's picture is shown)".
Problem: (a) the mark is recorded on the tick the second cue appears (`display_guide.py:478-484` splits at it); the
picture appears only after the wearer acts, so the first frames after the mark have no picture.
Replacement: "its `in_view` mark (the second cue, after which the wearer shows the monitor's picture)".

### S5. The guide's preparation does not say who sets the monitor up (4(c); part (d)'s rule)

Where: 4(c), preparation: "A device that shows nothing of the Frame (no mirror, stream, cast or remote desktop of it)
shows the picture the panel shows,".
Problem: the guide is the Frame manager's procedure; written in the passive, its preparation reads as the Frame
manager's task, which the card avoids ("set up by the owner", "You see none of this").
Replacement: "The owner sets the monitor up; the Frame manager prepares nothing on it. A device that shows nothing of
the Frame (no mirror, stream, cast or remote desktop of it) shows the picture the panel shows,".

### S6. The guide cites a cloud study that is recorded nowhere in the repository (4(c))

Where: 4(c), preparation: "The window is an estimate from the camera's guessed angle and from a cloud study on
synthetic scenes, in which".
Problem: the study exists only in the coordinator's scratch files; `docs/documentation-plan.md` asks that results be
recorded once and kept apart by kind. A reader cannot trace the 0.6 to 0.7 figures.
Replacement: "The window is an estimate from the camera's guessed angle and from the coordinator's cloud study of
2026-12-06 on synthetic scenes (not recorded as evidence), in which" (or record the study's tables in the completion
notes and link them).

### S7. The briefing primes the wearer about a change in the view (4(d) dialog question 3)

Where: 4(d), question 3: "The monitor lighting up is part of the room; a freeze, black, grey, green, a colour change
over the whole view or judder still counts as a passthrough change, as always." (and the rationale at procedure
lines 176-178, "so the wearer is told beforehand what to expect").
Problem: the wearer cannot see the monitor light (it is behind the opaque picture, `confirmation.py:82-83`); whether
the camera's exposure moves when it lights is (c). Telling the wearer in advance that the lighting is "part of the
room" invites them to put a change they see down to it; the rule is that any change to the passthrough image during
a step or its watch stops the camera track, and the briefing must not lean on that.
Replacement: "A freeze, black, grey, green, a colour change over the whole view or judder counts as a passthrough
change, as always, whatever its cause."

### S8. The proposed check run's own window speaks of a picture in the headset and of a print (4(e) question 2, section 2)

Where: section 2 ("A check before the sitting") and 4(e) question 2.
Problem: (a) `camera_guide --script canary` in its own window shows `guide.py:220` "The headset shows a picture of
horses. First keep your hands down and look at it, about 14 seconds." and `guide.py:230` "Have the printed picture
beside you, face down, when you click Start." In that run nothing is in the headset, so the first is false. Such a
run is also not one of the runs the owner has reopened; question 2 asks for it, and it would still need the owner's
word at the time.
Replacement: add to section 2, after "The exact command and record belong on that run's own card.": "That card must
tell the wearer that the window's words about a picture in the headset and a printed picture do not hold in that
run (`guide.py:220`, `:230`): nothing is in the headset, and the print is the monitor."

## notes

- N1. procedure.md line 13 is right that main is 6589156 (b); the task text's "main f10b15e, #183 in CI" is out of
  date. tree2 equals main (b).
- N2. Searched and found nothing that the edits leave contradicting (a): SV3 (`live-capture.md:164`, "G8 accepted as
  written") and the goal paragraph (`:95-96`, "accepted rows G8 and G10 as written") read the row as edited, which the
  new exit-criteria sentence covers; L20 has no print; `docs/status-data.json`, `README.md`, `docs/README.md`,
  `docs/reference/*.md` have no print wording for the canary; the template keeps the keys `frames_print`,
  `label_frames_print`, `print_detected` (`docs/templates/camera-hud-device-report.json:1018-1022`) and
  `wearer_observations.l_d2_canary.print_held` (`:1078`), and `no_screen_showing_the_frames_output_in_the_cameras_view`
  (`:1128`) matches G8's clause. L21's "a print held near enough to match the picture's size" is the item as it was
  asked and can stay. The guide's "What the window shows" (`camera-hud.md:1447-1455`, "then the print", "while the
  print was held") describes the build and is covered by the built-words paragraph, which sits about 30 lines later;
  a pointer there would help a reader.
- N3. Distance window (computed): the procedure uses angle ratios. With a rectilinear model the share at 1.15 × for
  the 62° crop is tan(23.5°)/tan(31°) = 0.72, not 0.75, still just above R2's 0.7. The cameras sit some centimetres
  in front of the eyes, which makes the picture larger in the crop than the eye rule says (helps). Whether the crop is
  rectilinear is (c).
- N4. Smallest edit: in L-D2 "What runs", "; the window's words still say a print" is not needed to make the row
  true (L12 and the guide say it); it can go.
- N5. The exit-criteria edit leaves one line of 107 characters in a paragraph wrapped at about 76. Rewrapped:
  > be added to one (the owner added none), and decisions 11 and 12 and the
  > owner's answer of 2026-12-06 on the canary's copy are three cases in which,
  > on the owner's word, a row's wording may be edited by a reviewed edit: to
  > name the record that shows a condition, the condition staying as it is
  > (decision 11, so edited in rows L-D4 and G10 by the owner's decision of
  > 2026-12-06), to say which solution of B4's step a run uses (decision 12,
  > still open), or to name what shows the canary's positive control (rows L-D2
  > and G8: a fixed monitor in place of a printed copy, the condition staying as
  > it is; [scope](poc-scope.md#architecture-decisions-2026-11-07)).
- N6. Scope row: a clock time has a precedent among the rows of 2026-12-06 ("12:40 EST that day"), but "(that
  session's corrected time)" cannot be understood by a public reader; "at 13:56:09 EST" alone, or no time, is enough.
- N7. Card quotes: the "Old" of card line 71 abbreviates the checksum (`c8f0a677…dcb4`); the card has it in full. The
  new line 40 replaces only its first sentence; "One bottle, about 7 cm wide and 22 cm tall, within reach, for B4,
  L-D4 and L-D5." must stay.
- N8. 4(e) headers "Monitor hidden how" (18 characters) and "Check monitor first" (19) are longer than any header the
  owner has been shown so far (longest "Arcturus updates", 16). If the dialog limits headers, "Monitor dark?" and
  "Check first" fit.
- N9. Part (d) checks, otherwise passed (a): every dialog question has a header and every choice a label with its
  text; no choice approves a run ("I go on when you give your word for this step", "I release when you tell me to");
  the briefing sentences say the monitor's device "shows nothing of the Frame", which agrees with G8's clause; nothing
  asks the Frame manager to prepare the monitor or to put anything of the Frame on it. The two questions after Close
  (6, 7) are asked in item 9's manner (words, answers written word for word), not by dialog, so they need no labels.
- N10. No private data, session id, headset path, vendor SDK text or model identifier appears in 4(a) to 4(c).
