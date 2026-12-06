# Questions for the owner, batch 7 (drafted 2026-12-06 about 19:58 UTC; not yet asked)

Ask by dialog (AskUserQuestion), not while a result needs prompt action. After the answers: record them word for
word in `owner-answers-2026-12-06.md` (Batch 7), scope rows by a docs-only change, then the work-order change.

## Q1. Build (decision 9). Header "Build"

Which build should the acceptance sitting run on? A check in the cloud found a real flaw in the program that draws
the panel: if the panel is told to come back within a few thousandths of a second of being told to go away, and the
headset never confirms the cancelled "go away", the program loses track and at the end cannot confirm that the panel
was taken down. The panel is still removed, but the run counts as failed. This was shown on a test stand-in only,
never on the headset. The first three steps cannot meet it; the two camera-box steps can, rarely as far as measured.
A fix is written and under review.

1. "Fix first, one rebuild (Recommended)": I finish and review the fix in the cloud, about a day. Then one short
   sitting with nothing displayed: update and rebuild on the headset, then the two camera checks again. The
   acceptance sitting runs wholly on that build.
2. "Stay on today's build": No rebuild, so the sitting could come a little sooner. If a camera-box step then fails
   this way, the fix and rebuild follow anyway, and by the one-build rule all five steps are repeated on the new
   build.

Basis: `rhu/judge-refute.md`, `rhu/judge-fix.md` (card branch `studies/bridge-overtaken-hide/`). Fix: row L28,
workflow w3uaftlo9. If "fix first": the helper's notice sentence must be corrected in the same build, its wording
put to the owner first (batch 8), and the canary window's words may then say "monitor".

## Q2. Region (decision 12). Header "Region"

Which part of the camera picture should the camera steps of the acceptance sitting look through? Today's run
through the drafted part found the bottle at four of five places, close to the part's edges. A computer model of the
alignment step says it fails most often when its top or bottom box falls outside the part; the same width with the
picture's full height passed in more cases in every setting tried. Full height is untried on the headset, and
today's numbers hint that the detector gets less sure as the part gets taller. If the alignment step fails, the
camera-box steps stop for that day. In every case I add one instruction: in the 60-second run, hold the bottle
where the alignment step's boxes were.

1. "Test full height first (Recommended)": One more 30-second camera run through the full-height part, nothing
   shown, in a short sitting before the acceptance sitting (the rebuild sitting, if you choose it). Full height is
   used if the bottle is found there as well as today; otherwise the drafted part.
2. "Full height now": No extra run. I change the part in four card steps and rehearse them in the cloud. Untried on
   the headset until the sitting itself.
3. "Keep the drafted part": As rehearsed and as tried today. The model says the alignment step fails more often
   with it if your panel sits high or large in the camera's view.

Basis: `region/synthesis.md`, `region/judge-refute.md`, `region/b4sim/b4-simulation.md`, `verify.md`,
`decision-12-brief.md`. Drafted part A = 0.07,0.33,0.93,0.97; full height T = 0.00,0.33,1.00,0.97; both rotation
90, decision 12 option (a). Device hint against T: confidence median 0.995 through the square part (E113) against
0.883 at the centre through A, minimum 0.503 at a 0.5 threshold (E114). The coordinator's own weighing: the model
ignores how detection changes with the stretch, so a device test is worth its ten minutes.

## Q3. Row L27. Header "Row L27"

How should today's pause run be read for row L27, which asks that you see the panel blank in every pause? The
software confirmed all eight pauses. Asked seven to eight minutes later, you said the boxes went away, that you saw
nothing while they were away and that no number stood still; for how often they disappeared you picked "4 to 7
times", not eight. So no box was reported staying, but the count does not show that you saw every pause clear.

1. "Unclear; next sitting settles (Recommended)": The row stays open. The acceptance sitting's first step
   (synthetic boxes, three pauses) asks you right afterwards whether the panel went blank in each pause, and you
   are told the number beforehand. Yes closes the row; No ends the sitting before any camera step. No extra run.
