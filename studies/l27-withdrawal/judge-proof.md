# Row L27 step (3): judging the three designs for proof and the shortest route (key judge-proof)

Written 2026-12-06. A design study for the owner's decision 4 ("Stable version 1", docs/live-capture.md:364-368).
It decides nothing. Nothing ran on a headset. I wrote none of the designs.

Paths. S = `/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad`.
T = `S/l27w/tree` (main c4cd8ab, read only). My copies: `S/l27w/judge-proof/{alpha,transparent,free}` (T with
each design's `prototype.patch` applied and the bridge rebuilt). File:line is in T unless marked.

Tags: **[ran]** I ran it here, on the fake runtime; **[read]** I read it in the code or a document;
**[header]** quoted from `T/.cache/openvr/headers/openvr.h`; **[E1xx]** an evidence entry (the headset);
**[inference]** my reading, stated by no source.

---

## 0. The answer in brief

- No design can be shown to work in the cloud. Every one rests on a guess about the Frame's runtime. Proof needs
  two runs on the headset: the approved pause observation ("before", unchanged bridge) and one run on the changed
  bridge ("after").
- The observation run itself can tell the designs' premises apart, if the wearer reads the number that stands
  still in a pause. That is question 4 of the card. Section 3 says which answer points where.
- My recommendation, under this lens: **"blank, then the same hide" (design-transparent)**, with three grafts:
  a longer wait before the hide (100 ms, not 50 ms), a test model in the fake runtime of the stale-picture fault,
  and design-free's "no hide during a run" held ready as the second change if the first fails.
- It keeps the runtime's own "not visible" answer and every clause of row G9 except one: where the withdrawal's
  start is timed. That one clause must be restated before the run. The first L-D3 on the changed build can be both
  the change's check and G9's run, on four conditions (section 4).

---

## 1. Checking the designs' key claims

### 1.1 What I ran

| What | Result |
| --- | --- |
| Applied each `prototype.patch` to a fresh copy of T, `bash scripts/build_overlay_bridge.sh` | all three applied cleanly; all three built (exit 0) [ran] |
| `python -m unittest tests.test_alpha_withdrawal` in my alpha copy | 6 tests OK, 7.5 s [ran] |
| `python -m unittest tests.test_blank_withdrawal` in my transparent copy | 8 tests OK, 10.1 s [ran] |
| design-free's `blank_calls.py` against my free copy, scenarios `normal`, `refused`, `sigterm` | all exit 0. `normal`: no `HideOverlay` between the first show and the retirement; blanks at 305, 1702.6 and 2353.8 ms; `frame_expired` with `withdrawn_by: transparent_upload`, `blank_ok` true, blank returned 5.1 ms after the deadline; final `cleanup_ok` true, retirement hide confirmed [ran]. Output: `S/l27w/judge-proof/free-*.out` |

I did not re-run the existing test modules against the prototypes. The designers' counts of failing pinned
assertions (alpha 15, transparent about 32, free about 28) are read from their files, not checked.
I did not run `tests/test_frame_claude_install.py` in any form.

### 1.2 Claims I checked and found right

- Today's withdrawal makes one `HideOverlay` and no texture, alpha or flag call (rendering.cpp:107-130; the
  comment at :123-125 says the clear was removed) [read].
- The placement sets the alpha once at connect (rendering.cpp:78) and nowhere else [read]. So no Frame run has
  changed the alpha during a run, as design-alpha says.
- G9 and L-D3 both say the hide is "called within one 20 ms poll of the deadline" (live-capture.md:1305, :703),
  and the report judges it that way (`HIDE_CALLED_WITHIN_MS = POLL_MS`, synthetic_rows.py:62) [read].
