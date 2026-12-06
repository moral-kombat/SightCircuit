# The Frame manager's 14 operator points on the draft acceptance card: final resolutions

Synthesis of analysis-interaction, analysis-conditions, analysis-view and their three checks, each finding decided on
its merits and re-verified. Nothing here touched the headset; neither checkout was changed; no writing git command was run.

Marks. **read**: code at <checkout> (HEAD 6589156; `git diff --stat 357b45b HEAD` on display_window.py,
camera/guide.py, display_guide.py, window_worker.py and synthetic_rows.py is empty, so these lines hold on the headset's
build) or documents in ans/tree2 (49dfc8a). **FM**: reported by the Frame manager (fm-all/<receipt time>), not verified
from the cloud. **not known**. "card:N" = line N of the draft (524 lines). "Dialog A" to "Dialog E" are defined in the
new section "Words and answers by dialog" (point 2).

Code facts this file relies on, re-read by me:
- The Start hold (read). `sightcircuit/camera/guide.py:82` `HOLD_TIMEOUT_SECONDS = 600  # From the window's opening`;
  `display_window.py:234` `self.opened_ns = self.page_ns = clock()`; `tick_notice` returns before the hold code unless
  `last = self.notice_index == len(config.notices) - 1` (display_window.py:459-464); the release file is polled and the
  600 s applied only after that (:465-474): `if self.hold_released_ns is None and (now - self.opened_ns) / 1e9 >=
  config.hold_timeout_seconds: ... self.finish_unstarted(guidance.HOLD_NOT_RELEASED, ...)`.
- A removal in L-D2's or B4's camera half (read): a camera half that does not end "recognized" ends the display too:
  `if not self.camera.ended_well() and self.stop_ns is None: ... self.request_stop(clock())` (display_window.py:766-770);
  `ended_well` is `self.clean() and self.report.get("status") == "recognized"` (camera_hud.py:1476-1478); a presence end
  gives `presence_ended` (camera_guide.py:59). After the camera half's 30 s, nothing ends the display on a removal.
- The window's buttons (read, display_window.py:104-110): "Taking the headset off" / "Headset back on", "It is gone" /
  "It is still there", "Passthrough unchanged" / "Something changed".
- L-D3's pauses (read, synthetic_rows.py:113-122 with `--seconds 90 --stops 3 --stop-seconds 3`): 405 updates in
  segments of 102, 101, 101, 101; a pause begins at a segment's last update (about 20.2, 43.4, 66.6 s after the first
  box), the panel is hidden 1 s later and the next update comes 3 s after the pause began: blank about 2 s each.
- No sound and no cue in the window for a synthetic-box pause (read, display_guide.py:161-163: "with pauses in which it
  goes blank", no number).

---

## 1. The fourteen points

### Point 1. How the wearer reaches the Frame manager during a run

**Decided.** The Frame manager's premise is right (no audio, no chat during a run, no view; FM 173049Z section 3). Two
corrections: (a) the line that comes within about a second of removal is not SteamVR's standby line, which comes 5 to 8 s
later (read, display_guide.py:129 `REMOVAL_SIGNAL_MS = 8_000  # SteamVR's standby signal comes 5 to 8 s after the headset
comes off`; card:409); the card names the journal's headset-off line. (b) At L-D4 and L-D5 a removal is the planned end,
so it cannot be the signal there; the second removal is. The window's "Taking the headset off" button is not used, so a
removal after the run is not ambiguous. No separate 30-second dialog: the Frame manager checks the desktop, and the
release dialog carries "No window in my view". The check's 60-second dialog after the display has ended (check-interaction
1.1, third bullet) is not applied: it puts a dialog up while the window may still need a Ctrl-C, and the wearer is told
not to take the headset off after the run except as the signal.

**Card text.**

(1a) New bullet after card:42 (in "What the wearer needs ready"):

> - **How the wearer reaches you.** There is no sound, and you cannot see the headset's view. Between steps and after a
>   window has closed, the wearer answers your dialogs (a typed answer is always possible). From the window's opening to
>   its Close the wearer has two ways only: the window's Stop, and taking the headset off. Taking the headset off means
>   "I cannot press Stop" or "something the run showed is still in view". You see it as the journal's line that the
>   headset was taken off (the line you read on 2026-12-06, for example "off" at 12:30:26), or as SteamVR's standby line,
>   whichever comes first; standby comes 5 to 8 s after removal. From your release to the window's Close keep your
>   read-only watch of the journal (the headset's off, on and standby lines), of the run terminal and of the step's
>   report file, as on 2026-12-06, and act as "A removal during a step" says. Put up no dialog of your own between your
>   release and the window's Close (the run terminal's prompt coming back).

