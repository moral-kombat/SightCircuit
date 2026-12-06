# Decision 4, prepared (2026-12-06): how a hidden panel's last picture is taken out of view

For the coordinator. Preparation only: nothing here is decided, merged or assigned. It is used only if the pause
observation (row L27, step 2; approved 2026-12-04, not yet run) shows the boxes staying, fading or flickering in a
pause, which is route step 3's second branch in the section "Stable version 1" of docs/live-capture.md. The design
is the owner's decision (decision 4).

Sources, all in this directory: `map.md` (the facts, with file:line, the header's words and the evidence), three
designs each with a prototype patch built and tested on the fake runtime (`design-alpha.md`,
`design-transparent.md`, `design-free.md`), and two judges (`judge-safety.md`, `judge-proof.md`).

## What the study found

- Today a withdrawal (an expiry, a take-down, the keepalive's answer) is one `HideOverlay` call. Nothing changes
  the texture, the alpha or a flag. OpenVR's header promises nothing about when a hide reaches the display or what
  happens to a hidden overlay's last picture.
- Three designs were built and run on the fake runtime:
  - **Empty picture, then the same hide** (`design-transparent`): upload an all-zero picture with the call every
    frame already makes, wait a moment, then hide exactly as today. Keeps the runtime's own "hidden" answer, every
    fail-closed check and the paced retirement. Prototype: 276 lines, 8 new tests pass.
  - **Alpha to zero, then the same hide** (`design-alpha`): the smallest change, but a kind of call the headset has
    never been sent during a run, and nothing on record suggests the headset honours it where it ignores a hide.
  - **Never hide during a run, upload an empty picture instead** (`design-free`): fewest visibility changes, but it
    gives up the runtime's confirmation, leaves the panel switched on through pauses, and its prototype has a
    confirmed fault (a late picture can stay in view past its deadline with a clean report).
- Both judges recommend the empty picture before the same hide. Scores (safety / proof): transparent 7 / 7,
  alpha 5 / 5, free 4 / 6.
- **The observation's answers decide between them** (judge-proof). The card's question 4 asks which number stood
  still:
  - the last frame's number (0034 ... 0134): the last picture before a hide is what stays: the empty picture
    applies, with "never hide" in reserve;
  - one lower: the display lags one upload, so neither upload design works as built: put the decision again
    (alpha is then the only one not refuted, or an empty picture sent twice);
  - only the first pause stays (the static picture): the empty picture;
  - flicker: prefer "never hide";
  - every pause clears: no change, L27 closes;
  - unclear: choose nothing yet.
- Not explained: in E109 the wearer said the box "Went away and came back" after hides alone (with a texture clear
  650 to 670 ms after each take-down), against E110's "Never went blank". Perhaps the fault follows a static
  picture; the observation's first pause tests that.
- Open parameter: the wait between the empty picture and the hide, 50 ms (judge-safety) or 100 ms (judge-proof;
  the hide then comes about 113 ms after the deadline on E110's figures, inside the 250 ms). No evidence entry
  records how long a picture upload takes on the Frame.
- A constraint for a combined run: L-D3's record bound is 120 s and G9 needs 375 updates (75 s), which leaves 45 s
  for pauses: eight 10-second pauses do not fit; four 10-second or eight 5-second pauses do.

## The questions for the owner (asked one at a time, only if the observation calls for them)

1. **How should the bridge take the boxes away?**
   - "An empty picture, then hide as today (Recommended)": one native change (one to two coder days and review
     rounds), a pull and rebuild on the headset, a new record, one headset run. It adds one picture upload before
     each withdrawal, the kind of call the bridge already makes five times a second. Not proven: that the headset
     draws the empty picture before the hide takes hold; which of the two removed the boxes; the cause of the crash
     of 28 November.
   - "Never hide during a run; send only empty pictures": two to three coder days and the largest review. The
     headset's own "hidden" answer is lost during runs and the panel stays switched on through pauses. Best founded
     if you read the last number standing still.
   - "Make the panel fully see-through, then hide as today": the smallest change, but nothing on record shows the
     headset honours it during a run, so it is the most likely to need a second change.
2. **Where is row G9's quarter of a second counted from?** (Under the empty picture the hide comes about a tenth of
   a second after the deadline, so today's clause "the hide called within one 20 ms check" would fail at every
   stop.)
   - "From the deadline as now; the withdrawal must begin within one check, and the hide's return and the headset's
     'hidden' answer must each come within 250 ms (Recommended)": a reviewed edit of rows G9 and L-D3, changing only
     the start clause.
   - "Keep the rows word for word": nothing to restate, but the change then fails G9 on paper at every stop,
     whatever you see.
3. **May the first counted synthetic run on the changed build be both the change's check and G9's run?** The two
   judges differ, so both cases are put:
   - "No: the eight-pause run again on the changed build first, then the counted run (safer)": one more run and
     record, about two and a half minutes; a failure does not also spend G9's counted run, and eight long pauses
     are stronger evidence than a combined run's shorter ones.
   - "Yes, one run for both (quicker)": saves one run; needs the rows restated first, a run shaped to fit both
     (four 10-second or eight 5-second pauses), the pause call-outs and two more questions; one failure spends
     both.
4. **Should the empty picture also be sent when camera boxes are taken down** (not only when a picture runs out)?
   - "Yes, both (Recommended)": otherwise a vanished object's boxes could stay in view if the hide alone fails;
     about a quarter more uploads in a camera run.
   - "Only when a picture runs out": no added uploads at take-downs; taken-down boxes are then first checked in the
     first camera run.

## The coder's brief (only after the owner's answers)

One pull request from `design-transparent/prototype.patch` with the grafts both judges list:

- **Bridge:** the settle constant beside the retirement's settles (not in the contract, so no digest moves); the
  layout's size handed in from `main` (the prototype reads it in the rendering unit, which a source test forbids);
  `upload()` clears the blank flag; `withdraw()` uploads the empty picture, waits (ending early only on
  `VREvent_ImageFailed`, which then hides at once), then makes today's hide unchanged; a take-down with a picture
  up does the same; a refused empty picture still hides, writes its line and ends the run; new report fields; the
  stale comments fixed (`overlay_bridge.hpp:178-181`, `overlay_bridge_sensing.cpp:260` and `:291-292`,
  `overlay_frame.hpp:59-61`).
- **Fake runtime:** a zero flag per upload (no pixels kept), `ImageLoaded` after a set delay, `ImageFailed` on
  request, and a "kept picture" mode that logs which upload a hidden overlay would still show (a model of the
  suspected fault, said to be a guess).
- **Tests:** the prototype's 8; a late upload in a pause is never left visible; `ImageFailed` during the wait; an
  empty picture hung past the stall watchdog; the 512 by 512 panel; every end (stop, end of input, each signal, an
  error) still retires paced, call for call; nothing uploaded after the retirement began; under the kept-picture
  mode the kept upload in every pause is the empty one; the pins that count every upload as a frame rewritten.
- **Python and documents:** the expiry fields, the stops' reading (the start timed from the empty picture's call,
  the 250 ms end on the hide's return and the first hidden answer), the camera stage's reading, the report
  template, the reference pages, the guide, the card, and the work-order row as it will read once merged. Rows G9,
  L-D3 and L27 are not edited by the coder.
- **Must not change:** the paced retirement; no clear, alpha, colour, flag, transform or width call during a run; no
  new OpenVR call name; the protocol and the client's packets; the 250 ms settle; the fatal rules for a refused or
  unconfirmed hide; the digests; the notices; the watchdogs; every gate closed; no pixels anywhere.
- **The pull request states as unproven:** whether the empty picture is drawn before the hide on the Frame and how
  soon; whether the wait is long enough; the Frame's upload time; whether `ImageLoaded` is sent there; E109's cause
  and whether uploads near a hide or the end touch it; the upload rate in a camera run; what becomes of a killed
  bridge's panel; that the fake runtime displays nothing.

## Side findings

- On the unmodified bridge, with the fake runtime's 10 ms hide lag, a take-down followed by a frame and a show
  request ends `cleanup_failure`, `retirement_hide_unconfirmed` (reproduced 3 of 3). Under its own investigation
  (`scratchpad/rhu/`), because the Frame's hide did take effect about 10 ms late in E110 and the camera steps take
  boxes down and bring them back.
- Several native comments are stale (they still say a withdrawal clears the texture, or that the poll is 2 ms).
- E109's and E110's entries give different spacings between a take-down and its expiry line ("about a second"
  against "650 to 670 ms") and do not reconcile them.