- The header is silent on what a hide does to the display. It says only: "Hides the VR overlay." and that
  `VREvent_OverlayHidden` "Indicates that an overlay is no longer visible to someone and doesn't need to render
  frames" (openvr.h:921) [header]. For the alpha: "Sets the alpha of the overlay quad. Use 1.0 for 100 percent
  opacity to 0.0 for 0 percent opacity." [header]. For the upload event: `VREvent_ImageLoaded` is "Sent to overlays
  when a SetOverlayRaw or SetOverlayFromFile call finishes loading" (openvr.h:929) [header]. None of these gives a
  time or a display promise. All three designs say so correctly.
- The client sends a show only right after a frame, and its keepalive repeats the request in force
  (observed_frames.py:671-686) [read]. So design-transparent's "a show with no new frame after a take-down" and
  design-free's "the hide, the frame, then the show" (observed_frames.py:648-650) are right about today's client.
- The manifest pins the bridge and every `sightcircuit` module, so any of the three needs a new commit, a pull, a
  rebuild of the bridge only (no helper or watcher rebuild), a new manifest and a new one-run record [read, as the
  designs and the map say].

### 1.3 Errors and overstatements

**design-alpha**
1. "Read literally, the row can still pass." Mostly right, but not certain. Today the deadline is noticed at most
   one 20 ms poll late (E110: 12.61 ms). Alpha adds two calls before the hide. Their time on the Frame is not known.
   A notice late in the poll plus slow calls could push the hide past 20 ms. Small risk, but not zero.
2. Its case against the transparent picture says it brings back "a texture call during a run, which L23 removed".
   L23 removed the *clear* at an expiry (rendering.cpp:123-125). `SetOverlayRaw` is made on every frame
   (rendering.cpp:94-97). The framing overstates the cost.
3. It adds a new OpenVR call name (`GetOverlayAlpha`); the call-set test fails on it (its own section 11). The
   read-back proves nothing about the display (its own section 4). It should be dropped.

**design-transparent**
1. "This is true of any design that puts any call before the hide, because the notice alone can take 20 ms."
   Overstated. What breaks the 20 ms clause is the design's own 50 ms wait, not the extra call. A call of
   microseconds would leave the hide within the poll in nearly every case (see alpha, item 1).
2. The 50 ms wait is called "about four frames at 90 Hz". The Frame's refresh rate and upload-to-display time
   are in no evidence entry. The number is a guess, as the design says elsewhere.
3. The prototype reads the layout inside the rendering unit, which a source test forbids; the design says so.
   Not an error of the design, a gap of the prototype.

**design-free**
1. "The L-D3 run takes the eight-pause shape." Not possible with ten-second pauses. L-D3's record bounds a run at
   120 s (scope.py:102). G9 asks for at least 375 updates, which is 75 s at 5 Hz (live-capture.md:1305;
   synthetic_rows.py:113). That leaves 45 s for stops. Eight ten-second pauses take 80 s. Eight pauses fit only if
   each is at most about 5.6 s (`MIN_STOP_SECONDS` is 2.0, synthetic_rows.py:57). Four ten-second pauses fit
   (120 s, 400 updates).
2. Its section 10 says design B "keeps ... G9's wording as it stands". Wrong: design-transparent's 50 ms wait
   breaks G9's 20 ms start clause, as that design itself says.
3. "The only candidate built entirely from behaviour already seen on the Frame." Half right. An upload replacing
   the picture at 5 Hz is seen (E110 counter advanced). An upload followed by ten seconds of nothing staying in
   view is not shown by any entry; the design itself says so in section 10. The observation run can show it
   (section 3 below).
4. The prototype lacks the end blank and reports the held frame as `visible: false`; the design says so.

**All three**
- None weighs E109's own answer. In E109 a take-down was a hide alone; a clear came only at the six expiries,
  about a second later (e109.md:38). The wearer said, of the bottle being lost: "Went away and came back"
  (e109.md:49). In E110, a hide alone, after a picture that had not changed for 13 s: "Never went blank". So the
  evidence on "the hide does not clear" is mixed. One possible reading: the fault shows after a static picture,
  not after one that changes at 5 Hz [inference]. The observation run tests this: its first pause follows a static
  picture, pauses 2 to 8 follow a changing counter (card, "What the run does").