2. "Every pause was clear": You tell me now that every pause you saw was blank and you only lost count. The row
   closes on today's record and the bridge is not changed for this.
3. "Unclear; repeat the run": The 110-second run with eight pauses again before the acceptance sitting, with the
   questions asked at once. About 12 minutes of headset time.

Basis: E112 (its "coordinator's reading"), route step 3's cases.

## Q4. Bottle (a fact). Header "Bottle"

Which bottle will you hold at the acceptance sitting? The alignment step asks you to hold it so that it fills a box
from top to bottom, and the detector finds a wider bottle more easily; the card asks for one about 7 cm wide and
22 cm tall. Today's bottle looked slimmer than that to the detector. If you can measure it, please type its height
and width in centimetres under "Other".

1. "Today's bottle": The brown bottle the detector found today. I plan with a slim bottle.
2. "A wider bottle": About 7 cm wide and 22 cm tall, or close to it. Easier for the detector, but not yet tried on
   the headset; a test run before the sitting would use it.
3. "Tell you later": Before the card is sent. Until then I plan for both.

# Batch 8 (the canary's monitor, and screens at the camera-box steps). Drafted 2026-12-06 about 20:25 UTC

Sources: `canary/final.md` (section 4(e) and section 0.6), `accard4/operator-points.md` ("Questions for the owner").

## Q5. Hide monitor. Header "Hide monitor"

For the canary in the acceptance sitting, the monitor with the horses must give the cameras nothing to see for the
first 14 seconds, then show the picture straight ahead of you until the camera part ends. During the run you cannot
see the middle of the monitor, because the headset's own picture of horses covers the middle of your view. How
should the monitor be kept from showing the picture until the window's cue?