(1b) Replace card:122 (item 2, "The first window of the sitting. If no window appears in the headset within 30 seconds
... on the owner's two words.") with:

> 2. **Is the window there.** Within 30 seconds of typing the window block, look whether a window titled "SightCircuit
>    display step <the step>" is on the Frame's desktop, as you looked for the guided window on 2026-12-06 (for L-D2 and
>    B4 the helper's `--describe` runs first; the 30 s still count from the command). If it is not there, press Ctrl-C
>    once in the run terminal and tell me. If it is there, put up Dialog B at once; if the owner picks "No window in my
>    view", press Ctrl-C once and tell me. Either way nothing was launched before Start: the run ends `cancelled`,
>    `signal`, exit 130, its report written, `scope_record` null, so the record is unspent; the window closes at once,
>    and in a camera step the camera report is written too (`error`, `camera_half_not_started`, the helper not
>    launched; rehearsal at L-D2). Open no further window until I have answered; the next one then uses the `-2` report
>    and release names, on the owner's two words. This holds for every window of the sitting.

(1c) New section before card:501 ("## A passthrough change, or a Stop"):

> ## A removal during a step
>
> From the window's opening to its Close, the headset coming off is the wearer's signal, with one exception: at L-D4 and
> L-D5 the first removal after your release is the planned one (the window's cue at 20 s or 84 s). Do nothing for it:
> the presence watch ends the run by itself. If the headset is still off 2 minutes after that removal's line, press
> Ctrl-C once in the run terminal (the window is then only waiting for "Headset back on") and treat it as rule (e).
>
> Any other removal (any at L-D3, L-D2, B4 and the Stop run; at L-D4 and L-D5 one after the headset was back on): as soon
> as you read the headset-off line or the standby line, while the window's process still runs, press Ctrl-C once in the
> run terminal and write down the time. Do not wait for anything else. Before Start the run ends `cancelled`, `signal`,
> exit 130, the record unspent; after Start `cancelled`, `signal`, the record spent; on a page after the run the report
> keeps what the window had (`panel_gone` as pressed, `window.watch.state` `watch_skipped` or as it stood). (At L-D2 and
> B4 a removal during the camera run's 30 s also ends both halves by itself; press Ctrl-C all the same.) Then, with the
> headset off if the wearer wishes:
> 1. 30 seconds after the run ended, Dialog D (the view after a signal).
> 2. Then this dialog: "You took the headset off during step <the step>. Why?"
>    - "I could not press Stop": then the Stop question (Dialog C).
>    - "Something the run showed stayed": rule (b); the headset stays off until it is gone; then ask "What stayed in
>      view?" with "Boxes or names", "The picture of horses", "A target box", "Something else".
>    - "Passthrough, green or tracking": rule (b).
>    - "Something else" (typed words): rule (e).
> 3. Then Dialog C (question 5 is answered by the second label above if it was picked).
> Keep every file and send them.

(1d) In card:155, replace "The window would go on to its questions and watch, and nobody answers them. Once the headset is
off, press Ctrl-C once in the run terminal." with "You cannot see that button pressed: you see the headset come off (at
L-D4 and L-D5, the second removal). Act as under "A removal during a step"."

(1e) Replace the first sentence of card:503 ("During a run: the wearer presses Stop in the window if they can; otherwise
they say so, and you press Ctrl-C once in the run terminal (the run ends `cancelled`, `signal`, exit 130, its report
written).") with: "During a run the wearer presses Stop in the window if they can; otherwise they take the headset off and
you act as under "A removal during a step"."

(1f) In the wearer's briefing (the sitting's opening dialog, point 2, Dialog 0) the wearer is told the signal; text there.

**Answer to the Frame manager (point 1).** Yes: taking the headset off is the agreed signal, told to the owner in the
sitting's opening dialog. Act on the journal's headset-off line (standby comes 5 to 8 s later, so it is the fallback),
with one Ctrl-C at once. At L-D4 and L-D5 the first removal after your release is the planned end and you do nothing; a
removal after the headset was back on is the signal. The wearer is told not to use the window's "Taking the headset off"
button. No dialog of yours between release and Close. No separate 30-second dialog: you check for "SightCircuit display
step <step>" on the desktop at 30 s, and Dialog B carries "No window in my view".

### Point 2. The owner's words and answers by dialog labels

**Decided.** Today every word and answer was a picked label, with a free answer possible each time (FM 173049Z section 3,
183110Z). Whether a picked label is the owner's word is the owner's to say (standing rule: the owner decides what counts
as their word); no answer of theirs says so (owner-answers-2026-12-06.md read in full). Owner question 1 below; the card
is written for its recommended answer and changes if another is picked. The label texts and their mapping are procedure.
The ask-again rule of card:139 is kept (check-interaction 2.3): a third label leads to a second asking with only two
labels; the analysis's version, which dropped the ask-again, is not applied. FM's premise "a picked No cannot be probed"
is wrong: a free answer and a follow-up dialog are always possible (FM 183110Z: "a free answer was possible"). The
explanation is not shown beforehand: questions 1 and 3 carry it in their own words ("apart from what the run itself
showed"; "(the boxes' green outlines do not count)", card:133, 135). Every text meant for the wearer goes in a dialog,
since the owner does not read the chat (FM 183110Z: "they had not been reading the chat text").

**Card text.** New section after card:119 ("The same for all five; each step's section gives only what differs."):

> ### Words and answers by dialog
>
> The owner's words and answers are given in your session by dialog, as on 2026-12-06 (the owner's answer of
> <date>, quoted in my message). A picked label is the owner's word or answer exactly as its text reads; a typed answer
> that plainly says the same counts the same. Write down, for each dialog, its time, every label offered and the one
> picked (or the words typed); when a dialog holds several questions, that one time stands for each, and you say which
> questions it held. Show what the wearer needs beside the question: the owner reads the window and your dialogs, not
> your chat. A typed answer that fits no label: if it plainly names a case below, act on it; otherwise put the same
> question again with its labels and write down both. Dialogs of at most four questions; where more are listed, use
> several dialogs in the order given. No dialog of yours is open between your release and the window's Close.
>
> **Dialog 0, the sitting's opening (once, before Part 0's report is sent).** Text: "The sitting has five steps and then
> a short run you end with Stop; plan on about 60 to 75 minutes, and a break is possible after the third step. During a
> step you have two ways to reach me: the window's Stop button, and taking the headset off. Take the headset off during a
> step only if you cannot press Stop, or if something the run showed is still in view after the run, and at the first
> camera boxes and the 60-second run when the window tells you to. I see that and stop the step. Do not use the window's
> button 'Taking the headset off'. Keep the headset on until the window has closed. [If you want to open the Arcturus app
> during the sitting, please tell me first: <the owner's answer to that question>.]" Label: "Understood". Other label:
> "A question first" (answer from the card, or ask me).
>
> **Dialog A, the first word.** Before it: read the hottest CPU zone, the load, the charger and the battery (Part 0
> step 1), and check that the journal's last headset line is "on" (after a standby, XRService's `onLeaveStandby` line).
> If the charger is not online and the battery reads under 30 %, stage nothing: tell the owner and me.
> Question 1: "Step <the step> is next: <its line below>. <The step's briefing, below.> The headset's hottest reading is
> <N> °C and the battery <N> %. Do you want to go on to it?"
> - "Go: open the <step> window": the first word. Take the process reading, type the staging block, then the window
>   block.
> - "Wait: ask me in five minutes": nothing is staged; put Dialog A up again after five minutes, or when the owner writes
>   that they are ready.
> - "Break first" (offered only before L-D4): nothing is staged; ask again when the owner writes that they are back;
>   then "The break" below.
> - "End the sitting here": the owner asking to stop, rule (b).
> Question 2 (L-D2, B4, L-D4, L-D5 only): "Is any screen showing the Frame's desktop, the window or the SteamVR mirror
> where the cameras can see it? (The canary's monitor, showing only the horses from another device, is not such a
> screen.)" - "No screen in the cameras' view" / "Yes, a screen is in view". On "Yes": open no window, even after "Go";
> ask "Please turn that screen off or out of the cameras' view." with "Done: it is off or out of view" / "End the
> sitting here"; on "Done", put Dialog A up again.
> The steps' lines: L-D3 "five named boxes for 90 seconds, no camera"; L-D2 "the picture of horses for 130 seconds, with
> a 30-second camera run beside it, seated facing the canary's monitor"; B4 "one box at five places for 110 seconds, with
> a 30-second camera run beside it; hold the bottle in each box"; L-D4 "the first camera boxes, at most 40 seconds; turn
> away three times, then take the headset off when told"; L-D5 "the 60-second run, at most 100 seconds; take the headset
> off when told"; the Stop run "about a minute of the five boxes; press Stop yourself after about half a minute".
>
> **Dialog B, the second word.** Put it up as soon as the window is on the desktop (item 2). Text: "In the window: press
> 'Colour, stable' if the room is in colour and steady, and read each notice page to its end. When the last page says
> 'Start is off until the Frame manager says go. Please wait', pick your answer here, then click Start in the window
> when it comes on." <L-D2: second question, "Through the headset: is the canary's monitor straight ahead of you and
> black, as you set it up?" with "Yes, black and straight ahead" / "No".>
> - "Ready, release Start" (camera steps: "Ready, release Start; no screen in view"): the second word. First check that
>   the window's process still runs and the step's report file does not exist (if it exists, release nothing and read
>   it under "A refusal, a retry, a spent record"); then type the release line and write down the time. At L-D2 only if
>   the monitor question was answered "Yes, black and straight ahead".
> - "No window in my view": press Ctrl-C once; tell me (item 2).
> - "The window ended or shows something else": release nothing; press Ctrl-C once if the window's process still runs;
>   then Dialog E.
> - "Not now: do not release": press Ctrl-C once (record unspent); a retry is on the owner's two words with the `-2`
>   names.
>
> **Dialog C, after Close** (the run terminal's prompt is back; after a signal, after Dialog D). First dialog, the
> table's questions 1, 2, 3 and 5 in its words, with these labels:
> 1. "Yes, it stayed as it was" (true) / "No, the passthrough itself changed" (false, rule (b)) / "Only what the run
>    showed changed".
> 2. "Yes, tracking stayed normal" (true) / "No, tracking was not normal" (false, rule (b)).
> 3. "No, it never turned green" (false) / "Yes, the input itself turned green" (true, rule (b)) / "Only the boxes'
>    outlines were green".
> 5. (not asked after "It is still there", or after "Something the run showed stayed": then false) "No, nothing stayed"
>    (true) / "Yes, and it has gone now" (false, rule (b)) / "Yes, and it is still there" (false, rule (b); the headset
>    comes off). After either Yes: "What stayed in view?" with the four labels of "A removal during a step".
> A third label of question 1 or 3 means the answer was about what the run showed. Then, in the next dialog, show "What
> the run showed does not count", ask the same question again in the same words with only its first two labels, and
> write down both answers; the field records the second.
> Second dialog, every step: "Did you press Stop, or did the run end by itself?" - "It ended by itself" / "I pressed
> Stop" (then the Stop question); and "Did you take the headset off at any time other than when the window told you to?"
> - "No" / "Yes" (then the dialog "You took the headset off during step <step>. Why?" of "A removal during a step").
> Then the step's own questions after Close, as its section lists them, in further dialogs.
>
> **The Stop question:** "Why did you press Stop?" - "Passthrough changed or input green" (rule (b)) / "Tracking was not
> normal" (rule (b)) / "I want to end the sitting" (rule (b), the last line) / "Another reason" (the owner types it; the
> record is spent; rule (c) on the step's list; stage nothing until I have answered, rule (e)). Typed words that name
> the passthrough, green or tracking: rule (b).
>
> **Dialog D, the view after a signal** (30 s after a run ended by your Ctrl-C): "Look around. Is the view through the
> headset the same as before the run?" - "Yes, the same as before" / "No, it changed" (rule (b)) / "The headset is off;
> I cannot tell". Note that it was asked after a signal; the field `passthrough_unchanged_for_the_watch` stays null.
>
> **Dialog E, after a Cancel, a hold that ran out, or "Something else" at the starting state:** "The window ended before
> Start (<a Cancel / the ten minutes ran out / Something else>). Why?"
> - "I pressed it by mistake" (Cancel) or "I needed more time" (hold): no answer from me needed; the retry needs Dialog A
>   ("Go: open the <step> window again") and Dialog B, with the `-2` names.
> - "Something about the view, headset or window" (the view, the headset, the window or its text): rule (e).
> - "I do not want to go on today": rule (b), the owner asking to stop.
> After "Something else" at the starting state, instead: "What did you see?" - "Not in colour" / "Not steady (judder or
> freeze)" / "Something else" / "I pressed it by mistake"; always rule (e) (card:492). No answer, or one you cannot
> place: rule (e).
>
> **A repeat after a spent record** (only after my answer): "Do you approve a repeat of <step> under a new record?" -
> "Yes, I approve a repeat of <step>" / "No repeat today"; then Dialogs A and B.

Line edits that go with it:
- card:121, after "**The owner's first word: to go on to this step.**" insert "(Dialog A, "Go: open the <step> window".)"
- card:123, replace "you do not read them out unless the owner asks" with "you do not show them in a dialog unless the
  owner asks".
- card:125, replace "Only when the owner, having read the notice pages in the window, tells you to release," with "Only on
  Dialog B's "Ready, release Start", picked after the owner has read the notice pages in the window,".
- card:129, replace "Right after the wearer has pressed Close, ask these, one at a time, in these words, and write each
  answer word for word with its time," with "As soon as the run terminal's prompt is back (the window has closed), ask
  these by Dialog C, in its words, and write each answer as "Words and answers by dialog" says,". In the same line
  replace "you write down both answers when a question is asked again" with "you write down both answers when a
  question is asked again, and the questions are asked by dialog with fixed labels".
- card:139, replace "Not read to the wearer: questions 1 and 3 ... ask the question again in the same words, and write
  down both answers word for word with their times; the field records the second." with "Not shown to the wearer
  beforehand: questions 1 and 3 are about the passthrough picture itself (the Arcturus input). What the run shows does
  not count: the boxes, whose outlines are green, and at L-D2 the canary's picture, which covers the middle of the view.
  The third label of each ("Only what the run showed changed", "Only the boxes' outlines were green") leads to the
  second asking described under Dialog C; the field records the second answer."
- card:491, replace "ask the owner why, and after the hold also whether they wish to go on (a Yes to that is neither a
  reason nor the owner's first word), and write the answers down word for word with their times" with "ask Dialog E and
  write the answers down as "Words and answers by dialog" says (the retry's "Go" label is the first word; nothing else
  is)".
- card:505, replace "ask "Why did you press Stop?" and write the answer word for word with its time." with "ask the Stop
  question (Dialog C) and write down the answer."
- card:509, replace "no release before the owner, having read the pages, says to release" with "no release before the
  owner, having read the pages, picks "Ready, release Start"".
- card:141 ("Send me"), after "the answers after Close word for word with the questions, times, fields and what each
  records;" insert "for every dialog, its time, every label offered and the one picked, or the words typed; the heat,
  load, charger and battery readings of the step;".

**Answer to the Frame manager (point 2).** Subject to one owner answer (question 1 below; the card is written for the
recommended one): a picked label, or a typed answer that plainly says the same, is the word or answer, written exactly
with the dialog's time; one time stands for a several-question dialog, and you say which questions it held. The card now
fixes every label and what follows it (Dialogs 0, A to E, the Stop question, the repeat). Questions after Close go by
dialog, several in one. Your premise that a No cannot be probed does not hold: questions 1 and 3 get a third label,
"only what the run showed", which leads to the second asking (the ask-again rule stays); a plain No stays a No and ends
the sitting. The explanation is not shown beforehand; the questions' own words carry it. Never re-ask what the window
asks (starting state, pages, its questions, its watch).

### Point 3. The 600 s hold

**Decided.** Code correction (read, above): the 600 s count from the window's opening, but the window looks for the
release, and applies the bound, only while its last notice page is up; on an earlier page it waits however long, and if
the last page is reached after 600 s without a release it ends at once. The guide's "as in the camera guide; ten minutes
unreleased ends the window" (tree2 docs/guides/camera-hud.md:1094-1096) and card:124 are inexact; `camera_guide` polls on
every pre-Start page (analysis-interaction, camera_guide.py:867-882; not re-read by me). Today's whole hold took 42 s
(FM 183110Z: first word 13:27:15, second word 13:27:57), so the hold is not tight; still, the screen question and the
one-metre instruction move to Dialog A, before the window opens, and the release label repeats the screen check so it
holds at the release.

**Card text.**
- Replace card:124 with:
  > 4. **The Start hold.** On the last notice page the line under the text reads "Start is off until the Frame manager
  >    says go. Please wait". The window counts 600 s from its opening, the starting-state page included, but it looks
  >    for your release, and applies the 600 s, only while its last notice page is up: on an earlier page it waits
  >    however long it takes, and if the wearer reaches the last page more than 600 s after the opening without a
  >    release, it ends at once. It then ends `error`, `start_hold_not_released`, nothing launched, the record unspent,
  >    and shows "Not started (start_hold_not_released). Nothing was launched. Tell the Frame manager." Inside the hold
  >    there are only the window's pages and Dialog B; the screen question and, at L-D5, the one-metre instruction come
  >    before, in Dialog A. Never type a release before Dialog B's "Ready, release Start": a release file made earlier is
  >    seen the moment the last page appears and lets Start come on without the owner's word. After a hold that ran out,
  >    Dialog E; a retry is the same record with the `-2` report and release names, on the owner's two words.
  >    **Card over guide:** the guide says ten minutes unreleased end the window "as in the camera guide"; at this pin
  >    `camera_hud --window` applies the bound only on its last notice page.
- Replace the first sentence of card:220 ("Before the release, ask the owner "Is any screen ... " and note the answer
  (...)") with "Before the window opens, Dialog A's question 2 asks the owner whether any screen showing the Frame's
  desktop, the window or the SteamVR mirror is where the cameras can see it, and you note the answer
  (`operator_observations.no_screen_showing_the_frames_output_in_the_cameras_view`; G8's last clause is recorded by no
  run); the release label repeats it." Replace "Ask the same before each camera step's release. If the answer is Yes, do
  not release: tell the owner, and release only when the owner says that screen is out of the cameras' view or off and
  tells you to release; write down both answers with their times." with "The same in each camera step's Dialog A. If the
  answer is Yes, open no window: Dialog A says what follows."
- In card:427 replace "Before the release, besides the screen question, tell the wearer:" with "Dialog A's question 1
  carries, as the step's briefing:".

**Answer to the Frame manager (point 3).** Yes: the screen question and the one-metre instruction go into the first-word
dialog, before the window opens; the release label repeats the screen check. Correction: the 600 s count from the
opening, but the bound and the release are applied only on the last notice page (display_window.py:459-474); on earlier
pages the window waits. Never touch the release file before "Ready, release Start". Today's hold took 42 s.

### Point 4. Heat and power

**Decided.** No row or guide sets a temperature, battery or charger condition (read; the only mention of heat is tree2
live-capture.md:904-906). The rows' numbers stay the only pass lines (read, live-capture.md:185-190, decision 7), so a
line missed on a hot device is missed like any other: rule (c). Today: 84 to 97 °C with the fan at its limit (FM
173049Z, 183110Z, 185337Z); speed far inside the camera lines (p95 41 to 61 ms against 200), the tightest margin the
hide poll (about 10.8 to 13.0 ms against 20 ms, FM 173049Z), which decides L-D3 and B4 condition (1). Whether to wait
for cooling is the owner's comfort; today it was asked per step ("Go on now" / "Cool first" / "Stop here for today",
FM 183110Z). The card keeps that: the readings are shown in Dialog A and "Wait: ask me in five minutes" lets the owner
cool first each time, so no separate owner question (the analysis's heat question is not put; see "Findings not
applied"). The reading is taken before the first word (check-conditions M2): once the window is open nobody waits.
Power: the charger is the owner's comfort (check-conditions S2); the card only stops on a low battery off the charger,
because a shutdown is a crash.

**Card text.**
- New bullet after card:42 (after point 1's bullet):
  > - **Heat and power.** Before each step's first word read the hottest CPU zone, the load, the charger and the battery,
  >   and show them in Dialog A (the owner chooses there whether to wait). If the charger is not online and the battery
  >   reads under 30 %, stage nothing: tell the owner and me. Read heat and load again at the release (in your shell,
  >   no dialog) and after the watch, and the fan controller's over-limit warnings in the journal from the first word to
  >   the end of the watch (their number and the highest temperature they name). Once the first word is given nobody
  >   waits for cooling: the fan at its limit or a higher reading after it is reported with the step, not a reason to
  >   hold the release. On 2026-12-06 it read 84 to 97 °C worn, and the battery rose from 66 % to 97 % on the 15 V
  >   charger.
- Replace card:161 with:
  > **(d) Only reported:** the speed figures of criterion SV9 beyond the rows' own lines, the paced retirement's settles,
  > a solver caution, `complete: false` on L-D2 with the lines of its list met, the heat, the load, the battery and the
  > fan controller's warnings, the journal's camera lines (Part 0 step 9 (2)), `frame_expired.count`, and anything the
  > rows do not name. None of these stops anything. A line of a step's list that is missed while the Frame is hot is
  > missed like any other: rule (c). If the Frame shuts itself down or SteamVR ends, that is a crash: rule (b).

**Answer to the Frame manager (point 4).** Before each first word you read heat, load, charger and battery and show them
in the first-word dialog; the owner chooses there to go on or wait ("Wait: ask me in five minutes"), as today. Off the
charger with the battery under 30 %: stage nothing, tell the owner and me. After the first word nobody waits: the fan at
its limit before a release is reported, not a reason to hold. A p95 over its line on a hot device is a failed line like
any other (rule (c), decision 7); a repeat is a new approval (rule (f)). Readings again at the release and after the
watch, with the fan warnings, are sent with the step.

### Point 5. Duration and the break

**Decided.** 25 to 30 minutes is about twice too short (FM's 60 to 75 minutes agrees with the analysis's own estimate;
the cloud rehearsal's 11 minutes were window time only). The break after B4 is accepted (owner item S rule 5; tree2
camera-hud.md:1759). A pause between other steps on the owner's asking is their comfort; it does not move the Stop run
(check-conditions N2). After a break the readings are compared with those before it (check-conditions S3), and before
L-D4 and L-D5 the headset must be out of standby (read, card:423, `headset_in_standby_at_start` spends the record).
The Frame manager does not start a break by itself: it offers it ("Break first" in Dialog A before L-D4) and the owner
chooses; heat and battery are shown there. The pause run's 7 minutes of waiting are the coordinator's reading of FM
185337Z (answers 6 min 50 s to 8 min 22 s after the run), not a measurement.

**Card text.** Replace card:44 with:

> The owner wears the headset; "the wearer" below is the owner. Plan on about 60 to 75 minutes for the five steps and
> the Stop run, without retries, plus any break (the cloud rehearsal's five windows alone took about 11 minutes; on
> 2026-12-06 the positions run took about 3.5 minutes from the first word to the reading after it). The owner is told
> this in Dialog 0.
>
> **The break.** The owner accepted a break after B4 (rule 5 of route step 6). Dialog A before L-D4 offers it ("Break
> first"). Between any two other steps the owner may also ask for a pause; nothing is staged between steps, so a pause
> costs no record, and it does not move the Stop run, which stays last. During a break, or while you read a step's
> files, the wearer may take the headset off. Before the next first word: the headset is on and out of standby
> (XRService's `onLeaveStandby` line after the last standby), the counts are stable again, and you take the process
> reading; compare it, and the boot id, with your reading after the last watch: a difference is a restart, "A crash or a
> restart at any point" (rule (b)). With the headset on again, Dialog A's question 1 also asks "Does passthrough look
> as before the break?" (labels "Yes, as before" / "No, it looks different"; on No stage nothing and tell me). For L-D4
> and L-D5 this matters: a run that starts in standby is refused at its watch (`headset_in_standby_at_start`) and spends
> its record. After a break in a new shell, type B4's hand-over block again and check the printf line in both shells.

**Answer to the Frame manager (point 5).** Yes: the card now plans 60 to 75 minutes plus breaks, and Dialog 0 tells the
owner. The break after B4 is accepted (rule 5); you offer it in Dialog A before L-D4 with heat and battery beside it,
and the owner chooses; the owner may also pause between other steps. You do not break on your own. After a break: out of
standby, counts stable, process and boot ids compared with the last watch's, passthrough asked, hand-over retyped in a
new shell.

### Point 6. The owner opening the Arcturus application

**Decided.** During a run or its watch: the passthrough rule. The dark moment at the closing (FM 174110Z item 14, "Went
dark briefly"; FM 181526Z "Went dark for a moment") is a change to the passthrough picture, so it is rule (b) whether or
not the wearer reports it (standing rule: any change to the passthrough image during a displayed step or its watch). The
draft's card:11 "A change the wearer sees" narrows the rule; corrected (check-conditions M3). Before Start in a window:
Ctrl-C, record unspent. Between steps: today's practice (a record, the coordinator's answer, five minutes after the close,
passthrough normal by the owner) was given for the camera checks of the re-install sitting (owner item 2; tree2
docs/guides/camera-probe.md:70-85), not for this sitting; whether camera steps may go on after an opening is what runs,
so it is owner question 3 (check-conditions S4). The Frame manager learns of an opening from the journal (check-conditions
S5: today it learned of the first only from the socket, FM 172912Z). The card must not ask about Developer camera access:
asking it sent the owner into the application today (FM 185337Z item 1: "Me: checking Developer access", and a dark
moment at the close) (check-conditions S6).

**Card text.** New section after card:505 (end of "A passthrough change, or a Stop"):

> ## If the owner opens the Arcturus application
>
> Never ask or suggest anything that sends the owner into the Arcturus application, Developer camera access included.
> Dialog 0 tells the owner once what follows. You learn of an opening from the owner or from the journal ("Game process
> added" or the application running; Part 0 step 9 (3)) or the process table. Then, by when it happened:
> - **During a run or its watch:** rule (b), the passthrough rule: its closing darkens the view (2026-12-06, twice).
> - **During a window before Start** (a notice page or the hold): release nothing. Press Ctrl-C once in the run
>   terminal: the window ends `cancelled`, `signal`, exit 130, the record unspent (in a camera step the camera report
>   says `camera_half_not_started`). Then as between steps.
> - **Between steps** (or after that Ctrl-C): stage nothing. Write the record as on 2026-12-06: the application's start
>   and end lines; the camera service's process id, start time and version id; the lease lines; the socket and its
>   listener; any crash or restart line; vrserver and vrcompositor; the counts. Ask the owner by dialog what they did in
>   it and what they saw when it closed. Send it to me and wait for my answer.
> After my answer, and only as it says. What I answer is fixed in advance: a changed version id ends the camera steps on
> this card (condition 4); a new camera service process in the same boot is rule (e); otherwise <the owner's answer to
> question 3, as the coordinator writes it in>. A crash or a restart at any point is rule (b).

Also: in card:510 replace "no Arcturus application launched;" with "no Arcturus application launched by you, and nothing
asked that sends the owner into it (if the owner opens it: "If the owner opens the Arcturus application");". In card:11
replace "A change the wearer sees in passthrough during a run or its watch, or a crash, ends the sitting" with "A change
to the passthrough picture during a run or its watch (one the wearer sees, or one the journal shows: Part 0 step 9 (3)),
or a crash, ends the sitting".

**Answer to the Frame manager (point 6).** During a run or its watch an opening ends the sitting: the dark moment at the
close is a passthrough change (rule (b)), reported or not. During a window before Start: Ctrl-C, record unspent, then as
between steps. Between steps: a record as today, my answer, and then what the owner decides (question 3 to them; the
recommended answer is today's five minutes and passthrough normal). A new version id ends the camera steps; a new service
process in the same boot is rule (e). Watch for "Game process added" in the journal. Ask nothing that sends the owner
there, Developer camera access included; Dialog 0 tells the owner once.

### Point 7. The platform condition and the camera service's identity

**Decided.** Add the camera service's version id to condition 4 (a re-install is not seen by `record.sh`, whose service
hash reads `unknown`, FM 084401Z). Its process id and start time: a restart in the same boot is rule (e); a new boot
during the sitting is a restart, rule (b) (check-conditions M1: the analysis's "go on if it holds" would have let a
reboot between steps pass). Spell out the provider check and the seven counts with the values of 13:30:43 on 2026-12-06
(FM 183110Z). The commands that read these are not rehearsed (check-conditions S8): marked so.

**Card text.**
- Replace card:25 with:
  > 3. **For L-D2, B4, L-D4 and L-D5 only:** the provider present and the two camera checks done on the platform and
  >    the camera service as they are now. They ran on 2026-12-06 (the probe at 13:17:58, the 10-second check at
  >    13:21:04 EST) with the application's build 27155510 and the camera service's process 238694 (started 12:25:09),
  >    version id `f8011c83…`, with the results I named. **Your read-only check of the provider:** the socket file
  >    exists; the process listening on it is CameraControl with the camera service's process id; the last lease line
  >    since boot is "Granted the provider's pipeline lease" with no "Provider released its pipeline lease" after it; no
  >    process of the application runs. Do not ask the owner whether Developer camera access is on (checking it means
  >    opening the application); the socket, its listener and the lease stand in for it. Without these only L-D3 and
  >    the Stop run run, and the camera steps move to a later sitting.
- Replace card:26 with:
  > 4. **The platform and the camera service unchanged** since those checks: SteamOS build, SteamVR package, Mesa, the
  >    Arcturus application's build, and the camera service's version id (its version file, read by hand: `record.sh`
  >    does not show a re-install). After a change of any of these the checks come first, on a card of their own, and
  >    only L-D3 and the Stop run run on this card. At Part 0: if the boot is the one of the checks (`ca8b1f76`) and the
  >    camera service's process id or start time differs from 238694 / 2026-12-06 12:25:09, the service restarted
  >    without a reboot: stage no camera step and tell me (rule (e)). If the boot is a new one and the version id is
  >    unchanged, a new process id is expected: read condition 3 again, go on if it holds, and give me the new boot id
  >    and process ids in Part 0's report. From the sitting's first first word on, the boot id, the camera service's
  >    process id and start time, and vrserver's and vrcompositor's process ids stay the same: read them before every
  >    first word and compare them with the reading after the last watch. A new boot is a restart (rule (b)); a new
  >    camera service process in the same boot is rule (e).
- Replace card:50 with:
  > 1. **State:** boot id; OS build; SteamVR package; Mesa; the Arcturus application's installed build; whether any
  >    process of the application runs; the camera service's process id, start time and version id; the socket, its
  >    listener and the last lease line (condition 3); vrserver and vrcompositor; the usual counts and the `record.sh`
  >    baseline; charger, battery, load and the hottest CPU zone. **The usual counts** are the seven of your readings of
  >    2026-12-06, stable over 15 s: IPE failures, colour connects / disconnects, ownership requests, iova faults, ICP
  >    IRQ, suspend exits, failed recoveries. Expected, as at 13:30:43 on 2026-12-06 unless I tell you of a change (a new
  >    boot with new process ids of the camera service, vrserver and vrcompositor is not a difference at Part 0; give
  >    the new values): boot `ca8b1f76`; SteamOS 20261201.6121205; SteamVR package r26931722+6968e2a5-1; Mesa
  >    27.0.0_devel+git4e819fca-2; application 27155510, no process of it; camera service 238694 (started 2026-12-06
  >    12:25:09), version id `f8011c83…`, listener CameraControl 238694, lease granted 12:25:11.6 and not released;
  >    vrserver 2273 and vrcompositor 2394; counts IPE 5, colour 1/1, ownership 1, the rest 0. A rise of IPE at a
  >    headset-on, and of colour or ownership at an opening of the application, is reported only; a rise of any other
  >    count during a step is rule (e).
- In card:95-98 the process reading becomes `ps -o pid=,lstart=,comm= -C vrserver,vrcompositor,CameraControl` with
  "Three lines expected", and this sentence before the block: "This block and those of step 9 (3) were not rehearsed
  (the cloud has no SteamVR, journal or camera service). If one prints nothing or an error, say so and give the reading
  as you made it on 2026-12-06; an empty or failing reading is not by itself rule (e). The name CameraControl is from
  your reports; if its line is missing, condition 3's listener check decides."

**Answer to the Frame manager (point 7).** Yes. A new version id puts the checks first and only L-D3 and the Stop run
remain. A new camera service process in the same boot is rule (e). At Part 0 a new boot with the same version id is
expected (read condition 3 again, send the new ids); during the sitting a new boot is a restart, rule (b). "Your usual
read-only check" is now spelled out (socket, CameraControl listener with the service's pid, last lease line granted and
not released, no application process), and "the usual counts" are the seven of your readings with the values of 13:30:43,
including which rises are only reported.

### Point 8. The scheduled read-only check

**Decided.** The job stays as the owner confirmed it (FM 185337Z: set up at 13:53 on "Yes, set it up in this session";
owner item 14b). Inside a step it is deferred, not answered with look-ups, so it never takes the session's turn in a
hold or a run, when the Frame manager must watch the journal for the signal. The deferral is when it is done, not a
change of the job, and it goes to no one (check-conditions S7). No owner question.

**Card text.** New bullet after card:17 (end of "The standing rules"):

> - **Your scheduled read-only check** (06:48 and 18:48 EST, shifted by up to half an hour) may arrive during the
>   sitting. If it arrives between a step's first word and the end of that step's reading by the rule, note the time in
>   your session, message no one, and run its look-ups right after that reading, before the next first word, or in a
>   break. This is when you do it, not a change of the job; do not ask the owner about it. If the look-ups find a change
>   (SteamOS, SteamVR or the Arcturus application's build, the camera service's process or version id, the socket or its
>   listener, a lease release, an application start, a crash entry), conditions 3 and 4 decide, and you stage no camera
>   step until you have told me.

**Answer to the Frame manager (point 8).** Keep the job unchanged. If it fires from a step's first word to the end of
that step's reading, note the time, message no one, and do the look-ups after the reading (or in a break); that is timing,
not a change of the job, and needs no owner word. Findings fall under conditions 3 and 4.

### Point 9. The journal's camera lines after a camera step

**Decided.** FM's premise is right: card:163's "anything this section does not cover" would make every camera step rule
(e), on lines that also come with nothing of ours running (FM 185337Z table: 13:13 15/2/7/4, 13:23 16/4/11/2, and the old
idle service 01:35 to 01:47). They are only reported, counted per minute by the Frame manager's own reading of 2026-12-06
(not by a new unrehearsed command: the analysis's awk was tried only on invented lines). A narrow guard stays: a line
that says the passthrough picture switched, between Start and the end of the watch, is a passthrough change, rule (b)
(check-conditions M3); "Passthrough cameras paused" is expected at a standby (FM 185337Z: logged at the standby of
13:29:16), so it counts only without a standby just before it (check-conditions M4).

**Card text.**
- Replace card:95's sentence "**After each watch** also read the journal, read only, from the release time you wrote down
  to now, for an exit, crash or restart of steamwebhelper, XRService or the session (process, signal, time, as in your
  reading of 2026-12-06). Any such line is rule (b)." with:
  > **After each watch** also read the journal, read only, from the step's first word (write its time down) to now:
  > (1) For an exit, crash or restart of steamwebhelper, XRService, the camera service or the session (process, signal,
  > time, as in your reading of 2026-12-06). Any such line is rule (b), except the camera service's, which is rule (e).
  > (2) After a camera step (L-D2, B4, L-D4, L-D5), the four kinds of camera lines of your table of 2026-12-06 (the
  > kernel's "qcom-camss" lines; XRService's "ISP to kernel offset has changed"; "We will drop" or "Large drop detected"
  > outside the kernel's lines; "not in-sync"), counted per minute as you counted them that day, with what was happening
  > in each minute (first word, Start, the run's end, the watch, standby). They are **only reported** (rule (d)) and never
  > stop a step: on 2026-12-06 they came in every camera run and also with nothing of ours running.
  > (3) After any step, these lines with their times, word for word:
  > ```bash
  > journalctl --no-pager -o short-iso --since "$SINCE" | grep -E 'Color passthrough cameras disconnected|Color passthrough requested: 0|Passthrough cameras paused|Restarting cameras|Large shown VIO jump|Game process added'
  > ```
  > (`SINCE="YYYY-MM-DD HH:MM:SS"`, the first word's local time.) Between Start and the end of the watch: "Color
  > passthrough cameras disconnected" (with "switching Room View to use tracking cameras") is a passthrough change shown
  > by the journal, rule (b), whatever the wearer answered; "Color passthrough requested: 0" or "Restarting cameras" is
  > rule (e); "Passthrough cameras paused" is rule (e) only when the journal shows no standby of the headset in the 10 s
  > before it (a standby with the headset off, planned at L-D4 and L-D5, is not this case). "Large shown VIO jump" is only
  > reported (tracking is the wearer's question 2). "Game process added": "If the owner opens the Arcturus application".
  > Lines before Start or after the watch are only reported.
- card:163: after "a line you cannot read from the output;" insert "a line of Part 0 step 9 (3) that it names as rule
  (e);"; after "anything this section does not cover" add "(the journal's camera lines of Part 0 step 9 (2) are covered:
  rule (d))".
- card:518 ("After the sitting"), after "the baseline after." add "The camera-line counts per minute of every camera step,
  and the same count over the whole sitting, from the first first word to the end, so that the minutes between steps
  are there for comparison."

**Answer to the Frame manager (point 9).** Only reported, never rule (e): they came in every camera run and also with
nothing of ours running. A count per minute by your own reading of 2026-12-06 is enough, from the first word to the end of
the watch, plus one count over the whole sitting at the end. Exits and crashes stay rule (b) (the camera service's: rule
(e)). One guard is new and has a command: "Color passthrough cameras disconnected" between Start and the end of the watch
is a passthrough change, rule (b); two other lines are rule (e); "Passthrough cameras paused" counts only without a
standby just before it.

### Point 10. Other objects get their own box at L-D4 and L-D5

**Decided.** FM's premise is right (read): the display boxes every label at or above 0.5 inside the region
(`boxes.py:212-270`; `camera_stage.py:1009-1014`); `--target-label` only chooses the report's G10 verdict
(`camera_hud.py:1852-1853`); no option or record field filters labels. The machine lines read only the bottle, but the
window's questions say "the box" (`display_guide.py:81-91`), so a truthful No about another box, or an "Off it" at the
centre about a `person` box, fails L-D4 or triggers rule (f) (check-view must_fix 6; E114: person in 19 of 20 centre
frames, FM). Turning screens off is not the remedy: a dark monitor was still named `tvmonitor` in 16 and 14 of 20 frames in
the cloud study (synthetic images, not headset data). The wearer is told, by dialog before the window opens, that every
question about the box means the box named bottle (check-view should_fix 1); after Close the Frame manager asks every time
(it cannot see the window's answers before the extraction, check-view must_fix 5). Which way the owner faces and whether
screens are moved is the owner's room: owner question 2 (with the canary's monitor straight ahead of the chair under the
canary procedure (K), check-view should_fix 3).

**Card text.**
- New bullet after card:41:
  > - **Other boxes.** At L-D4 and L-D5 the headset draws a box with a name around every object the detector finds, not
  >   only the bottle (the second notice page says so). On 2026-12-06 the camera runs named, besides the bottle, `person`
  >   (most likely the wearer's own hand or arm), `tvmonitor` (some screen) and now and then `car`, `cat` or `dog`; a
  >   switched-off screen is still likely to be named `tvmonitor`. Such boxes do not change the machine lines; they matter
  >   only if the wearer answers about one of them, which the briefing of L-D4 and L-D5 prevents. For L-D4 and L-D5 the
  >   wearer <the owner's answer to question 2, as the coordinator writes it: e.g. "faces a direction with no screen in
  >   sight, the chair turned away from the canary's monitor, set up in the break after B4">.
- Add to the briefing in Dialog A's question 1 for L-D4 and for L-D5: "In this run only the box named bottle counts.
  Boxes with other names, for example person or tvmonitor, may appear and stay. Every question about the box, in the
  window and after it (whether the bottle was boxed, where the box sat, whether it was gone or came back), means the box
  named bottle only." For L-D4 add: "When the screen tells you to turn your head away, turn toward a side where no
  screen is, if there is one."
- After the end of card:409 (L-D4's "After Close") and after card:473 (L-D5's "After Close"), add: "Ask also, in a
  dialog: "During the run, did you see boxes with a name other than bottle?" - "Yes" / "No" / "I cannot tell"; and "When
  you answered the window's questions about the box and where it sat, did you answer about the box named bottle?" -
  "Yes, the box named bottle" / "No" / "I could not tell which". Write both down and send them. They change nothing: the
  window's answers stand as given and the step is read by its list as written; I read them beside the report's
  `labels.rows` lines."

**Answer to the Frame manager (point 10).** Your premise is right: every label at 0.5 or above in the region is boxed;
`--target-label` only picks the verdict label. Another box cannot change the machine lines, but a truthful No, or an
"Off it" at the centre about the wrong box, fails L-D4 or stops L-D5. The wearer is told in the first-word dialog of L-D4
and L-D5 that every question about the box means the box named bottle; after Close you ask every time whether other
boxes appeared and which box the answers were about (it changes nothing in the reading). Switching screens off does not
help (a dark screen is still likely named). Which way the owner faces, and whether screens are moved, is put to the owner
(question 2).

### Point 11. Where the window sits while L-D2's picture is up

**Decided.** FM's premise is right in effect (read): the picture is head-fixed
(`overlay_bridge_rendering.cpp:79-80`), 0.9 m wide at 0.75 m, opaque (`contract.py:465-469`), about 62 by 43 degrees
letterboxed (computed); the cue is only in the window (`guide.py:182-184`, no sound); a missed cue gives
`label_frames_print` 0, L-D2 fails, and under S(2) B4, L-D4 and L-D5 do not run; an early look is worse (a horse in the
panel-only frames). Where the gamescope window appears in the headset is not known (the code sets only its size,
`display_window.py:299`). The written canary procedure (scratchpad canary/final.md, recommended (K)) keeps the head still
facing the monitor and presses a presenter, so the analysis's turning, seat-moving and "face the first way again" texts
are dropped (check-view must_fix 2 to 4). The check at L-D3 must allow for the picture reaching beyond the corner boxes
at the sides: the corner boxes sit 6/64 in from the panel's edges (read, `box_scenes.py:34-37`), and the 773 by 512
picture fills the tile's whole width, so at the sides it reaches 6/64 beyond the boxes' outer edges; above and below it
stays inside them (check-view must_fix 1, re-computed). The middle box is 12/64 wide (read, box_scenes.py:38), twice that
band, so it is the measure given. The analysis's new condition 10 (asking the owner how the window behaved) is not put
in the card (check-view should_fix 2); the coordinator may ask it beforehand as information ("Still open"). Who checks:
the wearer, the only one who can see it, at L-D3 and after L-D2.

**Card text.**
- Replace card:39 with:
  > - Seated for L-D3 and L-D2, on the same chair, which does not move between them, facing the canary's monitor straight
  >   ahead as L-D2's set-up describes; the presenter lies on the table during L-D3. L-D2's picture is opaque, about 62
  >   degrees wide and 43 degrees tall in the middle of the view, and it moves with the head. L-D3's panel is the same
  >   panel, so L-D3 shows where the window falls (Step 1). For B4, L-D4 and L-D5: as card:41's "Other boxes" bullet
  >   says, with room to turn the head.
- After card:198 (L-D3's release block), new paragraph:
  > **The window's place for L-D2.** Dialog A's briefing for L-D3 adds: "Sit as you will sit for the canary, facing its
  > monitor. After the panel has gone blank for the third time, keep your head pointed at the monitor and, moving only
  > your eyes, see whether you can read the window's text and see its Stop button outside the square that the four
  > corner boxes mark. At the left or right of that square it counts only if it is farther out than the width of the
  > middle box (the canary's picture reaches a little beyond the corner boxes at the sides); above or below the square,
  > outside it is enough." After Close, among L-D3's questions, ask: "With your head pointed at the monitor, were the
  > window's text and its Stop button outside the square of the four corner boxes, and at the left or right farther out
  > than the width of the middle box?" - "Yes" / "No" / "I cannot tell". Write it down
  > (`operator_observations.window_outside_the_panel_for_l_d2`, noted; it does not count for L-D3). With Yes, L-D2 goes
  > on as written. With No or "I cannot tell", L-D2 is not staged on this card; under rule S(2) B4, L-D4 and L-D5 then do
  > not run today; the Stop run still runs last, on the owner's words. Do not ask the wearer to move the window or the
  > chair. Tell me the answer with its time.
- At L-D2 (with the canary procedure's own texts, final.md 4(d)), add to Dialog A's briefing for L-D2: "During the
  canary keep facing the monitor as you did when you checked the window at the boxes. Do the second part only when the
  window's text tells you to, never by counting seconds. If at any time you cannot read the window's text or see Stop,
  do nothing with the presenter and keep facing the monitor; the canary will then fail and the camera steps after it
  will not run today. If the passthrough changes and you cannot see Stop, take the headset off." After Close, among the
  questions: "Could you read the window's text and see Stop all through the picture's time?" - "Yes" / "No" / "Only part
  of the time". Write it down; it changes nothing in the reading of L-D2 (card:264).

**Answer to the Frame manager (point 11).** Your premise is right: the cue is only in the window, with no sound, and the
steps run by clock, so a missed cue fails L-D2 and stops B4, L-D4 and L-D5 that day; an early press is worse. Where the
window appears in the headset is not known from the cloud. At L-D3, seated in the canary's seat facing the monitor, the
wearer checks that the window's text and Stop lie outside the square of the corner boxes (and at the sides farther out
than the middle box's width). You stage L-D2 only on a Yes; on No or "I cannot tell", L-D2 is not staged and you ask
nobody to move anything. The wearer never acts by counting; with no Stop in sight the signal is taking the headset off.

### Point 12. The white service light (question 4)

**Decided.** Dropped for this sitting. FM's premise is right: the wearer could not see it while wearing, four times out of
four today (FM 174110Z item 15 "Can't see them while wearing"; 182237Z "Couldn't see it (wearing)"; 183110Z "I could not
see it"), and the new service logs no white-light line (FM 183110Z: "No LED request line"). No row or owner decision
names it (read: grep of tree2 live-capture.md rows G8 to G10 and L-D2 to L-D5); the guide itself says it is "recorded, not
acted on ... a wearer may not be able to see it with the headset on" (tree2 camera-hud.md:1906-1909). It decides nothing,
and every question costs wearing time in a dialog already holding four. The check's alternative (keep it, record "I could
not see it" as null) is sound in its mapping but not applied (see "Findings not applied"). Procedure, no owner question.
The red light: nothing is asked, as before.

**Card text.** Delete row 4 of the table at card:136. In card:139 replace "Question 4: the light is expected to be lit only
while the camera reader is active; "No" or "I could not see it" is written as given; after L-D3 it is not asked and its
field stays null." with "The white service light is not asked in this sitting: on 2026-12-06 the wearer could not see it
while wearing the headset, four times out of four, and the camera service now running logs no line for it.
`white_service_led_seen` stays null in every step; you write nothing for it. **Card over guide:** the guide's table asks
it after the camera steps. If the owner says unprompted that they saw the red light lit, that is rule (b)." In card:129
replace "This card departs from it in three places" with "This card departs from it in four places" and add "; the white
light is not asked".

**Answer to the Frame manager (point 12).** No longer asked; `white_service_led_seen` stays null in every step, noted on
the card as Card over guide. No owner question. A red light the owner says they saw lit still stops the sitting.

### Point 13. The number of pauses at L-D3

**Decided.** Yes, the wearer is told beforehand, in Dialog A (not in chat). The window gives no number and no cue (read,
display_guide.py:161-163), so "each" needs a known number; telling what will be shown is instruction, not leading (the
pause card told "eight pauses", tcc/pause-and-camera-checks-card.md:87). The blank is about 2 s, not 3 (read,
synthetic_rows.py with the card's `--seconds 90 --stops 3 --stop-seconds 3`: the panel is hidden 1 s after a pause's last
update and the next comes 3 s after it began; the check's "about 3 seconds" and card:169's "pauses of 3 s" describe the
pause, not the blank). The analysis's "If you are not sure, answer No" is not applied: it steers the answer, and a No ends
the sitting.

**Card text.** After card:169, insert:

> L-D3's briefing in Dialog A (it says what will be shown, not what to answer): "This step lasts 90 seconds and shows
> five named boxes. There are three pauses, about 20 seconds apart, the first about 20 seconds after the boxes appear. In
> each pause all the boxes should disappear for about 2 seconds and then come back. Watch the middle of your view.
> Afterwards the window asks whether the panel went blank in each of the three pauses." (Then the window-place sentences
> of "The window's place for L-D2".)

At the end of card:202 add: "The wearer was told the number in Dialog A; write the briefing as shown, with Dialog A's
time." In card:169 replace "three pauses of 3 s in which the panel must go blank" with "three pauses of 3 s, in each of
which the panel must go blank (for about 2 s: it is hidden 1 s after the pause's last update)".

**Answer to the Frame manager (point 13).** Yes: Dialog A tells the wearer three pauses, about 20 s apart, the first about
20 s after the boxes appear, each blank about 2 s. The window's question and its rule are unchanged; no count question
is added, and nothing tells the wearer how to answer.

### Point 14. Facts for Part 0

**Decided.** All four facts confirmed. Manifest `62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025`,
written on the evening of 2026-12-03 EST, verified again on 2026-12-06 (FM 041115Z items 4-5; 064327Z:10). Today's outputs
are in `artifacts/camera-hud/pause-observation.json` and `artifacts/camera/` (FM 173049Z, 183110Z), none under
`acceptance/`. The pause run was at the terminal (`operator_terminal`, FM 173049Z section 2), so L-D3 is still the first
`camera_hud --window`. `--validate` opens no camera (read at 357b45b and main): default helper is the fake
(`camera_hud.py:184`, used at :933 at 357b45b), any other refused (`validate_requires_fake_helper`, :949-955), its own
temporary `XDG_RUNTIME_DIR` (:963-965), a watcher stand-in (:966-968), windows offscreen (:1301), the bridge must report
`runtime_initialized` false (`overlay.py:387-388`). Caveat: decision 9 is open; another build rewrites Part 0.

**Card text.**
- card:35: replace "with the manifest written from those binaries on 2026-12-04 (Part 0 of that day's card)" with "with
  the manifest written from those binaries on the evening of 2026-12-03 EST (Part 0 of that day's card), SHA-256
  `62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025`, verified again on 2026-12-06".
- card:57: replace "the watcher as in the manifest of 2026-12-04. Send me the manifest's SHA-256: every record of the
  sitting binds it." with "the watcher `ebacd7e9…2222`; the manifest's SHA-256
  `62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025`. Another value: stop and tell me. Send me the
  manifest's SHA-256 with Part 0: every record of the sitting binds it."
- card:65: after the first sentence insert "It uses only the fake helper and refuses any other, gives it its own temporary
  lock folder, uses a stand-in for the presence watcher, forces its windows offscreen and runs the bridge without
  OpenVR: it opens no camera and shows nothing, whether or not the provider's socket is present. Run it before the owner
  puts the headset on: it keeps the processor busy for about two minutes (107 s on the Frame on 2026-12-03). Expect
  report schema 8 at this pin."
- After card:81 insert: "On 2026-12-06 nothing was written under `artifacts/camera-hud/acceptance/` (the pause run's
  files are in `artifacts/camera-hud/`, the camera checks' and the positions run's in `artifacts/camera/`). If the
  listing prints anything, stop and tell me."
- card:89: replace its first two sentences with "8. **The run terminal's environment.** The pause observation ran at the
  terminal on 2026-12-06 (`confirmation` `operator_terminal`), so the sitting's first window is still the first
  `camera_hud --window` on the Frame; the guided window of `camera_guide` has opened there before (E100, E103, E105,
  E106, and the positions run of 2026-12-06). In the run terminal, compare with your reading of 2026-12-06 at 13:23 for
  the positions run: `DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000`, then `700 steamos`." The command block and "If they
  differ, tell me before the first step." stay.

**Answer to the Frame manager (point 14).** All four are right, and the card now states them as expected values: manifest
62ca127f…18025; the folder is new and nothing of today collides; L-D3's window is the first `camera_hud --window` on the
Frame; `--validate` uses only the fake helper and opens no camera (read in code at 357b45b), so the listening provider does
not make Part 0 a camera step. Run it before the headset goes on. If decision 9 moves the build, Part 0 is rewritten.

---

## 2. Questions for the owner

At most three are truly the owner's; the rest is procedure. Most important first.

**Question 1. Header "Your word".**
"In the acceptance sitting the Frame manager will ask for each of your go-aheads, and for your answers, as choices you
click in its dialog, as it did on 6 December: one to open a step's window ("Go: open the L-D3 window"), one to let you
start it ("Ready, release Start"), and its questions after each step. You can always type something instead. What should
count as your word?"
- "Click or typed words (Recommended)": "As on 6 December. The choice you click is your word, written down exactly with
  its time and the other choices offered; a typed answer that plainly says the same counts too. Nothing opens or starts
  without one of them."
- "Typed go-aheads only": "You type the two go-aheads of each step yourself. Your answers to questions may still be
  clicks. Slower with the headset on, and the second go-ahead counts against the window's ten minutes."
- "Clicks only": "Only a clicked choice is your word. A typed message is not; the Frame manager then asks again with the
  choices before anything happens."
What the coordinator does: writes the answer, quoted, into "Words and answers by dialog" (the owner's answer of <date>);
for "Typed go-aheads only", Dialogs A and B ask for typed words and the labels "Go: ..." and "Ready, release Start" are
removed; for "Clicks only", the sentence on typed answers is removed.

**Question 2. Header "Screens in view".**
"In the first camera boxes and the 60-second run, the headset draws a named box around everything the camera recognises,
not only the bottle. Today it also recognised a screen somewhere in your room ("tvmonitor") and, most likely, your own
hand or arm ("person"). A switched-off screen is usually still recognised (in a cloud test with pictures, not on the
headset). The canary's monitor will stand straight ahead of your chair. You will be told that only the box named "bottle"
counts for every question. What should be done about screens for those two steps?"
- "Face away from screens (Recommended)": "Nothing is moved. In the break after the alignment step you turn the chair, or
  stand, so that you see no screen during those two steps, for example with your back to the canary's monitor. Fewer
  extra boxes near the bottle."
- "Leave everything as it is": "You stay in the canary's seat. A box named "tvmonitor" will likely sit behind the bottle
  through the minute; you answer about the box named "bottle" only."
- "Move every screen away": "Before those two steps you turn away or move every screen the cameras could see. The fewest
  extra boxes, the most rearranging, and it does nothing about the box around your hand."
What the coordinator does: writes the set-up into the "Other boxes" bullet (after card:41), into Dialog A's briefing for
L-D4 and L-D5, and, for the first or third answer, into "The break" as what is done there.

**Question 3. Header "Arcturus app".**
"During the acceptance sitting you might want to open the Arcturus app between two steps, as you did twice today. Each
time the view went dark for a moment when it closed, and the first time the app replaced its camera service. Opening or
closing it during a run or the half minute after it ends the sitting in any case. If you open it between steps and its
camera service is unchanged afterwards, what should happen?"
- "Go on after five minutes (Recommended)": "As today before the camera checks: the Frame manager records what changed, I
  answer, and the next step waits at least five minutes after the app closed and until you say the view looks normal.
  Each step still runs only on your word."
- "No more camera steps": "The steps without a camera that are still due (the synthetic boxes, the Stop run) may go on;
  the camera steps move to a later sitting, which I ask you for again."
- "End the sitting": "Nothing more runs that day; I come back to you."
What the coordinator does: writes the answer into the last paragraph of "If the owner opens the Arcturus application" and
into Dialog 0's bracketed sentence.

---

## 3. Edit plan for the card (in the order of the draft's lines)

Each edit's text is in section 1 (point given) or section 4 (marked "stale"). One editor applies them top to bottom; the
line numbers are the draft's.

1. card:1, title: "(L-D3, L-D2, B4, L-D4, L-D5)" becomes "(L-D3, L-D2, B4, L-D4, L-D5, then the Stop run)"; drop
   ", DRAFT" only when issued. (stale)
2. card:3: rewrite (stale, section 4).
3. card:10: "until the owner reopens them (my message above)" (stale, section 4).
4. card:11: passthrough rule widened to journal-shown changes (point 6).
5. card:12: consent adds "scores" (stale, section 4).
6. After card:17: new bullet, the scheduled check (point 8).
7. card:21: "(conditions 3 and 9)" adjusted to the renumbered conditions (stale, section 4).
8. card:23: condition 1 (stale).
9. card:24: condition 2, row L27 (stale).
10. card:25: condition 3 (point 7, also stale).
11. card:26: condition 4 (point 7).
12. card:27: condition 5, region (stale).
13. card:29: condition 7 removed (stale, decision 11).
14. card:30: condition 8 removed (stale, rule S(2)).
15. card:31: condition 9 kept, renumbered (stale note).
16. New condition (after the last): the owner's answers to questions 1 to 3 of this file, quoted in my message (points 2,
    6, 10).
17. card:35: manifest date and digest (point 14); decision 9 sentence (stale).
18. card:39: replaced (point 11).
19. card:40: the print replaced by the canary's monitor (stale; canary final.md 4(d) "Line 40").
20. card:41: monitor sentence (canary final.md 4(d) "Line 41"), then new bullet "Other boxes" (point 10).
21. After card:42: new bullets "How the wearer reaches you" (point 1) and "Heat and power" (point 4).
22. card:44: replaced (point 5).
23. card:50: replaced (point 7).
24. card:57: expected digests (point 14).
25. card:65: `--validate` sentences (point 14).
26. card:71: Part 0 step 5, the seed picture and the canary's monitor (stale; canary final.md 4(d) "Part 0 step 5").
27. After card:81: the folder sentence (point 14).
28. card:89: replaced first two sentences (point 14, also stale).
29. card:95: journal reading (point 9); card:95-98 process reading with CameraControl and the "not rehearsed" sentence
    (point 7).
30. After card:119: new section "Words and answers by dialog" (point 2).
31. card:121: Dialog A reference (point 2).
32. card:122: replaced (point 1).
33. card:123: "show them in a dialog" (point 2).
34. card:124: replaced (point 3).
35. card:125: Dialog B reference (point 2).
36. card:129: Dialog C, "prompt is back", departures four (points 2 and 12).
37. card:136: row 4 deleted (point 12).
38. card:139: replaced sentences (points 2 and 12).
39. card:141: "Send me" additions (point 2).
40. card:149: the Card over guide sentence on route step 6 (stale).
41. card:155: removal wording (point 1).
42. card:159: rule (c) (stale, rule S(2)).
43. card:161: rule (d) replaced (point 4).
44. card:163: rule (e): decision 11 clause removed (stale), Part 0 step 9 (2)/(3) insertions (point 9).
45. card:165: rule (f) (stale, rule S(3)).
46. card:169: "about 2 s" wording (point 13); L27 sentence (stale); then the L-D3 briefing (point 13).
47. After card:198: "The window's place for L-D2" (point 11).
48. card:202: briefing note (point 13).
49. Step 2 (card:218-268): the canary procedure's texts (canary final.md 4(d): the dialog before the first word, which
    goes before Dialog A at L-D2; "Monitor dark", which becomes Dialog B's second question; card:234; card:256; the
    action table; questions 6 and 7; the monitor off before B4; card:264). card:220 replaced (point 3). The L-D2 briefing
    additions (point 11).
50. Before B4's staging: "Is the canary's monitor switched off?" (canary final.md 4(d)), and the owner's set-up for L-D4
    and L-D5 from question 2 done in the break (point 10).
51. card:409: L-D4's "After Close" questions on other boxes (point 10); L-D4's briefing additions (point 10).
52. card:417: last sentence on rule (f) unchanged; the `frame_expired` sentence (stale, decision 11).
53. card:419: paragraph replaced (stale, decision 11).
54. card:427: Dialog A wording (point 3) and the L-D5 briefing additions (point 10).
55. card:473: L-D5's "After Close" questions on other boxes (point 10).
56. card:481: decision 11 sentences (stale).
57. card:491: Dialog E (point 2).
58. Before card:501: new section "A removal during a step" (point 1).
59. card:503: first sentence (point 1).
60. card:505: Stop question (point 2); after it, new section "If the owner opens the Arcturus application" (point 6).
61. New section "Step 6: the Stop run" after card:485 (before "A refusal, a retry, a spent record") (stale, section 4;
    commands to be rehearsed).
62. card:509: release wording (point 2).
63. card:510: Arcturus wording (point 6).
64. card:518: camera-line counts (point 9); the Stop run's files and extraction (stale).

---

## 4. Where the draft is overtaken by 2026-12-06

Owner answers are quoted from owner-answers-2026-12-06.md; runs are FM reports.

- **card:1 and card:3, not approved / not reopened / socket absent / L27 not run.** Overtaken on four counts: order
  accepted (item 6, "Yes, synthetic boxes first (Recommended)"); the five steps and the Stop run reopened for one sitting
  (item 11, "Yes, on those conditions (Recommended)"); the socket present since 12:25 (FM 174110Z); the pause observation
  ran 12:14:21 to 12:16:12 (FM 173049Z). card:3 must say: "From the coordinator session. ... On 2026-12-06 the owner
  reopened, for one acceptance sitting, the five steps L-D3, L-D2, B4, L-D4, L-D5 and the short Stop run (decision 3),
  in that order (decision 2), each on the owner's word at the time under its own one-run record; the camera provider is
  back and the two camera checks and the positions run ran that day. Nothing on this card runs until I have told you, in
  these words, "This card is issued for the acceptance sitting", which I send only once the build (decision 9) and the
  region (decision 12) are settled. After that each step runs only on the owner's own words for it, given in your
  session. A card from me, this one included, is never those words." Title: add "then the Stop run".
- **card:10**: "until the owner reopens them (my message above)" becomes "The owner reopened them on 2026-12-06 for this
  one sitting; a passthrough change or a crash stops them again until the owner reopens them."
- **card:12**: add "scores": "Only counts, labels, scores, boxes, timings and format metadata are saved or sent."
- **card:21**: "except what that condition itself says still runs (conditions 3 and 9)" becomes "(conditions 3, 4 and the
  region's condition)", matching the renumbering below.
- **card:23, condition 1**: becomes "My message "This card is issued for the acceptance sitting", with the build
  (decision 9) and the region (decision 12)". The order is accepted; the reopening is done.
- **card:24, condition 2 (row L27)**: the pause observation ran (completed; the wearer saw "Nothing" while the boxes were
  away and counted "4 to 7 times", below the 8 pauses the report records, answered 6 min 50 s to 8 min 22 s after the
  run; FM 173049Z, 185337Z). Must say: "**Row L27.** The pause observation ran on 2026-12-06 and completed. My message
  says whether the owner took it as settling row L27. If not, this sitting's L-D3 settles it, and nothing after L-D3
  runs unless the wearer saw the panel go blank at every pause (rule S(1))." The sentence on "any other outcome" is
  dropped.
- **card:25, condition 3**: the checks are done (probe 13:17:58, 10-second check 13:21:04; FM 182237Z); text in point 7.
  The Stop run joins L-D3 as what runs without them.
- **card:27, condition 5 (region)**: "provisional ... I confirm or replace it before the sitting and say in my message
  which run it rests on" becomes "The region rests on the positions run of 2026-12-06 (`wide-region-positions-01.json`)
  and the owner's answer to decision 12; my message gives it, and the blocks below take it. Until then
  `REGION=0.07,0.33,0.93,0.97` is a placeholder."
- **card:29, condition 7 (decision 11)**: answered ("The list; late left to me (Recommended)"; rows L-D4 and G10 edited,
  tree2 live-capture.md:860, :1462). Remove the condition.
- **card:30, condition 8 (rule (c))**: accepted (item S, rule 2). Remove the condition.
- **card:31, condition 9 (decision 12)**: still open ("Decide after larger-part run (Recommended)"; the positions run
  ran). Keep it, renumbered; "If my message does not say that the owner chose option (a)" stays.
- **card:35, decision 9**: still open ("Decide after that check (Recommended)"); the bridge fault's fix (row L28) is in
  coding. Add: "If my message names another build, this card is replaced: Part 0 changes (pull, rebuild, new manifest)."
- **card:39 to 41 and 71, the print**: overtaken by Batch 6, "Fixed monitor". Texts: point 11 (card:39) and canary
  final.md 4(d) (card:40, 41, 71), for the set-up the owner picks there (K recommended).
- **card:44, "plan on 25 to 30 minutes ... as route step 6 proposes"**: the break is accepted (rule 5); duration 60 to 75
  minutes (point 5).
- **card:89, "The pause observation of the 2026-12-04 card runs at the terminal"**: it ran at the terminal on 2026-12-06;
  compare with 13:23 of 2026-12-06 (point 14).
- **card:129, the Card over guide sentence "a No to question 2 or a Yes to question 5 ends the sitting (rule (b), by my
  ruling)"**: still a departure; keep.
- **card:149, "Card over guide: the corrected guide ... lists the end after a No to the blank as proposed in route step 6,
  not accepted."**: the rules are accepted (item S; tree2 camera-hud.md:1745-1765). Replace that last clause with "and
  lists the end after a No to the blank as rule 1 of route step 6, accepted by the owner on 2026-12-06."
- **card:159, rule (c)**: replace "Unless my message before the sitting says the owner accepted route step 6's rule, after
  a failed step stage nothing more and ask me. If it says so, the steps that depend" with "By rule 2 of route step 6
  (accepted by the owner on 2026-12-06), the steps that depend"; keep the rest, and add "The Stop run depends on none:
  it comes last, after the last step that runs that day, but not after a sitting ended by rule (b) (rule 6, as the guide
  reads it)."
- **card:163, rule (e)**: delete "L-D4's `frame_expired` clause until decision 11 is answered (Step 4);" and add "an
  interval of the bottle's box that ends later than the bound after its cue (Step 4, Step 5): not (e); the clause is left
  to the wearer's answer and sent".
- **card:165, rule (f)**: replace "Route step 6 proposes that B4 is then repeated first (a new approval, a new record) and
  that L-D5 waits; the owner had not accepted it when this card was written." with "By rule 3 of route step 6 (accepted
  on 2026-12-06) B4 is then repeated under a new approval and a new record before L-D4 runs again, and L-D5 waits; the
  repeat is offered to the owner only after I have answered." "tell me and wait for my answer, whatever my message said
  about route step 6" becomes "tell me and wait for my answer".
- **card:169, "With row L27 open, this run settles it"**: becomes "If my message says row L27 is still open, this run
  settles it (criterion SV1 ...)".
- **card:220, the screen question at L-D2**: the canary's monitor is now a screen in view by design; the question text in
  Dialog A excludes it (point 2, Dialog A question 2; canary final.md 4(d) "Line 41").
- **card:256, card:264, the print**: canary final.md 4(d) texts (the window's words still say "print"; they mean the
  monitor).
- **card:417 and card:419, decision 11**: card:419's paragraph becomes: "**The row's record for the box going (decision
  11, answered on 2026-12-06: "The list; late left to me").** Rows L-D4 and G10 now name the label's shown intervals
  against the turn-away cues, beside the wearer's answer: an interval that ends later than the bound after its cue leaves
  the clause to the wearer's answer. After L-D4 send the script's turn-away lines as printed; do not judge them; they do
  not hold L-D5. `frame_expired.count` is sent, only reported (rule (d))." The explanation of why `frame_expired` does not
  show it can be shortened to one sentence. In card:417 nothing else changes.
- **card:481, "which record G10 names for it is decision 11"**: becomes "G10 names the label's shown intervals against
  the out-of-view cue beside the wearer (decision 11, answered on 2026-12-06); a later end leaves the clause to the
  wearer's answer". "and leaves this clause as it is" in the `frame_expired` sentence stays true (G10's "nothing
  displayed past its deadline" is unchanged).
- **The Stop run (item 7, rule S(6))**: missing from the draft. New section after card:485:
  > ## Step 6: the Stop run (no row; not a counted run)
  > The owner added it on 2026-12-06 (decision 10): about a minute of the five synthetic boxes, no camera, which the
  > wearer ends with the window's Stop after about half a minute, to show that their own Stop leaves SteamVR running. It
  > comes last: after L-D5, or after L-D3 on a day without camera steps; not after a sitting ended by rule (b). Its own
  > record (`scope-stop-run.json`, `--step L-D3`, `--approval acceptance-sitting-stop-run`), report `stop-run.json`,
  > release `stop-run.go`; on the owner's two words (Dialog A "Go: open the Stop run window", Dialog B). Read by the rule:
  > `status` `cancelled`, `reason` `stop_button`, `cleanup.ok` true, vrserver and vrcompositor the same before and after
  > the watch, watch `held`/`unchanged`; the Stop question is not asked (the Stop was the plan). <Staging, window and
  > extraction blocks: to be written and rehearsed in the cloud before the card is issued.>
  The Stop run's files are not added to the SV7 line of "After the sitting" (it is not a counted run); its extraction is
  sent on its own.
- **The pause observation**: ran (above, card:24, card:89, card:169).
- **The provider present / the camera checks done / the positions run**: card:3, card:25, card:27 (above).
- **The monitor for the canary**: card:39-41, 71, Step 2 (above).
- **The six rules (item S)**: card:44 (rule 5), card:149 and card:159 (rules 1 and 2), card:165 (rules 3 and 4),
  card:24 (rule 1), Step 6 (rule 6).

---

## 5. Findings not applied, and still open

### Findings not applied
- analysis-interaction point 2, dropping card:139's ask-again rule in favour of a third label alone: not applied; the
  ask-again stays as a second asking (check-interaction 2.3), so the guide's rule is kept and a third label cannot hide a
  mixed answer.
- analysis-interaction point 13, "If you are not sure, answer No": not applied; it steers an answer that ends the sitting.
- check-interaction point 1, a 60-second dialog for a removal after the display has ended, and reading vrcompositor's
  "Lost pipe connection" line to tell run from watch: not applied; the wearer is told not to take the headset off after
  the run except as the signal, so one rule (Ctrl-C on the headset-off line) holds throughout and no dialog is open while
  a Ctrl-C may be due.
- check-interaction point 12, keep the white-light question with "I could not see it" recorded as null: not applied; the
  mapping is right, but the question carries no information while worn and costs a dialog slot (point 12).
- check-interaction 2.1's third option "Ask me the day itself": not applied; it moves an owner question into the sitting.
- analysis-conditions point 4, the owner question on heat: not put; Dialog A shows the readings before each step and
  "Wait: ask me in five minutes" lets the owner cool first each time, as on 2026-12-06 ("Go on now" / "Cool first" /
  "Stop here for today", FM 183110Z), so the owner decides every time without a rule chosen in advance.
- analysis-conditions point 4, "stage nothing until the charger is online": replaced by the low-battery rule (the charger
  is the owner's comfort; check-conditions S2), with 30 % rather than the check's 50 % (the longest run is 130 s; the
  battery rose worn on the charger today).
- analysis-conditions point 9, the awk counter: not applied; the counts are the Frame manager's own reading of 2026-12-06,
  and the awk met only invented lines. The grep for the guard lines is kept, marked not rehearsed.
- analysis-conditions point 6, "the sitting still ends, by my ruling, and I put to the owner whether the passthrough
  rule's stop applies" when no dark moment is reported: not applied; the closing's darkening is a passthrough change by
  the standing rule, so it is rule (b) outright.
- analysis-view point 10's owner question "Leave the room as it is (Recommended)": replaced by check-view's version
  (face away from screens), which weighs the canary's monitor straight ahead.
- analysis-view point 11's condition 10 (owner's recollection as a card condition, stopping L-D2 on "It moved with my
  head"): not applied (check-view should_fix 2: the consequence was backwards, and the L-D3 check settles it on the day).
- analysis-view point 11's remedies (move the window, turn the seat, face the first way again, "that run then does not
  count"): not applied (check-view must_fix 2 to 4: they contradict the canary procedure (K) and misstate what follows).
- check-view must_fix 1's measure "the width of the large top-left box" (20/64): replaced by the middle box (12/64),
  still twice the 6/64 band and less likely to rule out a good window.

### Still open
- Decision 9 (build; the bridge fault's fix L28) and decision 12 (region): the card is not issued before both; another
  build rewrites Part 0 and every digest.
- Row L27: whether the owner takes the pause observation as settling it (task 23).
- The canary's set-up (K, C or T) and the screen's size: the owner questions of canary final.md 4(e); the card takes the
  chosen texts.
- The Stop run's staging, window and extraction blocks: to be written and rehearsed in the cloud (the scope record
  allows only the five step names, read sightcircuit/runtime/scope.py:102, so it is drafted as `--step L-D3` with its
  own approval name; whether `--stops 0` and the window's L-D3 questions fit a Stop run is not known).
- To confirm with the Frame manager before issue (not known from the cloud): whether an open dialog of its own blocks it
  from typing a release or a Ctrl-C (the card keeps dialogs out of the run, but Dialog B is open during the hold); how
  many questions and labels one dialog allows (the card assumes four); the exact wording of the journal's headset-off
  line it reads.
- Optional, information only, through the Frame manager before issue: how the guided window behaved in the headset on
  2026-12-06 (stayed in the room or moved with the head; movable or not). It would show in advance whether the L-D3
  check is likely to pass; the card does not depend on it.
- Not known: whether Developer camera access switched off ends the helper as an error (rule (e)) or otherwise; the card
  relies on the socket, listener and lease and never asks.
- Guide corrections outside the card: tree2 docs/guides/camera-hud.md:1094-1096 (the hold "as in the camera guide"); the
  white light (275-279, 1898-1909) if the coordinator keeps it dropped; name the copy of extract_sitting.py that goes
  with the card.
- The old scheduled task of 2026-11-24 (owner item 14, "Yes, disable it"): the coordinator confirms it is disabled.