- design-alpha's side finding (on the unmodified bridge, the fake's 10 ms hide lag plus a take-down, a frame and a
  show ends `retirement_hide_unconfirmed`) I read and did not re-run. It is outside this decision, but a camera run
  makes that sequence often. It needs its own look before L-D4.
- Side note: `git status` in T shows `D tests/test_blank_withdrawal.py` (a file in T's index, not at HEAD). I saw
  it too. I did not touch T. Someone should check T's index before the next agent copies it.

---

## 2. Scores under this lens (proof and the shortest route)

The lens asks: fewest headset runs, least restating of the owner's rows, honest cloud tests, smallest review,
least chance of a second change.

| | alpha | transparent | free |
| --- | --- | --- | --- |
| G9 restated? | probably not (item 1.3 alpha-1) | one clause (where the start is timed) | yes, two clauses; the runtime's "not visible" answer is lost |
| Runtime confirmation kept | yes | yes | no |
| Premise tested by the observation run | no | partly (the last picture before a hide is what stays) | yes (an upload with nothing after it, on a shown overlay) |
| New call kinds during a run | `SetOverlayAlpha` changes, `GetOverlayAlpha` | none | none |
| Compositor asks vs today | +alpha pairs at each show/hide change | +1 upload ~50-100 ms before each withdrawal hide | +1 upload per withdrawal, minus all mid-run hides and shows |
| Bridge size (designers' figures) | ~120 lines | ~80 lines | ~200 lines, plus a held frame |
| Pinned tests changed | ~15 | ~30 | ~28 (about 20 methods) |
| Chance of a second change | highest | middle | lowest, if the observation shows its premise |

**design-alpha: 5 / 10.**
For: the smallest review. G9 can probably stay as written. The hide and the runtime's answer stay. The end is
unchanged in the normal case.
Against: its premise is the least tested. Nothing on the Frame has ever changed the alpha after connect, and the
observation run cannot test it either: the unchanged bridge never touches the alpha. If the boxes stay in the
observation, the alpha is a fresh guess, on the same silent header. If it fails, the second change starts from
nothing. The read-back call adds a call kind and proves nothing. Tens of new calls per camera run, on a
compositor whose crash is unexplained.

**design-transparent: 7 / 10.**
For: it uses only the call every frame makes. It keeps the hide, the runtime's confirmation, the 250 ms bound and
"the runtime reporting the panel not visible". The restatement is one clause. Its prototype is the most finished
and its eight tests pass here [ran]. If the observation shows the stuck number equals the last frame's, the
design's core idea (the last picture before the hide is what stays, so make that picture empty) matches what was
seen.
Against: the wait is a guess. If the blank is not drawn before the hide takes hold, nothing changes for the
wearer. It moves an upload close to each hide and to the end (E109's neighbourhood). It changes the bridge's answer
to a show after a take-down. The device check cannot tell whether the blank or the hide removed the picture; only
the comparison with the observation run can.

**design-free: 6 / 10.**
For: its mechanism is the one the observation run tests most directly. If the wearer reads the last frame's number
standing still, that shows an upload, followed by nothing, stays in view on a shown overlay. A blank on a shown
overlay is the same case. So its chance of working is the best founded. It asks the compositor for the fewest
visibility changes. One run attributes the effect cleanly, since nothing else happens in a pause.
Against: the largest review (about 200 lines, a held frame, new keepalive behaviour). G9 loses a clause the owner
wrote ("the runtime reporting the panel not visible"); that is a weakening of G9's evidence, not only a rewording,
and the owner would have to accept it. The overlay stays shown through every pause, which matters if the bridge
is killed there (whether SteamVR removes a killed bridge's panel is not shown, live-capture.md:666). Its combined
run as written does not fit the record's bound (item 1.3 free-1).

---

## 3. Recommendation, and the observation that decides it

### 3.1 The choice can be narrowed now, but the observation decides

The observation run is the "before". What the wearer reports tells which premise holds. Card question 4 asks:
"If a number stood still, which number was it, and in how many pauses?" The card predicts `0034`, `0051`, ...,
`0134`: the last frame's number (card, "What the run does").

| What the observation shows | What it means [inference] | Design |
| --- | --- | --- |
| Every pause clears | the hide works | none; L27 closes, decision 4 is moot |
| Boxes stay, the number read is the card's (the last frame's) | the last picture drawn before a hide stays after it; an upload with nothing after it is drawn | **transparent**, with the 100 ms wait. Free in reserve |
| Boxes stay, the number read is one lower | the display lags one upload; a single blank would not be drawn before nothing follows | neither upload design as built. Put the decision again: alpha is the only one this does not refute, or a blank sent twice |
| Only the first pause stays (the static picture), pauses 2 to 8 clear | the fault follows a static picture | transparent (a content change before the hide); the run must be read with this in mind |
| Faint, some boxes, or flicker | the hidden overlay is drawn part of the time | transparent or free; free avoids the hide entirely, so prefer free if flicker is reported |
| Boxes fade slowly over the pause | the hide works, late | transparent (the blank acts before the hide); also ask the owner whether "within about 1 s" was met |
| Answers unclear or not read | nothing is known | choose no design yet; any changed build needs its own eight-pause check before L-D3 |

### 3.2 Recommended: design-transparent, with grafts

- **Wait 100 ms, not 50 ms, between the blank's call and the hide** (graft, my change). On E110's figures the hide
  is then called about 113 ms after the deadline and confirmed about 123 ms after it, still about 127 ms inside
  250 ms. More time for the blank to be drawn is the cheapest way to lower the chance of a second change. Still a
  guess; the report records the blank's own duration and any `ImageLoaded` time.
- **From design-free:** keep its "no hide during a run" ready as the second change, if blank-then-hide fails while
  the observation showed uploads are drawn. Its prototype exists. Take its "image loaded is recorded, never
  required" rule (transparent has it too). Take its extra wearer question about a flash, dark or grey panel.
- **From design-alpha:** its content-aware test rule (a "picture spell" in `assert_nothing_shown_past_its_deadline`,
  test_camera_hud_stage.py:1757-1787), rewritten for uploads: a spell is visible with a non-blank last upload, and
  must end at the deadline plus one poll plus the wait. Its question to the wearer: "When the boxes came back, did
  you see, even briefly, the old picture or number first?". Drop its read-back call.
- **New, for honest cloud tests:** teach the fake runtime the fault we suspect. A mode in which a hidden overlay
  "keeps" the last picture uploaded before the hide. Tests then show, under that model, that what the fake would
  keep during a pause is blank. This is a model of a guess, not the Frame; the pull request must say so.

Why not free first, though its premise is better founded: it costs a larger review and a weaker G9 (the
runtime's answer is gone). If blank-then-hide works, the shorter route wins. If it fails while uploads are shown
to be drawn, the evidence then points to the hide itself as the problem, and free is the next step with a stronger
case than it has today.

Why not alpha: the observation run cannot test it, so a failure teaches the least.

---

## 4. Decision 4, drafted for the owner

(The owner is not a programmer. The bracketed sentence in each question names the calls.)

**Question 4a. If the pause observation shows the boxes staying in a pause, how should the bridge take them away?**

1. **Upload an empty picture, wait a tenth of a second, then hide as today (Recommended).** Costs: about one to two
   days of coding, review rounds, one rebuild, one run on the headset. Adds one picture upload before each
   withdrawal, the kind of call the bridge already makes five times a second. Leaves unproven: whether the empty
   picture is drawn in time; whether it or the hide removed the boxes; the cause of the crash on 2026-11-28; any
   time at the display. (It uploads an all-zero `SetOverlayRaw`, waits 100 ms, then calls `HideOverlay`.)
2. **Never hide during a run; upload an empty picture instead.** Costs: about two to three days and a larger
   review; G9 loses its clause "the runtime reporting the panel not visible", because the panel stays "up" but
   empty. Best founded if the wearer read the last number standing still. Leaves unproven: anything the runtime
   would have told us; what happens to a shown panel if the bridge is killed in a pause.
3. **Make the panel fully see-through, then hide as today.** Costs: the smallest code change, and G9 can probably
   stay as written. But the observation cannot test whether it works, so it has the highest chance of needing a
   second change. Leaves unproven: whether the headset honours the setting during a run at all. (It calls
   `SetOverlayAlpha` with 0 before `HideOverlay` and back to the placement's value after the next show.)

**Question 4b. Under option 1, where is G9's quarter of a second counted from?**

1. **From the frame's deadline, as today (Recommended).** The withdrawal must start within one 20 ms poll of the
   deadline (the empty picture's upload called), and the hide must return and the runtime say "not visible", each
   within 250 ms after the deadline. Costs: a reviewed edit of rows G9 and L-D3 before the run, changing only the
   start clause. Leaves unproven: any display time (none of the numbers is one, as today).
2. **Keep G9 word for word.** Costs: nothing to restate, but option 1 then fails G9 on paper at every stop (its hide
   comes about 113 ms after the deadline), whatever the wearer sees.

**Question 4c. May the first synthetic run on the changed build be both the change's check and G9's run?**

1. **Yes, on four conditions (Recommended).** (a) The pause observation gave a clear answer (boxes stayed, number
   read). (b) Rows G9 and L-D3 are restated first (4b). (c) The run fits both: 120 s with four pauses of ten
   seconds (400 updates), or eight pauses of five seconds; the wearer gets the pause call-outs and two extra
   questions (any flash, dark or grey panel; the old picture seen first when boxes came back). (d) You accept that
   if it fails, both are spent and another change and run follow. Costs: one run and one record saved. Leaves
   unproven: whether the empty picture or the hide removed the boxes (the acceptance needs only that they go);
   eight pauses of the observation's length on the changed build.
2. **No, a separate check first.** The approved eight-pause run, repeated on the changed build, then L-D3. Costs: one
   more run, record and sitting slot. Gains: a failure does not spend G9's run; more and longer pauses.

---

## 5. The coder's brief (if the owner chooses option 1)

**Scope.** One pull request: bridge, fake runtime, tests, Python report, documents. The work-order row as it will
read once merged. Rows G9, L-D3 and L27 change only by the owner's reviewed edit, not in this pull request unless
the owner has already given the wording.

**Bridge (start from `S/l27w/design-transparent/prototype.patch`).**
- `tools/overlay_bridge.hpp`: `kBlankSettleMs = 100` beside the retirement settles (not in `hud_contract.hpp`, so
  `kContractDigest` does not move); `struct Blank`; `Withdrawal::blank`; `Overlay::texture_blank`,
  `blank_uploads`, the kept zero buffer, `blank_tile()`. Fix the stale comment at hpp:178-181.
- `tools/overlay_bridge.cpp`: hand the layout's width and height to `Overlay` from `main` (the prototype reads the
  layout in the rendering unit; `tests/test_overlay_bridge.py` forbids that).
- `tools/overlay_bridge_rendering.cpp`: `upload()` clears `texture_blank`; `blank_tile()`; `withdraw()` blanks,
  waits until 100 ms after the blank's call (polling events every 10 ms, ending early on `VREvent_ImageFailed`),
  then today's hide unchanged. `blank_tile()` refuses after `retirement_attempted`.
- `tools/overlay_bridge_sensing.cpp`: a take-down with a picture up blanks and sets `has_image = false` before its
  hide; a refused blank still hides, writes its line, then ends the run; `blank_uploads` in the final report.
- `tools/overlay_bridge_reporting.cpp`: `blanked`, `blank_called_ns`, `blank_returned_ns`, `blank_ok`,
  `blank_error`, `image_loaded_ns`, `blank_settle_ms`; `closed_report` gets `blank_uploads: 0`.

**Must not change.** The retirement (hide, confirmed, 250 ms, clear, 250 ms, destroy, 250 ms, shutdown;
lifecycle.cpp:87-174), call for call. No clear, alpha, colour, flag, transform or destroy call during a run. No new
OpenVR call name (the call-set test at test_overlay_bridge.py:470-494 stays as it is). The protocol and the
client's packets. The keepalive. The 250 ms settle and the fatal rules for a refused or unconfirmed hide. The
contract digest and the layout digests. The notices. No pixels in any line or report; the zero buffer is never
written out. Every gate in `sightcircuit/gates.py` closed.

**Fake runtime** (`tests/fixtures/fake_vrclient.cpp`): `zero` on each `SetOverlayRaw` log line (a flag, no pixels
kept); `FAKE_VR_IMAGE_LOADED_MS`; `FAKE_VR_IMAGE_FAILED` on request; and a "kept picture" model: when hidden, the fake
logs which upload it would still be showing (the last one before the hide). Its header comment must say this
models a suspected fault, not the Frame.

**Tests.** The eight of `tests/test_blank_withdrawal.py`, plus: `ImageFailed` during the wait; a blank that hangs
past the stall watchdog; the box panel's 512 x 512 blank; under the "kept picture" model, the kept upload in every
pause is a blank; the content-aware `assert_nothing_shown_past_its_deadline`; every end (stop, EOF, each signal,
error) still retires paced. Rewrite the pins that count every upload as a frame (count `zero: false` only) and
those that expect a re-show after a take-down with no new frame. Run test modules by name only; never
`tests/test_frame_claude_install.py`, never `unittest discover`.

**Python and reports.** `EXPIRY_EVENT_FIELDS` (observed_frames.py:62-66); `_stops` in synthetic_rows.py:305-382 (start
from `blank_called_ns` when blanked, keep the 250 ms end on `hide_returned_ns` and the first hidden answer, add
`blank_ok`, `blank_ms`, `blank_returned_after_deadline_ms`, `image_loaded_after_blank_ms`); the camera stage where it
reads `frame_expired`; `docs/templates/camera-hud-device-report.json`.

**Documents.** docs/reference/overlay.md, hud-runtime.md, box-panel.md, camera-hud.md, docs/guides/camera-hud.md,
the completion note.

**Checks.** The CLAUDE.md list before pushing, run module by module where it says discover; CI on x86_64 and
ARM64; a native review (L23 took four rounds).

**What the pull request must state as unproven.** Whether the empty picture is drawn before the hide, on the Frame;
whether 100 ms is enough; the Frame's upload time; whether the Frame sends `ImageLoaded`; that the "kept picture"
model is our guess; the cause of E109's crash and whether an upload near a hide or the end touches it; the rate of
blanks in a camera run (until L-D4); any display time.

---

## 6. What remains open

1. The observation run has not run. Every recommendation here is conditional on its answer (section 3.1).
2. Whether the wearer can read the standing number reliably; the card asks it, but the answer may be vague.
3. E109's "Went away and came back" against E110's "Never went blank": not explained.
4. The Frame's upload-to-display time and upload duration: no entry records either.
5. Whether 100 ms (or 50 ms) is enough for the blank to be drawn.
6. Whether SteamVR removes a killed bridge's panel (matters most for design-free).
7. The cause of E109's crash, and whether more uploads near a hide or the end raise it.
8. design-alpha's side finding (`retirement_hide_unconfirmed` with a hide lag, a take-down, a frame and a show, on
   the unmodified bridge, fake only): not re-run by me; needs its own look before a camera run.
9. The index entry `D tests/test_blank_withdrawal.py` in T.
10. The owner's wording for G9 and L-D3, and whether a combined L-D3 takes four ten-second or eight five-second
    pauses.
