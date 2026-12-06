# Sources check: acceptance sitting card, revision accard5 (859 lines)

Text check only, done by reading and small text comparisons. Nothing was run, built or rehearsed, and nothing touched the headset. Main was read at ca02d42. "card:N" means line N of `accard5/acceptance-sitting-card.md`. Each finding gives the card line, the problem, the source and the exact replacement text.

## Verdict

The card is close to its sources but cannot be issued as it stands. It has four must_fix findings:
- a reading that goes against the Frame manager's own dialog rule, stated as if it were settled;
- the missing sentence on the rows' edit for the monitor;
- a decision presented as an assumption that no question asks;
- the missing sentence on the rows' edit for option (a).

It also has fifteen should_fix findings.

The following were found correct:
- the Stop run block, word for word against `stoprun/stop-run-block.md`, except the one change the change log names;
- the eight edits that go with the Stop run block;
- every flag, file name and printed line of the extraction script;
- the page's keys, counts, digest and dry run;
- the region sentences;
- the placeholders table, which covers every placeholder in the body;
- every quotation of the owner.

## must_fix

### M1. card:156 (also card:172, card:203, card:771): Dialog B open while the window runs

**Problem.** The card says "Before the release, while the window holds Start off, Dialog B is allowed: nothing can start before the release." The Frame manager's own answer of 20:20 UTC (fm-all/20261206T202056Z-32339.md, item 1) says the card "should never have one open while a window can be running". During the hold the window's process is running. While Dialog B is open, the Frame manager can do none of these: act on a standby, press Ctrl-C, or receive a peer's message. The change log (section 3, conflict 2) admits the conflict and asks for the Frame manager's review. The card itself, though, states the exception as settled, with no condition that the Frame manager has accepted it. The same method was used on 2026-12-06 (E114: "Ready, release Start" at 13:27:57, during the hold), but the Frame manager's rule came after that.

**Source.** Override (2); questions-batch-7.md notes, first bullet ("no dialog open while a window can be running").

**Replacement for card:156**, third bullet:

> - **No dialog while a window can be running, with one exception you confirmed.** A dialog of yours blocks you entirely until it returns: no release file, no Ctrl-C, no reading, no messages. So none is open from your release (the `touch` line) until the window's process has ended and the run terminal's prompt is back. The one exception is Dialog B, which is open while the window holds Start off. You confirmed it on `<FM_DIALOG_B_CONFIRMED>`, after I put this card to you: before the release nothing can be launched, the record stays unspent, and on 2026-12-06 (13:27:57) the release was given this way. While Dialog B is open you cannot act on a standby; when it returns, read the journal first (Dialog B's first label). If the owner types a chat message while a dialog is open, the dialog closes unanswered and you get the message: act on the message, then put the dialog up again if it is still needed.

Add a row to "Placeholders":

> | `<FM_DIALOG_B_CONFIRMED>` | "Words and answers by dialog" | the date and time of the Frame manager's answer accepting Dialog B during the hold; without it, Dialog B is replaced by the owner's typed release words ("release", "no window", "ended", "not now") during your look-only wait, under Q9's answer, and the card is revised before issue | the same |

Also send the Frame manager the question before issue. Change conflict 2 in the change log from "Flag for the Frame manager's review" to "Put to the Frame manager before issue: placeholder `<FM_DIALOG_B_CONFIRMED>`."

### M2. card:300 (Step 2, first paragraph): the rows' edit for the monitor

**Problem.** On main, rows L-D2 (live-capture.md:918) and G8 (live-capture.md:1520) still name "a printed copy held in view for the last 10 s" and "when a printed copy is held in view". Scope row 216 (poc-scope.md:216) says "the two rows, the camera HUD guide and the sitting's card are to take that wording by a reviewed edit". The card reads L-D2 against the monitor (card:300, :385). Nowhere does it say whether the rows' edit is pending or done. The guide on main also still describes the print, and no "Card over guide" marks this.

**Source.** The task; poc-scope.md:216; live-capture.md:918 and :1520.

**Replacement.** Insert as a new paragraph after card:300:

> **The rows' words.** `<ROW_EDIT_L_D2_G8>`

Add a row to "Placeholders" with its two texts:

> | `<ROW_EDIT_L_D2_G8>` | Step 2 | the state of rows L-D2 and G8 on main when the card is issued. Done: "Rows L-D2 and G8 name the fixed monitor in place of a printed copy since `<ROW_EDIT_REF>` (the owner's decision of 2026-12-06, "Fixed monitor"); this card reads them as they are now. The camera HUD guide was edited in the same change." Pending: "Rows L-D2 and G8 on main still name a printed copy held in view as the positive control; their edit for the fixed monitor (the owner's decision of 2026-12-06, "Fixed monitor") is pending. The condition is unchanged: no `horse` while only the panel shows the picture, and at least one `horse` from the window's second cue to the camera run's end. **Card over guide:** the guide still names the print; follow this card." | the same |

### M3. card:35 (condition 7), card:33 and card:829: option (a) is not asked by Q2

**Problem.** Condition 7 reads "[ASSUMES Q2] The owner chose option (a) on `<DECISION_12_DATE>`". Q2 in questions-batch-7.md asks which part of the picture to look through, with three options that all name a part in advance. Q2 does not ask decision 12's question:
- The owner's open decision 12 (owner-answers 9b; poc-scope.md:211) is "(1) The written procedure" against "(2) The panel's footprint". It was answered "Decide after larger-part run (Recommended)".
- The region brief's own question had a fourth option, "Panel's own area", which is option (b). Batch 7's Q2 dropped it.

So the recommended answer to Q2 does not say option (a). The tag puts a decision on an assumption that no question in the file asks. The placeholder table (card:829) repeats this: "the date of the owner's answer to Q2 (decision 12, option (a))".

**Source.** questions-batch-7.md Q2; owner-answers 9b; live-capture.md:693-730 (options (a) and (b)); decision-12-brief.md section 5, option 4, and section 6.

**Replacement for card:35:**

> 7. **Decision 12.** [ASSUMES Q2] My message quotes the owner's answer of `<DECISION_12_DATE>` and says that it chose the written procedure, option (1) of the owner's question of 2026-12-06 ("(1) The written procedure"), which is option (a) of the work order's decision 12: this card stages L-D4 and L-D5 from the solve's `given` solution, and the canary looks through the same region; that is the documented procedure. If my message does not say this, only L-D3 and then the Stop run run on this card. Under option (b), the hand-over and the record check change, and the canary, which runs before B4, would look through another region than the displayed runs; the camera steps then need another card, and a later sitting needs the owner to reopen them for it (decision 3).

**Replacement for the card:829 cell:**

> the date of the owner's answer that settles decision 12 as the written procedure (option (1); the work order's option (a)), quoted in my message; the date of the cloud rehearsal of the four blocks with `<REGION>`

**Not card text (for the coordinator).** Before asking Q2, either add to its text "All three keep the written procedure, option (1) of your question of 6 December; the panel's own area (option (2)) is not offered", or ask decision 12 again as its own question. Otherwise the owner's answer to Q2 does not settle decision 12.

### M4. card:33, card:35 and card:486: the rows' edit for option (a)

**Problem.** Row L-D4 on main (live-capture.md:920) still reads "through the region and with the alignment that B4's step measured", and row L-D5 (live-capture.md:921) "with the alignment the wearer set in B4's step". Decision 12 (live-capture.md:708-711) and the region brief (section 6, work-order text) say that under (a) "Rows L-D4 and L-D5 are edited to the option (a) wording above, by a reviewed edit, before the runs they apply to". The card stages both steps from `given` and checks each record against the solve, but says nothing about whether the rows were edited. A run staged from `given` cannot be shown to meet row L-D4 as it reads now (decision 12: "L-D4's record cannot be shown to meet the row as written").

**Source.** live-capture.md:693-730; decision-12-brief.md section 6 ("Rows (option (a) wording ...)").

**Replacement.** Add at the end of condition 7 (card:35):

> `<ROW_EDIT_L_D4_L_D5>`

Add a row to "Placeholders":

