# Row L27 step (3): judgement under the lens "safety for SteamVR and passthrough" (key judge-safety)

Written 2026-12-06. A cloud design study. It decides nothing. Nothing ran on a headset. Nothing was
committed, pushed or posted. `tests/test_frame_claude_install.py` was not run in any form.

Paths. S = `/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad`.
T = `S/l27w/tree` (main c4cd8ab, read only). File:line is in T unless marked. The header is
`T/.cache/openvr/headers/openvr.h` (SDK 2.15.6; it describes the interface, not the Frame's SteamVR).
My scratch files: `S/l27w/judge-safety/` (one script, `late_after_pause.py`, and its fake-runtime work dirs).

Tags: **[ran]** I ran it here, on the fake runtime only; **[read]** read in code or documents; **[header]**
quoted; **[E108] [E109] [E110]** evidence entries (headset reports, not checked from the cloud);
**[inference]** my reading, stated by no source.

---

## 0. The answer in brief

- **Recommended under this lens: design "transparent picture"** (an empty see-through picture uploaded while
  the panel is still shown, a short wait, then today's hide), with grafts listed in section 3.
- It asks the compositor for nothing new in kind: one more call of the one type the Frame already takes
  hundreds of times a run, at the same size and format. It keeps the hide, the runtime's "hidden" answer,
  every fail-closed check, and the paced retirement call for call.
- **Design "free" has a safety defect in its prototype that I confirmed on the fake runtime:** a frame whose
  upload returns after its deadline during a pause is left on a shown overlay, with no call, and the report
  reads clean (section 1.3). It also keeps the overlay shown through every pause and removes the runtime's
  confirmation during a run.
- **Design "alpha" asks for a call type the Frame has never been sent during a run** (three calls per pause),
  and nothing on record suggests the headset honours it where it ignores the hide.
- The observation run cannot tell the three designs apart directly. But one reading of it, together with
  E109, points to the texture route: if the wearer says "stuck" for whole pauses, then E109's box that "went
  away" can only have gone at the texture clear made on an already hidden overlay (section 3.2).

---

## 1. The designs' key claims, checked

### 1.1 What I ran

1. `python -m unittest tests.test_alpha_withdrawal` in `S/l27w/design-alpha/tree`: "Ran 6 tests in 7.538s OK".
2. `python -m unittest tests.test_blank_withdrawal` in `S/l27w/design-transparent/tree`: "Ran 8 tests in 10.397s
   OK".
3. `S/l27w/design-free/blank_calls.py` (the free designer's trace) on its tree, scenarios `refused` and
   `sigterm`: both as the designer reported (refused: fallback hide, `status: error`, `cleanup_ok` true, the three
   settles about 250 ms; sigterm: `status: stopped`, `cleanup_ok` true).
4. My own scenario, `S/l27w/judge-safety/late_after_pause.py`, on all three prototypes and on the unmodified
   bridge (`S/l27w/design-alpha/orig`, T's own build): frame 1 (life 200 ms) expires, then in the pause frame 2
   (life 250 ms) arrives and its `SetOverlayRaw` is delayed 700 ms by the fake, so it returns after its
   deadline. Results in section 1.3.
5. The alpha designer's side-finding test on the unmodified bridge, `tests.test_seq_orig` in
   `S/l27w/design-alpha/orig`: "0 1 cleanup_failure retirement_hide_unconfirmed" three times of three.
   Reproduced (section 6).
6. Read only: the three designs, the patches' native parts, the code paths below, E108, E109, E110, rows L27,
   L-D3, G9 and route step 3 of docs/live-capture.md, the observation card Part 1, the header.

### 1.2 The header, quoted where the designs lean on it

- Hide: "Hides the VR overlay. Not applicable for Dashboard Overlays." (openvr.h:4430). Nothing on timing or on
  the hidden overlay's picture.
- Visibility: "Returns true if the overlay is currently visible ... VREvent_OverlayShown and
  VREvent_OverlayHidden reflect changes to this value." (openvr.h:4433).
- The hidden event: "Indicates that an overlay is no longer visible to someone and doesn't need to render
  frames." (openvr.h:922). **This sentence speaks to the overlay application (it need not render), not to what
  the compositor draws.** Two designs read more into it (see errors A1, T1).
- Alpha: "Sets the alpha of the overlay quad. Use 1.0 for 100 percent opacity to 0.0 for 0 percent opacity."
  (openvr.h:4329); "Gets the alpha of the overlay quad. By default overlays are rendering at 100 percent alpha
  (1.0)." (openvr.h:4332). Nothing on timing, on a hidden overlay, or on whether alpha 0 is drawn.
- Upload: "Separate interface for providing the data as a stream of bytes, but there is an upper bound on data
  that can be sent." (openvr.h:4505-4506). No bound given.
- Loaded: "VREvent_ImageLoaded ... Sent to overlays when a SetOverlayRaw or SetOverlayFromFile call finishes
  loading" (openvr.h:929); failed: "VREvent_ImageFailed ... fails to load" (openvr.h:938).
- Clear: "Use this to tell the overlay system to release the texture set for this overlay." (openvr.h:4502).
- Destroy: "When an application calls VR_Shutdown all overlays created by that app are automatically
  destroyed." (openvr.h:4280-4281). **Nothing about a process that dies without VR_Shutdown.**
- Frame sync: "This function will block until the top of each frame" (openvr.h:4439).

### 1.3 A defect in design "free", found here [ran]

The free design says the late-upload rules are "UNCHANGED" (design-free.md:183-187, "the late-upload rules
(sensing.cpp:421-445)"). The code is unchanged, but its safety rested on the overlay being hidden whenever
`has_image` is false. Under the free design the overlay stays shown through a pause.

What happens, by the code: a frame in a pause is uploaded first (sensing.cpp:427, `overlay.upload`); if its
deadline passed during the upload, `expired(..., "expired_before_show", true, &frame)` (sensing.cpp:435) calls
`withdraw()`. The free prototype's `withdraw()` starts with
`if (!has_image || !last_w || !last_h) { result.already_blank = true; has_image = false; return result; }`
(P `S/l27w/design-free/tree/tools/overlay_bridge_rendering.cpp`, in `Overlay::withdraw`). `upload()` does not set
`has_image` (rendering.cpp:95-98; only `present()` does, rendering.cpp:99-101). So the late frame's pixels sit in a
shown overlay and no call takes them down.

The fake runtime's log, free prototype (times in ms after the first frame) [ran]:

```
  202.4  SetOverlayRaw  visible_after=True  blank=True     frame 1's expiry: the blank, overlay stays shown
  602.1-1302.3  SetOverlayRaw  visible_after=True  blank=False   frame 2, late: its pixels now in a SHOWN overlay
 2602.5  HideOverlay  (the retirement's)                    no call between: 1.3 s on show past its deadline
LINE frame_expired {'frame_id': 2, 'outcome': 'expired_before_show', 'already_blank': True, 'blank_ok': False}
FINAL {'status': 'closed', 'cleanup_ok': True, 'frames_expired_in_upload': 1}
```

The same scenario on the unmodified bridge: frame 2 is uploaded into a hidden overlay (`visible_after=False`),
then `HideOverlay` at once (1302.2 ms). On the transparent prototype: uploaded hidden, then a blank (hidden) and
the hide 50 ms later. On the alpha prototype: uploaded hidden at alpha 0, then the hide. Those three never show
the late picture [ran].

So under the free design a picture can stay in view past its deadline and the report says `closed`,
`cleanup_ok` true. That is the exact failure L-D3 forbids ("nothing displayed past its deadline",
live-capture.md:703). In a camera run, where results arrive with detection latency, an upload returning after its
deadline is plausible. The fix is simple (track "the texture holds a non-blank picture" rather than `has_image`),
but the design as written does not see the case, and its existing-test run did not catch it.

### 1.4 Errors and inferences presented as facts

Design "alpha" (S/l27w/design-alpha.md)
- A1. Section 1 reads openvr.h:922 as bearing on whether the compositor composes a hidden overlay. The sentence
  says the app "doesn't need to render frames". The design does frame it as a condition ("If the hide does take
  the overlay out of composition"), so this is a mild over-reading, not a false claim.
- A2. Section 6: "If it does not (the case this design exists for), the compositor draws an alpha-0 quad where
  it drew the stale picture before: no more work than today." Labelled inference; it is a guess about the
  compositor's internals.
- A3. Section 6: "A SIGBUS is typically a touch of mapped memory that is gone ... an alpha value is not a
  buffer." Labelled inference. It is used to argue alpha is safer than a texture call. Nothing in E109 supports
  either side (e109.md:110: "Not shown: the cause of the compositor's crash").
- A4. Missing from the safety section: in an end with the panel up, the alpha call is placed inside the
  retirement's hide step in front of `HideOverlay` (P lifecycle.cpp:105-110). A hung alpha there meets the 3 s
  step alarm (`kRetireStepAlarmSeconds`, overlay_bridge.hpp:50) and the watchdog's `_exit` (overlay_lifecycle.hpp:
  74-83) **before the retirement's hide is ever called**. The design's table (section 4) says so in one cell, but
  the risk section does not weigh it. Today nothing precedes that hide.
- Counts checked: 9 zeros + 9 reads + 8 restores + 1 placement = 27 for the eight-pause run; 22 + 22 + 21 = 65
  for an E109-like 30 s camera run. Correct by the code [read]. No factual error found in the evidence quotes.

Design "transparent picture" (S/l27w/design-transparent.md)
- T1. Section 1.1: "If the problem is that the last picture stays in view after a hide, then a picture uploaded
  after the hide may never be drawn." Labelled inference, but it is the reason for the order and for the 50 ms
  wait. **E109 weakly points the other way**: the bridge of 2026-11-28 cleared the texture of an already hidden
  overlay 650 to 670 ms after each take-down, and the wearer saw the box "Went away and came back"
  (e110.md:125-129; e109.md:47). If the hide alone did nothing on the display, a texture call on a hidden overlay
  did. The order "blank before the hide" is still the safer order, but the stated reason is not established.
- T2. Section 1.1: "That gives the runtime a few compositor frames to load the blank and draw it." The 50 ms is a
  cloud choice (the design says so); "a few frames" assumes a refresh rate no entry records. Labelled.
- T3. Section 5.2: "So uploads never exceed the rate already run, about 5 a second." Labelled inference; it holds
  by the client's flow (a take-down replaces a frame in that slot, camera_stage.py:1123-1126 per the design), and a
  frame queued during the 50 ms wait goes out after it. I accept it.
- T4. Section 5.1: third-party raw-upload freeze "after about 200 updates" is quoted correctly
  (live-capture.md:1375). The design's own run counts (150 frames in the card run, 375 in L-D3) already exceed
  200; the risk is not new to the design.
- T5. The prototype dereferences `layout_in_force(StreamMode::FixedHud)` inside the rendering unit with no null
  check (P rendering.cpp, `blank_tile`). Safe today because `blank_tile` is reached only in fixed-HUD real
  output and main already dereferences the same pointer (overlay_bridge.cpp:112), but the design already says the
  size must be handed in from `main` (a source-pin test forbids the reference). Not an error in the design text.
- T6. The prototype's wait reads events "quietly" (P rendering.cpp, `blank_tile`); a `VREvent_ImageFailed` or
  `VREvent_Quit` during the 50 ms is acted on only after the hide (sensing.cpp:178-179). The design states it
  (section 4) and proposes ending the wait on `ImageFailed`. Correctly disclosed.

Design "free" (S/l27w/design-free.md)
- F1. The late-upload defect, section 1.3 above. The claim "UNCHANGED: ... the late-upload rules" is true of the
  code and false of the behaviour.
- F2. Section 1 table: alpha "+16 alpha calls". The alpha design makes 26 added calls in that run (9 zeros, 9
  reads, 8 restores). The free design's own "+8 uploads" also leaves out the blank at the client's final hide
  (+1, its own section 2.5) and about 25 `PollNextOverlayEvent` per stop for the ImageLoaded watch (up to
  250 ms at 10 ms; P rendering.cpp `settle_withdrawal`). Polls are reads, but the count is understated.
- F3. Section 1: "G takes the cycling out of the question." E109 says one crash and one survival "do not tell a
  race from a state the cycling leaves behind" (e109.md:85-88). That leaves the cycling as one candidate among
  others, not an established cause. Removing it is a reasonable hedge, presented as more than that.
- F4. Section 6: "The compositor composes a transparent quad for those seconds, as it already does for the
  transparent part of every frame." Inference about the compositor; not labelled. E110's "Unchanged: colour,
  steady" (e110.md:60) is about a run whose pauses were hidden, not shown-and-empty.
- F5. Section 5 / 10: the overlay stays shown through each pause. A bridge killed in a pause (SIGKILL, or the
  5 s stall watchdog, overlay_bridge.hpp:43) leaves an overlay the runtime reports visible. The design states it.
  Under the standing rule "the bridge must never leave a panel up at any end", a shown transparent overlay is
  still a panel up in the runtime's terms (`IsOverlayVisible` true). Today a pause leaves it hidden.
- F6. "Built entirely from behaviour already seen on the Frame" (structured result). It also relies on one thing
  never seen: that a blank followed by ten seconds of no upload stays drawn as blank. The design admits this in
  section 10's last point.

---

## 2. Calls added, per withdrawal and per run

Today's withdrawal (rendering.cpp:107-130; sensing.cpp:313-335): events polled, `IsOverlayVisible`, `HideOverlay`,
`IsOverlayVisible`, then readings and polls every 10 ms until both answers or 250 ms (on the Frame about 10 ms,
E110). Each keepalive in a pause with nothing to show is a `HideOverlay` (rendering.cpp:85-93). The paced end is
hide, confirm, 250 ms, clear, 250 ms, destroy, 250 ms, `VR_Shutdown` (lifecycle.cpp:87-174).

Counts use the approved eight-pause run (card: 150 frames, 8 stops, 40 keepalives of which 32 are answered by a
hide) and an E109-like camera run (30 s: 22 take-downs, 21 shows, 6 expiries each after a take-down, e109.md:38).

| | Per withdrawal | Eight-pause run (beside 150 uploads, ~43 hides) | E109-like 30 s camera run | At a normal end |
| --- | --- | --- | --- | --- |
| alpha | +`SetOverlayAlpha(0)`, +`GetOverlayAlpha` before the hide; +`SetOverlayAlpha(p)` after the next show. **A call type never sent mid-run on the Frame** (one at connect only, rendering.cpp:78) | +26 calls | +65 calls | +2 before the client's final hide; retirement unchanged. With the panel up (signal, error): +2 inside the retirement's hide step, before its hide |
| transparent | +1 `SetOverlayRaw` (1 MiB on the box panel, same size and format as frames), ~6 event polls, 50 ms before the hide; hide and confirm unchanged | +9 uploads (+6%) | +22 uploads (about +23% over the frames) | +1 upload about 50 ms before the client's final hide; retirement unchanged call for call. Last upload to the clear: about 310 ms; today a frame ≤200 ms before the final hide gives about 260 to 460 ms, so not closer than already run [inference from E110's times, e110.md:54] |
| free | +1 `SetOverlayRaw`, up to ~25 event polls; −`HideOverlay`, −the visibility readings; no visibility change | +9 uploads; −8 withdrawal hides, −32 keepalive hides, −16 visibility changes | +22 uploads; −22 hides, −21 show changes, −the repeated take-down hides | +1 upload, then a settle of up to 100 ms inside the retirement's hide step; with the panel up (design, not prototype) +1 upload in front of the retirement's hide |

What each asks of the compositor that no Frame run has asked:
- alpha: a property change on a shown overlay, microseconds before a hide, many times a run.
- transparent: an upload 50 ms before a hide (today ≥ about 200 ms, e109.md:85-86, or about 1 s at an expiry).
- free: a shown, empty overlay held for 10 s with no upload; and a retirement hide that always meets a shown overlay
  (in E110 it met one too: the reading turned false 10.073 ms after the retirement's hide, e110.md:54, so this is
  not new).

---

## 3. Scores under this lens

### 3.1 Scores

| Design | Score | For | Against |
| --- | --- | --- | --- |
| transparent | **7** | Only the most-exercised call, same size and format (E108: "A megabyte update five times a second was accepted for 14 s with none replaced"). Keeps the hide, the runtime's hidden answer, the fatal "still visible after 250 ms" check (sensing.cpp:307) and the paced retirement untouched. Two lines of defence (picture, then hide). Every failure I traced fails closed: refused blank still hides, then ends the run and retires (prototype test ran). A late upload in a pause is never shown [ran] | An upload moves to 50 ms before each hide, a new adjacency near the one unexplained crash. +23% uploads in camera runs. One more call that can hang before the hide (watchdog `_exit`, no retirement, as for any hung call today, rendering.cpp:87). 50 ms is a guess. G9's start clause must be restated. The refused-blank-at-take-down path and the `ImageFailed` path need tests the prototype lacks |
| alpha | **5** | Smallest data change (a scalar). The hide stays. The restore comes after the show, so a refused show or restore leaves alpha 0 (P rendering.cpp `visibility`). Normal retirement unchanged call for call. Prototype tests ran | A new call type mid-run, three per pause, 65 in a 30 s camera run, on a compositor whose crash nobody can explain. Puts a call in front of the retirement's own hide at a signal end (a hang there skips the retirement's hide). Header equally silent on alpha. No entry shows the Frame honouring a property where it ignores a hide; E109 hints only that texture-level calls reach the view |
| free | **4** | Fewest compositor state changes mid-run: no hides, no visibility cycling, no keepalive hides (40 fewer in the card run). Every end still goes through `close()` and the unchanged four steps (traced on the fake for stop, signal, refusal) | Confirmed defect: a late upload in a pause stays in view past its deadline and the report reads clean (section 1.3). Overlay shown through every pause: a killed bridge leaves it visible. Removes the runtime's confirmation and the fatal still-visible check during a run: a runtime that accepts and ignores the blank leaves the stale picture with nothing to ask it down. Single mechanism. Largest contract change (held frames). G9's "runtime reporting the panel not visible" cannot be met |

### 3.2 What the observation run would tell, and whether the choice must wait

The choice of design does not need to wait for the observation. Which way step 3 goes does. The run cannot test
a blank or an alpha; it tests only the hide. But each likely result reads differently against the designs:

- **"stuck" for whole pauses, the number frozen** (card: `count 0034`, `0051` ... standing still): the hide alone
  leaves the picture in view. Then E109's box that "Went away and came back" (e109.md:47) went at the texture clear
  made 650 to 670 ms after the take-down, on an already hidden overlay (e110.md:125-129). That is the first sign
  that a texture-level change reaches the wearer's view on the Frame, even on a hidden overlay. It favours the
  texture route (transparent, or free) and gives alpha nothing. [inference, from two wearer answers]
- **"gone", but late, or "faint" (fading)**: the hide takes effect slowly or the compositor fades a held layer. A
  blank before the hide gives the earliest removal by a call already seen to change the picture at 5 Hz.
  Transparent fits; alpha may too, unproven.
- **flicker**: the compositor alternates between a held picture and nothing. A blank makes both states empty.
  Transparent and free fit; alpha untested.
- **the run ends itself, a crash, or a passthrough change**: route step 3 sends it back to the owner
  (live-capture.md:230-242). No design proceeds.
- **every pause "gone" on time**: step 3 does not apply; no change.

No answer in that run would favour alpha over a texture design, and none would favour free over transparent
under this lens. So the recommendation can be made now, conditional on step 3 applying.

---

## 4. Recommendation

**Transparent picture as the base**, if the observation sends route step 3 to its second branch. Grafts:

From design "alpha":
- The "picture spell" rule for `assert_nothing_shown_past_its_deadline` (tests/test_camera_hud_stage.py:1757-1787,
  per design-alpha.md section 7), rewritten on content: a spell is visible and the last accepted upload not
  blank; each spell ends before its deadline plus one poll plus the call.
- The extra wearer question on return: "When the boxes came back, did you see, even briefly, the old picture or
  number first?"
- The device-check bookkeeping: counts that must equal stops + 1, retirement unchanged and paced as in E110.
- Its side finding as its own item (section 6, open point).

From design "free":
- The fake's per-upload `blank` flag and stored `content_blank` state, so tests can judge what the fake would
  show by content, not by call names.
- The explicit test that every end (stop, EOF, each signal, error) still retires paced, with the new code in place.
- The ImageLoaded record (time only, never required).
- Its refused-blank fallback is the same as transparent's (hide at once, end the run, retire); keep it.

From this review:
- A test that **a frame whose upload returns after its deadline during a pause is never left visible** (my
  scenario as a unit test), for whichever design is built.
- A test that `ImageFailed` during the wait ends the wait, hides at once, then ends the run paced (fake learns
  to send it on request).
- A test that a blank that hangs past the stall watchdog ends the bridge with the watchdog line, exactly as a hung
  frame upload does today.
- Keep the blank before the hide at take-downs too, but offer the owner the narrower variant (expiries only) as a
  choice: it adds no upload to camera take-downs, and leaves taken-down boxes in view if the hide fails.

Not grafted: free's "no hide during a run" (loses the confirmation and keeps a panel up through pauses); alpha's
call inside the retirement's hide step (puts a hang in front of the retirement's hide).

---

## 5. Decision 4, drafted for the owner

Plain questions. The recommended option is first in each.

**Question 1. If the boxes stay, fade or flicker in a pause, how should the bridge take them away?**

- **(a) Recommended: put an empty, see-through picture on the panel, wait a moment, then hide it as today.**
  Costs: one native change of about 80 to 200 lines, one to two coder days plus review rounds (L23 took four), a
  pull and rebuild on the headset, a new record, one device run. Adds one picture send per pause (9 in the
  eight-pause run; about 22 in a 30-second camera run, about a quarter more sends). Leaves unproven: whether the
  headset draws the empty picture before the hide (the wait of 50 ms is a guess), the cause of the 2026-11-28
  crash, and how many sends the headset tolerates in a long camera run.
- **(b) Turn the panel fully clear before hiding it, and back after the next picture.** Costs about the same in
  time and runs. Adds three instructions per pause of a kind the headset has never received during a run (65 in a
  30-second camera run). Leaves unproven: whether the headset honours it at all where it ignores the hide; nothing
  on record suggests it does.
- **(c) Never hide the panel during a run; send only empty pictures.** Costs two to three coder days and the
  largest review. Removes the headset's own "it is hidden" answer during runs and keeps the panel switched on
  through every pause. Its prototype has a fault found in this review (a late picture could stay in view).
  Leaves unproven the same as (a), plus what the headset does with a switched-on panel if the bridge is killed.

(In OpenVR terms: (a) is `SetOverlayRaw` with all bytes zero before `HideOverlay`; (b) is `SetOverlayAlpha` 0
before `HideOverlay`; (c) replaces `HideOverlay` during a run by the zero `SetOverlayRaw`.)

**Question 2. Under (a), where is row G9's quarter of a second counted from?**

- **(a) Recommended: from the frame's deadline, as now.** The withdrawal must begin (the empty picture sent)
  within one 20 ms check of the deadline, and the hide must return and the headset must answer "hidden" within
  250 ms after the deadline. The row (and L-D3) is restated by a reviewed edit on your word, because both now say
  the hide itself is called within one 20 ms check, which every pause would fail. Costs: a wording edit. Leaves
  unproven: any time on the display itself (no instrument looks at it); whether the headset's picture send is
  quick enough (about 225 ms of room; never measured on the headset).
- **(b) From the deadline, but the 250 ms ends when the empty picture's send returns, the hide being recorded
  only.** Costs the same edit. Passes even if the hide is slow. Leaves unproven the same, and drops the headset's
  own "hidden" answer from the bound.

**Question 3. May the first counted synthetic run on the changed build be both the change's device check and
G9's run?**

- **(a) Recommended under safety: no; first run the approved eight-pause run on the changed build as the check,
  then L-D3.** Costs one more run and record (about 110 s plus the 30 s watch and setup). Eight pauses are stronger
  evidence than three, and a crash or passthrough change, which would stop the camera track either way, does not
  also spend G9's counted run. Leaves unproven at the check: G9's soak (375 updates) and the camera side.
- **(b) Yes, one run serves both, on three conditions:** G9 and L-D3 are restated first; L-D3's wearer
  instructions add the pause call-outs ("gone", "back", "stuck", "faint") and the questions "While they were away,
  could you see any box or name at all?" and "When the boxes came back, did you see the old picture first?"; and
  you accept that one failed run costs both. Saves one run. Leaves unproven: the change on eight pauses, and which
  of the two steps (picture or hide) removed the boxes (no run can tell; the acceptance needs only that they go).

**Question 4 (smaller). Should the empty picture also be sent when the camera's boxes are taken down, not only
when a picture runs out?**

- **(a) Recommended: both.** A vanished object's boxes would otherwise stay in view if the hide fails. Costs about
  a quarter more picture sends in camera runs. Leaves unproven: the send rate's effect, until the first camera run.
- **(b) Only when a picture runs out.** No added sends in camera take-downs. Leaves taken-down boxes possibly in
  view until the first camera run checks it.

---

## 6. The coder's brief

Scope: complete design "transparent picture" from `S/l27w/design-transparent/prototype.patch`, with the grafts of
section 4, as one pull request, built only if the observation sends route step 3 to its second branch and the
owner has answered decision 4.

Files:
- Native: `tools/overlay_bridge.hpp` (`kBlankSettleMs = 50` beside the retirement settles, not in the contract;
  `struct Blank`; `Withdrawal::blank`; `Overlay::texture_blank`, `blank_uploads`, the kept zero buffer, the blank's
  width and height); `tools/overlay_bridge.cpp` (hand the pinned layout's size to `Overlay`);
  `tools/overlay_bridge_rendering.cpp` (`blank_tile()`, `upload()` clears `texture_blank`, `withdraw()` blanks
  first; the wait ends early only on `VREvent_ImageFailed`, which then hides at once); `tools/overlay_bridge_sensing.cpp`
  (`expired()` and `visibility_request()` treat a refused blank as fatal after the hide and its line; a take-down
  with an image blanks first and sets `has_image` false); `tools/overlay_bridge_reporting.cpp` (blank fields on
  `frame_expired` and `hide_returned`, `blank_uploads` in the running and closed reports). Stale comments:
  overlay_bridge.hpp:178-181, sensing.cpp:260 and :291-292, overlay_frame.hpp:59-61.
- Fake runtime: `tests/fixtures/fake_vrclient.cpp`: per-upload `zero` (or `blank`) flag and stored content state;
  `FAKE_VR_IMAGE_LOADED_MS`; `FAKE_VR_IMAGE_FAILED` (send `VREvent_ImageFailed` after the nth upload). Never keep
  pixels beyond the existing test-only `FAKE_VR_RAW_DUMP`.
- Tests: a new module (`tests/test_blank_withdrawal.py`, the prototype's eight tests kept) plus: late upload in a
  pause never left visible; `ImageFailed` during the wait; a blank hung past the stall watchdog; the box panel's
  512 x 512 blank; every end (stop, EOF, SIGTERM, SIGHUP, SIGINT, SIGQUIT, a second signal, an error) retires
  paced and the retirement's calls and settles are exactly today's; no upload after `retirement_attempted`; the
  content-based picture-spell rule; `blank_uploads` = withdrawals with an image + 1. Rewrite the deliberate pins in
  `tests/test_fixed_hud_runtime.py`, `test_overlay_bridge.py` (the statement order of `withdraw()`, still no
  `ClearOverlayTexture`), `test_box_panel_bridge.py`, `test_camera_hud_stage.py`, `test_camera_hud_command.py`,
  and where they count uploads `test_scope_record.py` and `test_hud_box_panel.py`: "uploads" means non-blank
  uploads; a show with no new frame after a take-down is answered `no_image`.
- Python: `sightcircuit/observed_frames.py` `EXPIRY_EVENT_FIELDS` (:62-66); `sightcircuit/hud/synthetic_rows.py`
  `_stops` (:305-382: start measured from `blank_called_ns` when blanked; new fields `blank_ok`,
  `blank_returned_after_deadline_ms`, `blank_ms`, `image_loaded_after_blank_ms`); `sightcircuit/hud/camera_stage.py`
  where it judges expiry events; `docs/templates/camera-hud-device-report.json`.
- Documents: docs/reference/overlay.md, hud-runtime.md, box-panel.md, camera-hud.md, docs/guides/camera-hud.md,
  the card, the work-order row as it will read once merged. Rows G9, L-D3 and L27 are not edited: the proposed
  restatement goes to the owner separately.

Must not change: the paced retirement's steps, order, settles and alarms; no `ClearOverlayTexture`,
`SetOverlayAlpha`, colour, flag, transform or width call during a run; the protocol and the client's packets; the
contract digest (`kContractDigest`, hud_contract.hpp:130) and layout digests; every gate in `sightcircuit/gates.py`
closed; nothing but counts, labels, boxes, timings and format metadata saved; the notices; the watchdogs.

Checks: build with `bash scripts/build_overlay_bridge.sh`; run the bridge's test modules by name with
`QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest <module>`; `python3 scripts/check_docs.py`;
`python3 scripts/generate_status.py --check`; `uvx ruff@0.14.2 check .`; the shell syntax check; `git diff --check`;
CI on x86_64 and ARM64. A native review before merge.

The pull request must state as unproven: whether the blank removes the picture on the Frame and how soon;
whether 50 ms is enough; the Frame's 1 MiB upload duration; whether the Frame sends `VREvent_ImageLoaded`; the
cause of E109's crash and whether the paced end prevents it; whether the added uploads near a hide or the end touch
the compositor; the send rate's effect in a camera run; what the runtime does with a killed bridge's overlay; that
the fake runtime displays nothing.

---

## 7. Open points

1. The observation run has not run. Everything here applies only if it sends route step 3 to its second branch.
2. No entry records how long a 1 MiB `SetOverlayRaw` takes on the Frame. G9's margin under the recommended design
   depends on it.
3. Whether the Frame composites a blank within 50 ms, and whether it sends `VREvent_ImageLoaded`.
4. The cause of E109's SIGBUS. No design can be shown safe against it from the cloud.
5. What SteamVR does with the overlay of a bridge killed without `VR_Shutdown` (header silent, openvr.h:4280-4281).
6. The alpha designer's side finding, reproduced here 3 of 3 on the unmodified bridge with `FAKE_VR_HIDE_LAG_MS=10`:
   a take-down, a frame and a show end `cleanup_failure` / `retirement_hide_unconfirmed`. It fails closed (no panel
   left up), but could cost a camera run. Whether it is the fake's model ("A show cancels a hide still due",
   fake_vrclient.cpp header) or the bridge's bookkeeping is not known; worth its own look.
7. If the owner prefers design "free", its late-upload defect (section 1.3) must be fixed and tested first.
8. **Process:** T is a git worktree (`T/.git` reads `gitdir: /home/user/SightCircuit/.git/worktrees/tree5`).
   `cp -a` copies keep that file, so every copy shares T's index. T's `git status --short` shows
   ` D tests/test_blank_withdrawal.py`: a git command in a copy changed T's index. I ran `git status` in T once to
   see it (it can refresh the index's stat cache; it changes no tracked content). Whoever owns T should reset its
   index; future agents should not run git commands in copies.