1. "Black until you press (Recommended)": The monitor shows a page I give you: black until you press a key. At the
   cue you press the right-arrow key (or a presenter's "next") three times, so your head does not move; when the
   camera part ends you press the left-arrow key ten times and it is black again, as before the run. One stray
   press and one lost press are allowed for.
2. "Covered until you uncover it": The monitor shows the horses behind a stiff board larger than the screen; at the
   cue you pull the board away. Nothing to press, but after the run the monitor still shows the horses, which you
   may see as a change when the window asks whether the view is the same as before.
3. "Beside you until you turn": The monitor shows the horses at your side, out of the cameras' view. At the cue you
   turn on your chair to face it, and turn back when the camera part ends. You aim at a monitor whose middle you
   cannot see, and a fast turn can look like a passthrough change.

(In every case: if the monitor lighting up changes the passthrough's brightness and you see that, it counts as a
passthrough change, as the rule says. Not softened.)

## Q6. Check first. Header "Check first"

A cloud test suggests the detector finds the horses only when the picture fills well over half of the part of the
camera picture it looks at. So how near you sit to the monitor matters, and none of this has been tried on the
headset. Do you want one short camera check before the acceptance sitting, with nothing shown in the headset? You
would sit at the monitor as planned and show the horses at the screen's cue for about 10 seconds, so that we learn
whether the camera finds them from where you sit.

1. "Yes, check first (Recommended)": About 30 seconds of camera, on your word at the time, in the short sitting
   before the acceptance sitting. Only counts and labels are kept. If the horses are not found, the distance or the
   screen is changed beforehand instead of losing the camera steps that day.
2. "No, go straight to the sitting": No extra run. If the canary does not find the horses that day, the alignment
   and camera-box steps do not follow that day, and a repeat needs a new approval.

## Q7. Screen (a fact). Header "Screen"

Which screen will show the horses? By the cloud test the picture should be about as wide in your view as the
headset's own picture, so with a desk monitor you would sit much nearer than usual, and nothing nearer than about
half a metre has been tried with the headset's camera (the short check would show it). If you know the size in
inches or the screen's width in centimetres, please type it under "Other".

1. "Desk monitor up to 24 inch": Your eyes would be about 30 to 40 cm from the screen.
2. "27-inch monitor": Your eyes would be about 33 to 46 cm from the screen.
3. "32-inch or larger monitor": About 50 to 55 cm from a 32-inch; farther for larger ones.
4. "A television": About 0.65 to 0.9 times the picture's width away, for example 55 to 75 cm from a 43-inch.

## Q8. Screens at the camera-box steps. Header "Screens in view"

In the first camera boxes and the 60-second run, the headset draws a named box around everything the camera
recognises, not only the bottle. Today it also recognised a screen somewhere in your room ("tvmonitor") and, most
likely, your own hand or arm ("person"). A switched-off screen is usually still recognised (in a cloud test with
pictures, not on the headset). The canary's monitor will stand straight ahead of your chair. You will be told that
only the box named "bottle" counts for every question. What should be done about screens for those two steps?

1. "Face away from screens (Recommended)": Nothing is moved. In the break after the alignment step you turn the
   chair, or stand, so that you see no screen during those two steps, for example with your back to the canary's
   monitor. Fewer extra boxes near the bottle.
2. "Leave everything as it is": You stay in the canary's seat. A box named "tvmonitor" will likely sit behind the
   bottle through the minute; you answer about the box named "bottle" only.
3. "Move every screen away": Before those two steps you turn away or move every screen the cameras could see. The
   fewest extra boxes, the most rearranging, and it does nothing about the box around your hand.

# Batch 9 (how the sitting is run). Drafted 2026-12-06 about 20:25 UTC

## Q9. Your word. Header "Your word"

In the acceptance sitting the Frame manager will ask for each of your go-aheads, and for your answers, as choices
you click in its dialog, as it did on 6 December: one to open a step's window ("Go: open the L-D3 window"), one to
let you start it ("Ready, release Start"), and its questions after each step. You can always type something
instead. What should count as your word?

1. "Click or typed words (Recommended)": As on 6 December. The choice you click is your word, written down exactly
   with its time and the other choices offered; a typed answer that plainly says the same counts too. Nothing opens
   or starts without one of them.
2. "Typed go-aheads only": You type the two go-aheads of each step yourself. Your answers to questions may still be
   clicks. Slower with the headset on, and the second go-ahead counts against the window's ten minutes.
3. "Clicks only": Only a clicked choice is your word. A typed message is not; the Frame manager then asks again
   with the choices before anything happens.

## Q10. Arcturus app between steps. Header "Arcturus app"

During the acceptance sitting you might want to open the Arcturus app between two steps, as you did twice today.
Each time the view went dark for a moment when it closed, and the first time the app replaced its camera service.
Opening or closing it during a run or the half minute after it ends the sitting in any case. If you open it between
steps and its camera service is unchanged afterwards, what should happen?

1. "Go on after five minutes (Recommended)": As today before the camera checks: the Frame manager records what
   changed, I answer, and the next step waits at least five minutes after the app closed and until you say the view
   looks normal. Each step still runs only on your word.
2. "No more camera steps": The steps without a camera that are still due (the synthetic boxes, the Stop run) may go
   on; the camera steps move to a later sitting, which I ask you for again.
3. "End the sitting": Nothing more runs that day; I come back to you.

## Only if a rebuild is chosen in Q1

### Q11. The helper's notice. Header "Notice"

The camera helper's on-screen notices end with "this helper writes no file". That is not exact: before its notice
it creates one empty lock file, so that two helpers cannot run at once; the file holds no camera data. You decided
on 6 December that the sentence is corrected at the next rebuild, with the wording put to you first. Which sentence
should the notices carry in the new build?

1. "Names the lock file (Recommended)": "this helper writes no file except one empty lock file". Short and exact;
   the guide says where the file lies and that it stays empty.
2. "Says why as well": "this helper writes no file except one empty lock file, which keeps two helpers from running
   at once and holds no camera data". Longer on screen, nothing left to look up.
3. "Says what is not saved": "this helper saves no camera data; it creates one empty lock file". Turns the sentence
   around; "writes no file" no longer appears.

(The four places: the usage line, the hello notice, the probe notice, the export notice's "This helper saves nothing
and writes no file". The reference page's two sentences and the guide follow in the same change.)

### Q12. The canary's words in the window. Header "Window words"

The window's texts for the canary speak of a print: "Do not hold up the print yet", "Now hold the printed picture in
front of you...", and afterwards the question "Did you hold the printed picture up when the screen asked?". With the
monitor you will press a key instead. If the headset is rebuilt anyway, should these texts say what you really do?

1. "Yes, neutral words (Recommended)": The texts speak of "the real copy of the picture" shown to the cameras, for
   example "Now show the cameras the real copy of the picture, straight ahead of you, and keep it there", and the
   question becomes "Did you show the real copy when the screen asked?". The report's field names stay. Reviewed
   and tested like any change; one more thing in the build.
2. "No, keep the built words": Nothing changes in the program. The card tells you beforehand that "hold up the
   printed picture" means pressing the key three times, and how the question is answered.

## Q13 (a fact, for batch 8 or 9). The window in the headset. Header "Window"

During today's positions run, the window with the instructions and the Start button showed in your headset. How did
you see it? I ask because at the canary the headset's own picture covers the middle of your view, and the cue to
show the monitor's picture must stay readable beside it. (The Frame manager's notes do not say; it started the
window and did not place it.)

1. "Fixed in the room": Like a screen standing in one place; when you turned your head it stayed where it was.
2. "Moved with my head": It stayed in front of your eyes wherever you looked.
3. "I could move it": You placed or resized it yourself with the controller.
4. "I don't remember": Then the card has you check, before the canary's Start, that you can read the window beside
   the picture.

## Notes for the card's revision from the Frame manager's answers of 20:20 UTC (fm-all/20261206T202056Z-32339.md)

- A dialog of the Frame manager blocks it entirely (no release file, no Ctrl-C, no messages) until answered; the
  owner typing any chat message closes it. Rule for the card: no dialog open while a window can be running.
- Its wait between a release and the window's Close is look-only and returns within about a second of the window's
  exit line, of a chat message from the owner that is not a bare call-out word, or of the standby line.
- Dialogs: at most four questions, two to four labels each, "Other" always there; a label can carry a description and
  about 30 lines shown beside it. A time is logged after every dialog.
- The headset coming off: `HMD off, stopping eye tracking` (identifier eyetracking), then 4.75 to 5.00 s later
  `entering standby` (vrserver) and `[UserPresence] Received onEnterStandby` (XRService). Of twelve `HMD off` lines
  on 2026-12-06 four were followed by `HMD on` with no standby (each within about a minute of the headset going on,
  none in a run or watch). The card's signal is the standby stage, not `HMD off` (told to the Frame manager 20:21
  UTC); this overrides the operator-points synthesis, which named the headset-off line.