> | `<ROW_EDIT_L_D4_L_D5>` | condition 7 | the state of rows L-D4 and L-D5 on main when the card is issued. Done: "Rows L-D4 and L-D5 read "through the region B4's solve was given and with the alignment that solve gave for it (its `given` solution)" since `<ROW_EDIT_A_REF>`." Pending: the card is not issued: under decision 12 the rows are edited before the runs they apply to. | the same |

## should_fix

### S1. card:9, card:208, card:300, card:433, card:459, card:755: "the guide at the pin" depends on the build

**Problem.** Every one of these "Card over guide" sentences describes the guide at 357b45b. Under Q1's recommended answer the pin is `<COMMIT>`, a later main, and main's guide already carries the corrected text:
- `state_known`: camera-hud.md:1635-1636;
- `scope_run_id_used`: camera-hud.md:1667;
- the after-Close table: camera-hud.md:1888.

So at `<COMMIT>`, "the guide at the pin has no questions after Close", "...asks for `state_known` true" and "...reads every `consumed: false` as unspent" would be false. The task forbids hard-coded values from the draft's old commit.

**Source.** docs/guides/camera-hud.md on main; Q1.

**Replacement.** In each of the five places, replace "the guide at the pin" with "the guide at 357b45b [ASSUMES Q1: at `<COMMIT>` the guide is the corrected one]". At card:433 replace "(at the pin and on main)" with "(at 357b45b and on main) [ASSUMES Q1]". At card:9 replace "(the one at the pinned commit, or the corrected one on main)" with "(the one at 357b45b, or the corrected one on main, which `<COMMIT>` carries [ASSUMES Q1])".

### S2. card:75: the cold-start retry depends on the build

**Problem.** "if only its `camera` part failed the first time and the second says `validated` (the cold start known at 357b45b), send me both and carry on". This allowance is for 357b45b. The cold first frame was addressed by #167 (f6eda2a, "the path's first-use costs paid before anything is launched"), which comes after 357b45b, so `<COMMIT>` contains it. The sentence is a build-dependent leniency with no tag.

**Source.** git log of sightcircuit/commands/camera_hud.py; owner-answers item 10.

**Replacement:**

