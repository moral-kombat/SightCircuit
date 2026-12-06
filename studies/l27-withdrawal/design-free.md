# Row L27 step (3): design "free" (key design-free)

Written 2026-12-06. A design study for the owner's decision 4 of "Stable version 1" (docs/live-capture.md:364-368).
It decides nothing. It applies only if the approved pause observation shows the boxes staying, fading or
flickering in a pause (docs/live-capture.md:219-229). Nothing here ran on a headset.

Paths. S = `/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad`.
T = `S/l27w/tree` (main c4cd8ab; its native code is the headset's 357b45b, per the map; read only).
P = `S/l27w/design-free/tree` (my copy of T, with the prototype; built there).
Prototype patch: `S/l27w/design-free/prototype.patch`. Trace script: `S/l27w/design-free/blank_calls.py`;
its output: `S/l27w/design-free/blank_calls.out`. Test summary: `S/l27w/design-free/tests_run.out`.
File:line references are to T unless marked P.

Tags: **[code]** read in the source; **[header]** quoted from `T/.cache/openvr/headers/openvr.h` (SDK 2.15.6,
`IVROverlay_028`; it describes the interface, not the Frame's runtime, SteamVR 2.19.5); **[E108] [E109] [E110]**
the evidence entries (device reports, not verified from the cloud); **[ran-fake]** something I ran here on the fake
runtime (no display, no device); **[inference]** my reading, stated by no source.

---

## 0. The design in six sentences ("the blank frame")

1. During a run the overlay is never hidden again after its first show. A withdrawal (an expiry, or a take-down
   asked by the client) uploads one fully transparent picture of the same size with the call every frame already
   uses (`SetOverlayRaw`, all bytes zero), and the overlay stays shown, empty.
2. The keepalive in a pause makes no runtime call at all (today it makes a `HideOverlay`).
3. The next frame is an ordinary upload; it replaces the blank as every frame replaces the one before. After a
   take-down, a frame is held in the bridge and uploaded only when the client's show request arrives.
4. Every end keeps the paced retirement unchanged (hide, confirmed, 250 ms, clear, 250 ms, destroy, 250 ms,
   shutdown). Two things come before it: if a picture is still up, the bridge blanks it first; and the retirement's
   hide is not called sooner than 100 ms after the last upload returned. So whatever any hide leaves in view is
   transparent.
5. A refused blank falls back at once to today's hide, then ends the run; the paced retirement follows.
6. The runtime's `VREvent_ImageLoaded` after a blank is recorded with its time when it comes, and required by
   nothing in the first version.

Why this is "free" and not "a transparent picture alone": it removes the hide from the run altogether, not only
puts a picture before it. It changes what the run asks of the compositor (no visibility changes mid-run) and the
keepalive, and it also protects the end. Design "transparent picture" (`S/l27w/design-transparent.md`) keeps the
hide after the blank; the difference is argued in section 1.

---

## 1. Candidates compared, and why this one

The question the owner needs answered is: what removes stale boxes from the wearer's view, built only from what
the Frame has already shown, and asking the compositor no more than today.

Two things about pictures are known from the headset:
- **An upload replaces the picture in view, about five times a second.** E110: the counter advanced through the
  run and after the pause ("The counter after the pause: "Yes, it advanced"", e110.md:58-60); the run sent "5 updates
  a second" (e110.md:45). E109: boxes followed the bottle over 95 presented frames (e109.md:38).
- **Fully transparent pixels show the room.** E108 and E109: "Room visible through panel" (e108.md:39, e109.md:49).
  The box panel draws every pixel outside a box or a name plate as "fully transparent, RGB 0"
  (docs/reference/box-panel.md:173). So an all-zero picture is exactly the box panel with no boxes in it.

What is not known from the headset: what a hide does to the picture (the open question of L27), and anything about
alpha, colour, flags, transforms or a second overlay (never called on the Frame).

| | Candidate | What it rests on | Mid-run calls added / removed (100 s synthetic run, 8 pauses) | Verdict |
| --- | --- | --- | --- | --- |
| A | Alpha 0 then hide; alpha back at the next show (design-alpha) | `SetOverlayAlpha` mid-run: never called on the Frame except once at connect (rendering.cpp:78) | +16 alpha calls; hides and shows unchanged | Rests on an unproven setter; two new call kinds per pause; the header says nothing on when alpha takes effect (header 4329) |
| B | Transparent upload then hide (design-transparent) | Upload (proven) and hide (the open question) | +8 uploads; hides and shows unchanged; 40 keepalive hides stay | Sound. Keeps the runtime's visibility confirmation. Keeps all of today's cycling |
| C | Destroy and create again at each withdrawal | `DestroyOverlay`/`CreateOverlay` mid-run: the heaviest calls; E109's crash came about 100 ms after a close that included a destroy (e109.md:60-71) | +8 destroys, +8 creates, +8 placement sets | Rejected: asks the most of the compositor, near the one crash we have |
| D | Move or shrink the overlay out of view (transform or width) | Never called mid-run on the Frame; header gives no timing (header 4358, 4399) | +16 transform or width calls | Rejected: unproven, and a moved overlay still holds the old picture |
| E | Two overlays, swap between them | Doubles every overlay call; a second key and handle; the retirement must retire two | doubles | Rejected: more state, more compositor work, nothing proven |
| F | A flag (for example `IgnoreTextureAlpha` off/on) or colour tint to black | Flags and colour never set by the bridge (map 1.2); fake does not model them | +16 flag or colour calls | Rejected: unproven; black tint would show a dark panel, not the room |
| **G** | **The blank frame, no hide mid-run (this design)** | **Only the upload, proven at 5 Hz, and transparent pixels, proven** | **+8 uploads; −8 withdrawal hides, −40 keepalive hides, 0 visibility changes mid-run** | **Chosen** |

Why G over B, the closest rival:
- **Less for the compositor, not more.** B adds an upload and keeps every hide and show. G adds the same upload and
  removes every visibility change during the run. E109's run had 22 hides, 21 shows and 6 clears before its crash
  (e109.md:38, :85-88); G would have made 0 hides, 0 shows (other than no-change shows on a shown overlay, which
  every frame already makes, rendering.cpp:99-101), 0 clears, and 22 extra uploads mid-run. One crash and one
  survival "do not tell a race from a state the cycling leaves behind" (e109.md:85-88); G takes the cycling out of
  the question.
- **Nothing in G depends on what the observation will show about the hide.** If the hide does take pictures away,
  G still works. If it does not, G never relies on it during a run, and at the end the picture under the hide is
  already transparent.
- **The keepalive stops touching the runtime.** In the eight-pause run the card expects 40 keepalives, each a
  `HideOverlay` today (card:112; map 1.6). G makes none.

What B has that G gives up is said in section 9.

---

## 2. The calls, in order (item 1)

Today's sequences are from the code and from the map's fake-runtime trace (map 1.9, [ran-fake] by the map's
author). The design's are from my prototype on the fake runtime ([ran-fake], `blank_calls.out`, scenario
`normal`); where the prototype does not yet do what the design says, I say so.

### 2.1 An expiry's withdrawal

Today [code]: `PollNextOverlayEvent`..., `IsOverlayVisible`, `HideOverlay`, `IsOverlayVisible`, then every 10 ms
`IsOverlayVisible` and `PollNextOverlayEvent` until confirmed or 250 ms (rendering.cpp:107-141; sensing.cpp:313-335).

Design:
1. `PollNextOverlayEvent`... (what was already answered is counted first; as today).
2. `SetOverlayRaw(handle, blank, w, h, 4)` with `w`, `h` the last upload's size and `blank` a zero buffer the
   bridge keeps for the overlay's life (P rendering.cpp, `Overlay::withdraw`).
3. Then, non-blocking, every 10 ms: `PollNextOverlayEvent`, watching for `VREvent_ImageLoaded` until it comes, the
   next frame, or 250 ms after the blank returned. No `IsOverlayVisible` (the overlay's visibility did not change).
4. If there was no picture up (already blank, or a take-down already blanked it): no call; the line says
   `already_blank` true (the analogue of today's `already_not_visible`).

[ran-fake] The trace: `304.3 ms SetOverlayRaw visible_after=True {'first': 0, 'blank': True}`; no `HideOverlay`
between the first show and the retirement. The blank returned 3.5 to 5.3 ms after the deadline in the four
scenarios, the call itself taking 0.07 to 0.10 ms on the fake.

### 2.2 A take-down asked by the client

Today [code]: `config.visible = false`, `HideOverlay`, then the event awaited 250 ms and one reading line
(sensing.cpp:217-247).

Design:
- If a picture is up: `SetOverlayRaw(blank)` as in 2.1; the return line says `call: "SetOverlayRaw"`. No event is
  awaited (no visibility change); `VREvent_ImageLoaded` is recorded if it comes. `config.visible = false`.
- If nothing is up: no call; `call: "none"`, `reason: "already_blank"`.
- The client's repeated hide (its keepalive while taken down): no call.

[ran-fake] `1702.7 ms SetOverlayRaw ... 'blank': True` and the line `hide_returned {'call': 'SetOverlayRaw',
'ok': True}`; the keepalive hide: `hide_returned {'call': 'none', 'ok': True}`.

### 2.3 A keepalive during a pause (a show request with nothing up)

Today [code]: `HideOverlay` (`visibility()` with `has_image` false, rendering.cpp:85-93), line `show_returned
{call: HideOverlay, ok: false, reason: no_image}`, then `visibility_event_missing` after 250 ms.

Design: no runtime call. Line `show_returned {call: "none", ok: false, reason: "no_image"}`; nothing is awaited,
so no `visibility_event_missing` follows. [ran-fake] Two keepalives in the pause, two such lines, no call in the
fake's log.

### 2.4 The next frame after a withdrawal

After an expiry, design = today: `SetOverlayRaw(frame)`, `ShowOverlay` from `present()` (rendering.cpp:99-101).
The `ShowOverlay` now always lands on a shown overlay (a no-change call, as on every frame today after the first).

After a take-down, today: `SetOverlayRaw(frame)` while hidden, `HideOverlay` (from `present()`), then
`ShowOverlay` at the client's show request (map 1.7). Design: the frame is held in the bridge (the payload vector is
moved, not copied; P sensing.cpp, `held`), nothing is uploaded; at the show request, which the client sends right
after the frame (observed_frames.py:648-650, "the order on the pipe is the hide, the frame, then the show"; the show at :677-682):
`SetOverlayRaw(frame)`, `ShowOverlay` (from `present()`), and the request's own `ShowOverlay`, both on a shown
overlay. A second hide request drops the held frame; an end drops it unseen.
[ran-fake] `2053.6 ms SetOverlayRaw first=3`, `2053.7 ShowOverlay`, `2053.8 ShowOverlay`; `frames_held: 1`.
The prototype's `frame_presented` line for the held frame says `visible: false`, because the loop's flag is set by
the request after it: a defect of the prototype, to be fixed (the design reports true).

### 2.5 The final end (the paced retirement)

Normal end: the client's final hide (a take-down: a blank, 2.2), then its stop packet, then `close()`.

Design, `close()`:
0. (new) If a picture is still up (an end by signal, parent death, error or runtime quit while boxes show): one
   `SetOverlayRaw(blank)`. Its result is recorded; a refusal does not stop the retirement. *Not in the
   prototype.*
0b. (new) Settle until 100 ms after the last `SetOverlayRaw` returned (`kRetireSettleAfterUploadMs`, P
   overlay_bridge.hpp; P lifecycle.cpp). No wait if the last upload is older. Under the step alarm (3 s) like every
   step.
1-4. Unchanged (lifecycle.cpp:87-174): `HideOverlay`; readings and events until confirmed or 250 ms; settle 250 ms;
   `ClearOverlayTexture`; settle 250 ms; `DestroyOverlay`; settle 250 ms; `VR_Shutdown`.

One difference in what step 1 meets: today the retirement hide usually lands on an overlay the client's final hide
already hid (in the map's trace it came 0.5 ms after that hide). In the design it is the run's first real hide
since connect, on a shown, transparent overlay, so it is confirmed by the reading or the event, not
`already_not_visible`.
[ran-fake] `2354.1 SetOverlayRaw blank`, `2454.3 HideOverlay`, `2714.7 ClearOverlayTexture`, `2964.9
DestroyOverlay`; `settle_after_upload_ms` 100.08, `hide_confirmed_by: api_reading`, settles 250.1/250.1/250.1,
`cleanup_ok` true, exit 0.

### 2.6 An end that arrives during a withdrawal

- The blank is one synchronous call; a signal only sets the stop flag (overlay_bridge.cpp:76-77). The loop ends
  after the call returns; the ImageLoaded watch is concluded at once with `watch_ended_by: "run_end"` (the
  prototype instead lets `finish_pending()` run out the 250 ms, which is harmless but slower); then 2.5.
- [ran-fake] SIGTERM 500 ms into a pause (blank already done): `HideOverlay` at once (the last upload was 496 ms
  old), then clear, destroy, shutdown paced; `status: stopped`, `cleanup_ok` true, exit 0.
- A refused blank: 4.1.

### 2.7 What is unchanged

Connect (create, input method, colour space, width, alpha 1.0 once, transform, the connect hide;
lifecycle.cpp:72-76, rendering.cpp:72-82); every frame's `SetOverlayRaw` then `ShowOverlay`; the late-upload rules
(sensing.cpp:421-445); the retirement's four steps and their settles and alarms; the cleanup watchdog; the
signals; the client's protocol (no new opcode; opcode 5 keeps its meaning to the client); the contract values.
No `SetOverlayAlpha`, `SetOverlayColor`, flag, sort order, transform, width, `ClearOverlayTexture` or
`DestroyOverlay` call is added during a run. tests/test_overlay_bridge.py:470-494's set of OpenVR calls is
unchanged (`SetOverlayRaw` and `HideOverlay` are already in it).

---

## 3. What changes (item 2)

### Native (the bridge)

- `tools/overlay_bridge.hpp`: `Withdrawal` gains `blank_ok`, `already_blank`, `blank_called_ns`,
  `blank_returned_ns`, `image_loaded_ns`, `blank_error`, `fallback_hide`, and `ok()` becomes `blank_ok ||
  already_blank`; `Overlay` gains the kept zero buffer, the last upload's size and return time, the last
  ImageLoaded time, a blank counter and a run-time hide counter; `RetirementTimes` gains `last_upload_returned_ns`,
  `settled_after_upload_ns`, and the end-blank's times; `kRetireSettleAfterUploadMs = 100`. Comments fixed
  (hpp:178-181 and the stale ones listed in map 1.10).
- `tools/overlay_bridge_rendering.cpp`: `upload()` records size and return time; `withdraw()` becomes the blank
  with the hide as fallback only; `settle_withdrawal()` watches for ImageLoaded only.
- `tools/overlay_bridge_sensing.cpp`: `note_overlay_event()` records `VREvent_ImageLoaded`;
  `visibility_request()` blanks on a hide and makes no call when nothing is up; `stream()` holds a frame during a
  take-down and takes it at the show (the frame branch moved into a lambda, `take_frame`); `expired()` treats a
  refused blank as fatal and `already_blank` as a record without a wait; `finish_pending()` concludes a blank's
  watch at once.
- `tools/overlay_bridge_lifecycle.cpp`: `close()` gains steps 0 and 0b before the unchanged hide.
- `tools/overlay_bridge_reporting.cpp`: `frame_expired` carries `withdrawn_by: "transparent_upload"`,
  `blank_called_ns`, `blank_returned_ns`, `blank_ok`, `blank_error`, `already_blank`, `image_loaded_ns`,
  `image_loaded_after_blank_ms`, `fallback_hide` (and today's `hide_*` fields only when the fallback hide ran);
  `texture_cleared` stays, false. The final report gains `blank_uploads`, `hide_calls_during_run` (should be 1:
  the connect hide; the fallback adds one), `image_loaded_events`, and in `retirement_times`
  `settle_after_upload_ms` and the end blank's times. `settle_targets_ms` stays `[250, 250, 250]`.
- `tools/hud_contract.hpp`, `overlay_frame.hpp`, `overlay_lifecycle.hpp`: no change.

### What binds it

- **The manifest and the scope record.** The checkpoint manifest pins the bridge binary, its native sources and
  every `sightcircuit` module (sightcircuit/runtime/manifest.py:59, :70-72), and the one-run record binds the
  manifest's digest and the commit (runtime/scope.py:9-14) [code, as read by the map]. So the headset needs a
  pull, a rebuild of the bridge, a new manifest and a new record, as route step 3 already says
  (live-capture.md:222-229). Nothing beyond that: the Python side changes too, but it is in the same commit.
- **The contract digest** (`kContractDigest`, hud_contract.hpp:130): unchanged. The new constant lives in
  overlay_bridge.hpp beside the other settles (hpp:58), not in the generated contract.
- **Layout digests** (`config_digest`, bound by the scope record): unchanged; no layout field (opacity included)
  changes.
- **Notices**: unchanged. The synthetic-boxes notice says "In any scheduled pause the panel must go blank within
  about a second" (card:81); a blank panel is what the design gives.

### Python, reports, template (must follow)

- `sightcircuit/observed_frames.py`: `EXPIRY_EVENT_FIELDS` (:62-66) gains the blank fields; the visibility record
  learns `call: "none"` (no event awaited) and `call: "SetOverlayRaw"` (a take-down answered by a blank, no event
  awaited), so the summary does not count them missing; `answered_no_image` (:531) keeps working; the keepalive's
  record no longer ends in `visibility_event_missing`.
- `sightcircuit/hud/synthetic_rows.py` `_stops` (:305-382): `blank_called_after_deadline_ms` (within one 20 ms
  poll) and `blank_returned_after_deadline_ms` (within 250 ms) replace `hide_called_after_deadline_ms`,
  `hide_returned_after_deadline_ms` and `settled_after_deadline_ms`; `within_bound` is redefined on them;
  `image_loaded_after_deadline_ms` is reported, not judged. `sightcircuit/hud/camera_stage.py` the same where it
  reads `frame_expired`.
- `docs/templates/camera-hud-device-report.json`, docs/reference/overlay.md, hud-runtime.md, camera-hud.md,
  docs/guides/camera-hud.md: the fields and the expectations (for example the card's "`visibility_event_missing`
  about 33" becomes about 0; "`show_requested` 40, all `answered_no_image`" stays).
- Rows L27, G9, L-D3 and the section "Stable version 1": the owner's wording, by a reviewed edit on the owner's
  word (section 4).

---

## 4. Timing, and where G9's 250 ms is measured (item 3)

**Added to the path from a deadline to the picture being gone.** Nothing before the call: the deadline is noticed
as today (on each input wait, 20 ms poll; sensing.cpp:256, :262). The call itself is one `SetOverlayRaw` of the
same size as every frame. On the fake it took 0.07 to 0.10 ms [ran-fake]. On the Frame its duration is not in the
entries I read (e110.md does not name `frames_expired_in_upload`; I did not look for upload times elsewhere). What is removed: the hide's call (5.8 microseconds on the Frame, E108)
and the wait for its confirmation (10 ms in E110). What the display does after the call returns is not known for
either design (no instrument looks at the Frame's display, e110.md:142).

**At the end** the retirement waits at most 100 ms more (only when an upload returned less than 100 ms before):
E110's 760.5 ms from hide to shutdown (e110.md:54) becomes at most about 860 ms after the stop.

**Where G9's 250 ms would be measured.** Today: from the frame's deadline (`deadline_ns`) to the hide's return
(`hide_returned_ns`) and to the runtime's first "hidden" answer (`api_hidden_ns` or `hidden_event_ns`)
(synthetic_rows.py:336-348; map 6.3). Under the design:
- from `deadline_ns` to `blank_called_ns`: within one 20 ms poll (as today's "hide called within one poll");
- from `deadline_ns` to `blank_returned_ns`, with `blank_ok` true: within 250 ms;
- `image_loaded_ns` after the deadline: reported beside them, not judged in the first version. If the device check
  shows the Frame always sends it, the owner may later make it the confirmation.
- Neither is a display time; today's fields are not either.

**Does G9's wording need restating?** Yes. G9 asks for "`hide_returned_ns` ... within 250 ms after the deadline,
`hide_ok` true and the runtime reporting the panel not visible" (live-capture.md:1305, quoted in map 6.1). Under
the design the overlay stays shown during a pause, so "the runtime reporting the panel not visible" cannot hold,
and `hide_*` are not written. A draft for the owner to word, not a proposal of wording: "a `frame_expired` record
whose transparent upload was called within one 20 ms poll of the deadline and returned OK within 250 ms after it,
and the wearer sees the boxes gone". L-D3 (live-capture.md:703) needs the same. The owner's acceptance of
2026-11-26, "at each pause the panel blank within about 1 s and seen gone" (poc-scope.md:177), reads the same
under the design.

---

## 5. Failure handling (item 4)

| Case | What the bridge does | Panel at the end |
| --- | --- | --- |
| Blank refused (an error code) | At once: today's `HideOverlay` as a fallback (so the runtime is asked to take the overlay down), then the `frame_expired` line with `blank_ok` false, `blank_error`, `fallback_hide` true and the hide's result, then the run ends (`SetOverlayRaw:<error>`); the paced retirement follows. [ran-fake] scenario `refused`: blank `ok: False`, fallback hide 0.03 ms later, retirement hide, confirmed by the reading, clear and destroy paced, `status: error`, `cleanup_ok` true, exit 1 | Retired, paced |
| Blank refused at a take-down | The same; the hide's return line says the error | Retired, paced |
| Blank at the end (step 0) refused | Recorded; the retirement goes on with its hide | Retired, paced |
| A call that hangs | As today for any hung call during a run: the stall watchdog, re-armed per loop step, ends the bridge after 5 s (`kWatchdogStallSeconds`, hpp:43; overlay_lifecycle.hpp:74-83 `_exit(124)`), without a retirement. The code says so already: "A call that never returns still requires external containment" (rendering.cpp:87). The runtime's own clean-up of a dead client's overlay is the containment; the header says only "When an application calls VR_Shutdown all overlays created by that app are automatically destroyed" (header 4280-4282), nothing about a process that dies | Not retired by the bridge (as today) |
| The runtime returns OK and ignores the blank | The bridge cannot see it. An absent `VREvent_ImageLoaded` is a hint only, if the Frame sends that event at all (unknown). Only the wearer can tell | Retired, paced |
| `VREvent_ImageFailed` after a blank | Already ends the run (sensing.cpp:179, `overlay_image_failed`); the retirement follows | Retired, paced |
| An end during a blank | 2.6 | Retired, paced |
| An end while a frame is held | The held frame is dropped, never uploaded | Retired, paced |
| An end with a picture up (signal, parent death, runtime quit, error) | Step 0 blanks it, step 0b waits 100 ms, then the unchanged retirement | Retired, paced; the picture under the hide is transparent |

Every end still goes through `close()` (overlay_bridge.cpp:160-166) and the unchanged four steps; nothing in the
design can skip them. tests/test_fixed_hud_runtime.py `test_every_end_of_a_session_retires_the_overlay_paced`
passed on the prototype for stop, EOF, SIGTERM, SIGHUP, SIGINT, SIGQUIT and a second signal [ran-fake]; only its
`fatal` case failed, because it makes the expiry fatal through a hide that stays visible, and there is no expiry
hide now (section 7).

---

## 6. The risk to SteamVR and passthrough (item 5)

**What the design asks of the compositor that today's bridge does not:**
- An upload of a fully transparent picture at each withdrawal. It is the same call, size, depth (4) and colour
  space as every frame; the bridge sends up to five a second today. A blank is only ever sent when no frame is:
  an expiry comes at least 1 s after the last frame, and a take-down is the client's answer instead of a frame
  (camera_stage.py:1123-1126, "No rows ... The tile is taken down; nothing is sent"). So uploads per second never
  exceed today's frame rate. [inference] The zero bytes are transparent whether or not the runtime treats the
  texture as premultiplied (`VROverlayFlags_IsPremultiplied`, header 4127-4128): all-zero is transparent black
  either way.
- A shown overlay through each pause (today hidden). The compositor composes a transparent quad for those seconds,
  as it already does for the transparent part of every frame during the run. E110: "Passthrough during the run and
  for 30 s after: "Unchanged: colour, steady"" with the panel up for most of the run (e110.md:58-60).
- At the end: one upload up to 100 ms before the retirement's hide (when the client's final hide or step 0 just
  blanked). E109's end was the final hide then hide, clear, destroy and shutdown within 43 microseconds
  (e109.md:60-66); E110's end was a hide, then 250 ms, clear, 250 ms, destroy, 250 ms, shutdown (e110.md:54). The
  design puts the upload before the hide, never between a hide and the end, and keeps every later step as E110 ran it.

**What it no longer asks:** every mid-run `HideOverlay` (expiry, take-down, keepalive) and every visibility change
back to shown.

**How many times, in a 100-second run:**
- The approved eight-pause synthetic run (110 s, card:68-74): today about 8 withdrawal hides, 40 keepalive hides,
  8 changes back to shown, about 135 to 140 uploads (5 Hz for about 27 s of updates [inference from the card's
  schedule]). Design: 8 blank uploads, 0 mid-run hides, 0 visibility changes, the same frame uploads.
- A camera run like E109, scaled to 100 s (22 take-downs and 21 shows in 30 s, e109.md:38): today about 73 hides
  and 70 shows, plus the expiries' hides; design about 73 blank uploads and nothing else, the expiries after a
  take-down making no call (already blank).
- The end: today hide, clear, destroy, shutdown; design: at most one blank, then the same four.

**Why I think it is safe, and what would show it is not.** The only crash on record (E109) came at an end after
much visibility cycling, and the entries do not know its cause (e109.md:110). The design removes the cycling
during the run and keeps E110's paced end. The one call it adds is the call the Frame has executed hundreds of
times per run without a logged problem (E108: "nothing logged by vrserver or vrcompositor between the bridge's
connection and its disconnect"; E110: no crash dump, same vrcompositor process, e110.md:72-75). What would show
it unsafe: a vrcompositor or vrserver line naming an overlay, texture or upload during the run or at the end; a
crash or "Compositor exited"; the wearer seeing a flash, a black or grey panel, or a change in the passthrough at a
blank; the bridge's `SetOverlayRaw` time growing at blanks. None of this can be seen in the cloud.

---

## 7. What the cloud can prove, and what only the headset can show (item 6)

### What I ran (all in P, nothing in T)

1. `bash scripts/build_overlay_bridge.sh` in P, before and after the patch: both exit 0. The patched binary's
   SHA-256 is 10f84fa1... (not comparable to T's; the map found the build not byte-reproducible across directories).
2. `blank_calls.py P S/l27w/design-free/run <scenario>` for `normal`, `loaded` (`FAKE_VR_IMAGE_LOADED=1`),
   `refused` (`FAKE_VR_SetOverlayRaw_FAIL=2`, the first blank refused) and `sigterm`, each with
   `FAKE_VR_HIDE_LAG_MS=10`. Output in `blank_calls.out`. Results quoted in sections 2 and 5. In `loaded`, the
   ImageLoaded was recorded 3.53 ms after the deadline (the fake sends it at once; it says nothing of the Frame).
3. `python -m unittest tests.test_fixed_hud_runtime tests.test_overlay_bridge` in P: "Ran 70 tests in 169.363s
   FAILED (failures=3, errors=25)" (`tests_run.out`). Expected: they are subtests of about 20 test methods that pin
   today's hide-based withdrawal (`hide_ok`, `settled_by`, the call order `HideOverlay, SetOverlayRaw, ShowOverlay,
   HideOverlay, HideOverlay`, the keepalive's `HideOverlay`, the source order in `withdraw()`). I re-ran three by
   name: the errors are `KeyError: 'hide_ok'`, and one failure is the upload count `[5, 0] != [5]` (the blank
   counted as an upload). I did not rewrite them. I ran no other test module, and never
   tests/test_frame_claude_install.py.

The prototype implements 2.1-2.4, 2.5 step 0b, 2.6 and the refusal fallback. It does not implement step 0 (blank at
an end with a picture up), the run-time hide counter, `watch_ended_by`, the immediate conclusion at an end, or the
Python and report changes; its held frame reports `visible: false` (2.4).

### Tests I would add (fake runtime, real bridge)

- `test_a_tile_is_withdrawn_by_a_transparent_upload_and_the_overlay_stays_shown`: one `SetOverlayRaw` with
  `blank: true` within 20 ms of the deadline; no `HideOverlay`; `frame_expired` with `withdrawn_by`, `blank_ok`.
- `test_no_visibility_change_between_the_first_show_and_the_retirement`: across take-downs, expiries and
  keepalives, the only `HideOverlay` calls are the connect hide and the retirement's; the fake's `visible` never
  turns false in between.
- `test_a_keepalive_in_a_pause_makes_no_runtime_call` (replacing the `no_image` hide in
  `test_show_requests_keep_an_empty_bridge_connected_and_silence_ends_it`, :800-834).
- `test_a_frame_after_a_take_down_is_uploaded_only_at_its_show_request`, and that a second hide drops it.
- `test_a_refused_transparent_upload_hides_at_once_and_ends_the_run_paced` (and at a take-down).
- `test_the_retirement_hide_waits_100_ms_after_the_last_upload` and
  `test_an_end_with_a_picture_up_blanks_it_before_the_retirement_hide` (every end: stop, EOF, each signal, error).
- `test_uploads_never_outpace_the_frames`: blanks only at take-downs and expiries, never within 1 s after a frame
  unless the client took it down.
- `test_image_loaded_is_recorded_when_the_runtime_sends_it_and_never_required`.
- `assert_nothing_shown_past_its_deadline` (tests/test_camera_hud_stage.py:1757-1787) rewritten on content: a
  "displayed spell" is visible and the last upload not blank; each ends by the deadline plus one poll plus the call.
  Its `uploads == len(sent)` (:1783) becomes `frame uploads == len(sent)`.
- tests/test_overlay_bridge.py's source-order test (:399-457): `withdraw()` calls `SetOverlayRaw` with the kept
  buffer; `HideOverlay` only in the refusal branch; no `ClearOverlayTexture`, `SetOverlayAlpha`.
- Python: the client's records and the synthetic report's stops on a recorded fake run.

### What the fake runtime must model (extension; the prototype does the first two)

- `SetOverlayRaw` logs `blank` (every alpha byte zero; a flag, no pixels kept) and keeps `content_blank`.
- `FAKE_VR_IMAGE_LOADED` sends `VREvent_ImageLoaded` after a successful upload; a `_MS` delay; an option for
  `VREvent_ImageFailed` after a blank.
- Existing per-call delays and failures (`FAKE_VR_SetOverlayRaw_DELAY_MS`, `_FAIL`) already cover a slow and a
  refused blank.

### Only the headset can show

Whether a transparent upload takes the boxes out of the wearer's view on the Frame and how soon; whether it does so
without a flash or a dark panel; whether the Frame sends `VREvent_ImageLoaded`; whether a shown, empty overlay over
long pauses changes the passthrough; whether the end (blank, 100 ms, the paced retirement) is clean; and anything
about E109's crash, which needs a camera run.

---

## 8. The device check (item 7)

**One synthetic run on the headset, no camera**, on the changed bridge, under its own one-run record. I would use
the approved card's shape (110 s, 8 pauses of 10 s; S/tcc/pause-and-camera-checks-card.md:68-74) rather than G9's
three stops, because eight pauses with the counter stopping is the strongest test of "gone, not stuck".

It must show:
- the wearer: in each of the eight pauses the boxes go within about a second ("gone"), come back at the next
  update ("back"), and never "stuck" or "faint"; no flash, dark or grey panel at a blank; passthrough unchanged
  during the run and for 30 s after; "went away, nothing else" at the end;
- the report: 8 stops, each `withdrawn_by: transparent_upload`, `blank_ok` true, called within 20 ms and returned
  within 250 ms of the deadline; `hide_calls_during_run` 1; 40 keepalives answered `call: none`; `image_loaded`
  recorded or not (either is a result); the retirement confirmed, the three settles about 250 ms,
  `cleanup_ok` true;
- SteamVR: the same vrserver and vrcompositor processes before and after, no crash dump, no line naming an
  overlay or texture.

**What the wearer is asked**: the card's instructions and questions unchanged (card:85-87, :98-106), plus one:
"At any moment, did the panel flash, go dark or grey, or did the room look different?".

**Can the first counted synthetic run (L-D3, row G9) be both?** Yes, I think so, on two conditions for the owner:
the L-D3 run takes the eight-pause shape (G9 asks for at least three stops; more stops do not weaken it) and asks
the extra question; and G9's wording is restated first (section 4). The argument for it: the design rests on two
behaviours already seen on the Frame, so the chance of a failed check is lower than for a design that needs an
unproven call; and a combined run saves one sitting on the route to a stable version. The argument against: if
the check fails, the counted run is spent and has to be repeated after a fix, and a failure would mix a design
question with G9's soak. If the owner prefers to keep them apart, the check is the approved card run itself on the
changed bridge, before L-D3. Either way it says nothing about E109's crash: that needs the first camera run.

---

## 9. Size and order of the work (item 8)

About two to three working days of a coder plus a native review, in one pull request (native, fake runtime, tests,
Python, reports), and a documents pass:
1. Fake runtime: the blank flag and ImageLoaded (prototype has both, about 11 lines).
2. Bridge: the prototype's 125 added and 51 removed lines in five native files, finished (step 0, counters,
   `watch_ended_by`, the held frame's `visible`, comments). Expect about 200 lines in all.
3. Tests: the about 20 bridge test methods that pin the hide-based withdrawal rewritten; the new tests of section 7;
   test_camera_hud_stage, test_camera_hud_command, test_box_panel_bridge, test_scope_record where they count uploads
   or hides.
4. Python: observed_frames, synthetic_rows, camera_stage; the report template.
5. Documents: overlay.md, hud-runtime.md, camera-hud.md (reference and guide); the work-order row as it will read once
   merged; G9 and L-D3 restated only on the owner's word.
6. On the owner's word: pull, rebuild, new manifest and record, the device check (section 8).

**Unproven after it**: everything in section 7's last list; the cause of E109's crash; and whether the paced end
prevents it.

---

## 10. The strongest argument against this design (item 9)

**It gives up the only confirmation the runtime offers, and puts more of the bridge's contract in play.** Today a
withdrawal is judged by the runtime's own answer: `IsOverlayVisible` false or `VREvent_OverlayHidden`, within 250 ms,
and a run ends itself if neither comes (sensing.cpp:300-308). Under the design the bridge knows only that the runtime
accepted the bytes. If the Frame's runtime returns OK and keeps drawing the old picture, nothing in the report says
so; only the wearer can. Design B (blank, then the hide) keeps that confirmation and G9's wording as it stands, and
changes far fewer tests and fields: it is the smaller, more reviewable change on the shortest route.

Beside that:
- The overlay is "up" through every pause. If the bridge dies by `SIGKILL` or the stall watchdog in a pause, the
  runtime is left with a shown overlay (transparent) instead of a hidden one, until it cleans up after the dead
  client; the header promises nothing about that clean-up.
- The take-down's held frame is new behaviour in the hottest path of the camera run: a client that ever sends a
  frame without its show would leave the panel blank (safe, but a silent loss of content the tests must pin).
- The retirement's hide now always meets a shown overlay, which the paced end has met on the Frame only after the
  client's own final hide (E110). A run like E109 ends with that hide being a real visibility change, as E109's own
  final hide was.
- If the observation shows the hide does take pictures away and the stale boxes come from something else (for
  example the runtime holding the last composed overlay picture when updates stop), a blank upload after which no
  upload follows for ten seconds could be held the same way. The counter advancing at 5 Hz proves uploads reach the
  display while they keep coming, not that the last one in a series does.

## Not known

- Whether a transparent upload removes the boxes from view on the Frame, and how soon; whether it flashes.
- Whether the Frame's runtime sends `VREvent_ImageLoaded` after `SetOverlayRaw`, and what its time means.
- How long `SetOverlayRaw` of a 512 x 512 picture takes on the Frame (not found in the entries I read).
- Whether a shown, empty overlay through 10 s pauses changes passthrough or compositor load in any visible way.
- What the runtime does with a dead client's shown overlay.
- The cause of E109's crash, and whether removing the mid-run cycling or the paced end affects it.
- Whether the header's "upper bound on data" for `SetOverlayRaw` (header 4505-4507) is near 1 MiB; the frames are
  already that size.

Side note: `git status` in my copy of T shows `deleted: tests/test_blank_withdrawal.py`, a file in T's index that is
not at HEAD c4cd8ab and not in T's working tree. I did not touch T, and this design does not depend on it; someone
should check T's index.