- The guided window of the positions run: listed on the desktop as "SightCircuit camera guide", 1920 by 1080 at
  0,0, six seconds after the command. How it appeared in the headset is not known (Q13).

## Notes for the card's revision from the monitor page's test (canary/page/, 2026-12-06 20:26 UTC)

- The page for "black until you press": `canary/page/canary-monitor.html`, 196,450 bytes, SHA-256
  3ef54b4f3ae1dea3e17d298664189c98da8dd9222d6f18a39a07466d6df3ffa8; the embedded picture's bytes hash to the pinned
  c8f0a677...dcb4. Sent to the owner with `owner-note.md` at 20:27 UTC. 66 of 66 own tests, the attacker's findings
  applied (black stays black under a light contrast theme; texts corrected). Not tested: real full screen and a real
  Escape, a real presenter, Firefox and Safari, a granted wake lock.
- Changes this makes to procedure K in `canary/final.md` (to carry into the guide and the card): K2's hand-made
  slide show is replaced by the page (ten screens, the same counts); K3: a keyboard if no presenter is at hand (right
  arrow next, left arrow previous), a mouse cannot be used with the page, and a presenter's start/stop,
  blank-screen or laser button is covered with tape; K4's dry run also checks that the page is still full screen
  after the presses (browser frame and taskbar hidden); P1's checksum of the picture file is replaced by the page's
  own check (green box "Picture checked") and by the page file's SHA-256 above, which the card names.