> If not `validated`, keep the report and run it once more. [ASSUMES Q1] At `<COMMIT>`, which pays the first-use costs before launch (#167), a second run is only for your report: send both and stop, whatever the second says. (At 357b45b, if only the `camera` part failed the first time and the second says `validated`, that was the known cold start: send both and carry on.)

### S3. card:237: "(rule 6)" attributes the coordinator's reading to the owner

**Problem.** "...but not after a sitting ended by rule (b) (rule 6)". Rule 6 as accepted (owner-answers S; poc-scope.md:212) says only "comes last (after the 60-second run, or after the synthetic boxes on a day without camera steps), so that it cannot hold up a counted run". The work order (live-capture.md:430-436) calls "not after a sitting ended under the first rule" "the coordinator's reading of rules 1 and 6". The card's wider "any case of rule (b)" is this card's ruling.

**Source.** owner-answers S(6); live-capture.md:430-436.

**Replacement:**

> The Stop run depends on none: it comes last, after the last step that runs that day (rule 6). By my ruling on this card it does not run after a sitting ended by rule (b).

### S4. card:31, card:32, card:33, card:36: a later sitting needs the owner's reopening

**Problem.** "the camera steps move to a later sitting" and "I send another card for the camera steps" leave out that the reopening was "for one acceptance sitting". The owner's option text for decision 3 says "If the camera steps move to a later sitting, I ask you again for it", and the work order says "for which the owner is asked again (decision 3)" (live-capture.md:436-437).

**Replacement.** Append to the last sentence of conditions 3, 4, 5 and 8, after "the Stop run run" or "still may":

> ; a later sitting for the camera steps is reopened only by the owner again (decision 3).

(M3's text already does this for condition 7.)

### S5. Q5 dependence untagged, and the appendix's "Nothing else changes" is false

**Problem.** Several sentences hold only for way K but carry no [ASSUMES Q5]:
- card:44 ("the presenter lies on the table during L-D3");
- card:169 (L-D2's line "seated facing the canary's monitor", which T changes);
- card:280 ("facing its monitor", which T changes);
- card:321-322 (the "Presenter" question and its release condition);
- card:336 ("the page on its first black screen, the presenter in the hand on the lap, thumb off the buttons");
- card:358 (presses "next" three times, "previous" ten times);
- card:374-375 (questions 6 and 7: "pressed 'next'");
- card:385 ("A 'Yes, not black' to question 6");
- card:391 ("Dialog B's two").

The appendix (card:839) says "Nothing else changes", but it misses all of these:
- card:44;
- card:315's sentences "do nothing with the presenter" and "If the monitor shows anything but black or the horses (the page's instruction screen, a notification), press nothing more";
- card:365's row "Hands on the lap, thumb off the buttons, facing the black monitor" (wrong for C and T);
- card:370's "thumb only";
- card:771's "At L-D2 the wearer presses 'previous' ten times as soon as the run stops";
- C's and T's "(the last three sentences as for K)" (card:844, :854). These now carry the presenter sentence "Just now you took the presenter ...".

Under C and T the picture file's own checksum check is also lost. Canary final.md 4(d), Part 0 step 5, had the owner hash `darknet-horses.jpg` on the device. In this card that check lives only in the page bullet that C and T drop, yet C's question 1 still says "The picture's file on that device gave the same SHA-256 as on the Frame (c8f0a677…dcb4)".

**Source.** questions-batch-7.md Q5; canary/final.md 4(d) (Part 0 step 5, question 1); the task's tagging rule.

**Replacements:**
- Append " [ASSUMES Q5]" to the sentences at card:44, :169 (the L-D2 line), :280 (the first briefing sentence), :321, :336 (the window's lead), :358, :374, :385 and :391.
- card:839: replace "Nothing else changes." with:

  > Also, under C or T: card:44's presenter clause is dropped; in question 3 (card:315) "do nothing with the presenter" reads "do nothing more", and the sentence "If the monitor shows anything but black or the horses ..." is dropped; the table's "Starting the display" row reads "Hands on the lap, facing the covered monitor" [C] or "Hands on the lap, facing straight ahead" [T]; "thumb only" is dropped; at card:771 the wearer does nothing with the monitor [C] or turns slowly back to straight ahead [T]; in question 1 the sentence "Just now you took the presenter ..." reads "Just now, through the headset, the monitor is covered with no light of the picture showing" [C] or is dropped [T].

- In appendix C (card:843) and T (card:853), after the replacement text for Part 0 step 5, add:

  > ; the owner puts `darknet-horses.jpg` on that device and checks it there (on Windows `certutil -hashfile darknet-horses.jpg SHA256`, on macOS or Linux `shasum -a 256 darknet-horses.jpg`): it must be `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4`

### S6. Q9 dependence untagged in the label rules

**Problem.** Only card:152 carries [ASSUMES Q9]. Every "only on Dialog B's 'Ready, release Start'" and every "Go: ..." first word depends on Q9's answer. The operator points (section 2, question 1) say "Typed go-aheads only" removes those labels. The affected lines are card:163, :172, :200, :204, :274, :350, :425, :528, :594, :664 and :798, and the task asks for a tag on each such sentence.

**Replacement.** Append " [ASSUMES Q9]" to the label sentence at each of card:163, :172, :200, :204, :274, :350, :425, :528, :594, :664 and :798. Or add one sentence at card:152, so that one search finds the dependence: "[ASSUMES Q9] Every label named below as a word ("Go: ...", "Ready, release Start") is the owner's word under this answer; under another answer I rewrite those sentences."

### S7. card:175 and card:321 against card:757: a retry after your Ctrl-C

**Problem.**
- card:175 ("Not now: do not release": "a retry is on the owner's two words with the `-2` names") and card:321 (the Presenter "Yes": "then the dialog before the first word again, and a retry on the owner's two words") allow a retry with no answer from me.
- card:757 says that after a Ctrl-C before Start, "for any other cause restart nothing, change nothing, tell me and wait for my answer". Neither cause is named there.

The two passages contradict each other.

**Replacement in card:757**, after "after a Ctrl-C of yours for a standby before Start, act as "A removal during a step" says;", insert:

> after a Ctrl-C of yours on Dialog B's "Not now: do not release", or at L-D2 on the Presenter question's "Yes, I pressed something", no answer from me is needed: the retry is on the owner's two words with the `-2` names (**Card over guide:** the corrected guide sends every attempt that did not complete to the coordinator; for these two, this card is my answer in advance);

### S8. card:127: journal lines between Start and the end of the watch

**Problem.** "Color passthrough requested: 0" and "Restarting cameras", and "Passthrough cameras paused" with no standby before it, are rule (e) when they fall between Start and the end of the watch. Each may be a change to the passthrough picture during a displayed step or its watch. Under rule (e) the coordinator alone may let the sitting go on, while the standing rule stops the camera track and every displayed step until the owner reopens them. Without a sentence that the stop stays until the owner has said whether it was a change, the card is softer than the rule.

**Source.** The standing passthrough rule; operator-points point 9.

**Replacement.** After "...is not this case)." insert:

> For each of these three cases you also stage nothing more until I have put to the owner whether it was a change to the passthrough picture, and the owner has answered; if the owner says it was, the passthrough rule's stop holds (rule (b)).

### S9. card:610: input age is not the row's line

**Problem.** "`timings.input_age_ms.max` at most 1,000 (the whole run's maximum, which bounds G10's 60-second window's from above, so it is stricter)". G10 (live-capture.md:1522) asks for the maximum over the 60 s window. No report field holds that maximum: camera_stage.py:1490 has only the whole run's timing block. A whole-run maximum over 1,000 would mark L-D5 failed when the row may be met.

**Replacement:**

> `timings.input_age_ms.max` (the whole run's maximum; G10 asks for the maximum over its 60-second window, which no field holds): at most 1,000 meets the line; over 1,000 is sent, not read as a failed line, and whether the window's maximum met the row is read afterwards from the report

### S10. card:162 and card:169: no briefing for L-D2 and B4

**Problem.** Dialog A's question 1 has the slot "<The step's briefing, in its section.>". L-D3, L-D4, L-D5 and the Stop run define a briefing; L-D2 and B4 do not, so the Frame manager cannot fill the slot for those two steps.

**Replacement.** Add after "The steps' lines: ..." in card:169:

> L-D2 and B4 have no briefing beyond their line: for L-D2 the wearer's instructions are the dialog before the first word (Step 2), and for B4 the window's own pages; leave the slot empty for them.

### S11. card:36 (condition 8): the region of the monitor check

**Problem.** The monitor check in the preparation sitting (Part D) runs through `<REGION_D>` (preparation-sitting-card.md:411-413). The distance rule rests on how much of the region the picture fills. Condition 8 does not require Part D's region to be the sitting's `<REGION>`.

**Replacement.** In card:36, after "(Part D of the preparation sitting)", insert:

> through the sitting's region `<REGION>`

### S12. card:280 and card:36: rule 2 applied to a step that was not staged

**Problem.** "under rule 2 of route step 6 B4, L-D4 and L-D5 then do not run today". Rule 2 speaks of a step that fails. Here L-D2 is not staged at all.

**Replacement (both places):**

> B4, L-D4 and L-D5 need L-D2 (rule 2 of route step 6 names what each step needs), so they do not run today

### S13. card:168: Dialog A question 3 wording

**Problem.** The question is asked "after a break, or a standby since the last step", for example before L-D5 after L-D4's planned removal. Its words, "as before the break", fit only the break.

**Replacement:**

> Question 3 (after a break, or a standby since the last step): "Does passthrough look as it did before you last took the headset off?" - "Yes, as before" / "No, it looks different" (on No stage nothing and tell me).

### S14. card:548: G10's cue

**Problem.** "Rows L-D4 and G10 now name the label's shown intervals against the turn-away cues". G10 names "the out-of-view cue" (live-capture.md:1522).

**Replacement:**

> Row L-D4 now names the label's shown intervals against the turn-away cues, and row G10 against the out-of-view cue, beside the wearer's answer: an interval that ends later than the bound after its cue leaves the clause to the wearer's answer.

### S15. card:536 and card:600: the export notice under Q11

**Problem.** Q11 changes the helper's export notice ("This helper saves nothing and writes no file", per Q11's note). card:356 says the regenerated file is right where the pages differ, but card:536 and card:600 quote the ends of the L-D4 and L-D5 pages without the tag.

**Replacement.** Append to card:536 and card:600:

> [ASSUMES Q1, Q11] Where the notice pages file of `<COMMIT>` differs, the file is right.

## Notes

- N1. card:7 contains the literal "[ASSUMES Qn]", and the paragraph says "If you find a mark in an issued card, tell me and run nothing on it". Delete the whole "DRAFT: assumptions" paragraph at issue, together with "DRAFT: placeholders" and the appendix, which is for the coordinator only.
- N2. card:33 describes the drafted region before the turn ("0.07 to 0.93 across before the turn, 0.33 to 0.97 down") and the full height upright ("0.03 to 0.67 across upright, the whole height down"). Use one frame for both, for example: "the drafted `0.07,0.33,0.93,0.97` (upright 0.03 to 0.67 across, 0.07 to 0.93 down) or the full height `0.00,0.33,1.00,0.97` (upright the same width, the whole height down)".
- N3. card:82, "not under a light 'contrast theme'": the fixed page keeps black under forced colours (fix-report F1). The sentence is harmless and matches preparation-sitting-card.md:431.
- N4. card:84 and card:832 tag Q7, which has no recommended answer. This is harmless: the value is a placeholder.
- N5. card:821 names "row L28", which is not yet a row on main. It must exist at issue.
- N6. The consent rule (card:16) is kept in its exact words. Heat readings, log lines, the owner's two numbers and answers are sent as on earlier cards. Do not reword the rule to fit them.
- N7. The journal strings the card quotes are already in public evidence (E100 to E114), except `HMD off, stopping eye tracking`. That is a journal line, not vendor SDK text. No session id, scheduled-task id or private path was found. The only paths are the checkout, `~/acceptance-sitting` and `/run/user/1000`, all in the draft.
- N8. The work order (live-capture.md:436) still says "Without the provider only L-D3 runs". The card follows the Stop run's item 5 ("only L-D3 and then the Stop run"), which matches rule 6. The work order is to be aligned, not the card.
- N9. A retry under an unspent record (card:142, :757) is the card's own reading. Rule 4 covers repeats of a step that ran, and card:243 says "a step that started", so this is consistent. For the larger-part run the owner was asked about this explicitly (12b, "Yes, once").
- N10. card:81, "By the owner's decision of 2026-12-06 the canary's real copy is a fixed monitor, set up by the owner with the headset off, before the sitting": only "Fixed monitor" is the owner's decision. Suggested: "By the owner's decision of 2026-12-06 ("Fixed monitor") the canary's real copy is a fixed monitor. The owner sets it up with the headset off, before the sitting, ...".
- N11. The canary's 15-minute test (card:86: next twice, the horses) follows the preparation card's Part D (preparation-sitting-card.md:436), not procedure K of canary/final.md (one press to the second black screen). This is correct for the page.

## What was checked and holds

- **The owner's words.** Every quotation and every statement of a decision matches owner-answers-2026-12-06.md character by character:
  - "Fixed monitor" (card:300);
  - "The list; late left to me (Recommended)" (card:548);
  - the reopening and its conditions (card:3, :14);
  - the order L-D3, L-D2, B4, L-D4, L-D5 with the Stop run last;
  - rules 1 to 5 and their dependencies (card:237, :243, :54);
  - the one-build rule (card:40).

  Exceptions: S3, and the decision 12 claim in M3.
- **The standing rules.** Each is stated in full and unsoftened:
  - every gate stays closed (card:14);
  - each run on the owner's word at the time, and a peer's message is never the owner's approval (card:13, :3);
  - consent, with "scores" (card:16);
  - the red LED (card:16, :801);
  - the passthrough stop until the owner reopens (card:15, :227); see S8;
  - one run per record (card:18);
  - one build, and no binary but the pinned one (card:17, :799).

  No sentence approves a run, opens a gate or accepts a row. Each "my answer in advance" still waits for the owner's words.
- **The rows.**
  - L-D3/G9: 375 updates; 512x512; three `frame_expired`; the runtime's not-visible reading as `settled_within_allowance` (synthetic_rows.py:304-371); the blank answer.
  - L-D2/G8: 600 updates, none refused or unacknowledged; panel-only 0, print at least 1; p95 200; cleanups.
  - L-D4: `presence_ended`, 250 ms or already blank; p95s; the shown intervals with the wearer.
  - L-D5/G10: 90 % and 2 s; places; 400 and 200 ms; the shown intervals against the out-of-view cue.

  These match main, except S9.
- **The overrides.**
  - Override (1): the standby stage is acted on and `HMD off` is noted, at card:49, :159, :233, :239, :769-779 and in "Send me".
  - Override (2): at most four questions of two to four labels (the largest dialogs: Dialog A 4, Dialog B at L-D2 3, Dialog C 4, the Stop run's 3 with four labels); a time after every dialog; the look-only wait; a chat message closes a dialog.

  Exception: M1.
- **The operator points.** All 64 items of the edit plan are present, with the overrides applied, and none twice. Point 2's Dialog A question 3 is a separate question (conflict 14); point 11's L-D2 sentences are in question 3 of the dialog before the first word.
- **The Stop run.** The block is identical to stop-run-block.md section 3, except the five-label note at card:692 (override 2). All eight edits are present: card:140, :234, :284, :785, :761, :169, :813, and title, head and condition 7 for item 8.
- **The page.** SHA-256 3ef54b4f…ffa8 (checked against canary/page/canary-monitor.html). The keys are Right/Page Down/Space for next and Left/Page Up for previous; a mouse cannot be used; extra presenter buttons are taped. The dry run is Enter, black, black, horses, horses, then previous ten times, with full screen checked. Three presses at the cue, ten to go back. All match owner-note.md and setup-text.txt.
- **The region.** These match decision-12-brief.md section 6, adapted to Q2's recommended answer: condition 5, the four `REGION=<REGION>` lines (card:339, :414, :440, :469), condition 7's first sentence, the L-D5 sentence (card:556) and the "Send me at once after B4" paragraph (card:457, word for word).
- **Commands and names on main.**
  - stage_scope_record.py:81-103: `--step`, `--approval`, `--checkpoint-manifest`, `--valid-minutes`, `--max-seconds`, `--layout`, `--region`, `--rotation`, `--alignment`, `--presence-watch` (`required`, :46), `--out`.
  - checkpoint_manifest.py:27: `--verify`.
  - camera_hud.py:1783-1852: `--validate`, `--synthetic-targets`, `--synthetic-picture`, `--solve-alignment`, `--camera`, `--allow-hud-output`, `--scope-record`, `--manifest`, `--step`, `--seconds`, `--fps`, `--stops`, `--stop-seconds`, `--dwell-seconds`, `--layout`, `--region`, `--rotation`, `--alignment`, `--target-label`; also `--window`, `--watch-seconds`, `--hold-start`, `--report`, `--allow-camera-input`, `--camera-report`, `--camera-region`, `--camera-rotation`.
  - The validation schema: 9 at main (camera_hud.py:939), 8 at 357b45b.
  - The patched extract_sitting.py (SHA-256 302e7936…c6c8, matching the table):
    - `--given` and `--same-region` (:593-612), whose output line "REGION equals given.region = …; given.rotation is 90 = …" matches card:476;
    - the heading "B. step B4 (its six pass conditions), the display report" (:286);
    - the turn-away lines with "source cue" (:350);
    - B2 and B3 (:388, :395);
    - B5's `derived end_against_the_pauses` (:249);
    - "== across the files given", "all N files given were read", "camera report named by …", "… inputs.<role> is among the files given", "… equals … given.…" and the SV7 line (:492-562).
- **Placeholders.** Every `<...>` in the body is in the table, `<N>` and `<STEP>` as filled at the sitting. The 357b45b column matches E110, E112 and E114:
  - manifest 62ca127f…8025;
  - helper d92eebc8…37c7, bridge f0d4ee72…d39f, watcher ebacd7e9…2222;
  - boot ca8b1f76, camera service 238694 started 12:25:09 (the process table, E114);
  - vrserver 2273, vrcompositor 2394.

  Build-dependent values left hard-coded: S1 and S2.
