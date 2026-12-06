# L27 step (3), design "transparent picture" (key design-transparent)

Written 2026-12-06. A design study for the owner's decision 4 (docs/live-capture.md:364-368). It decides
nothing. It applies only if the approved pause observation shows boxes that stay, fade or flicker in a pause
(route step 3, live-capture.md:221-229). Nothing here ran on a headset.

Paths. T = `S/l27w/tree` (main c4cd8ab; native code equal to the headset's 357b45b, per the map). P =
`S/l27w/design-transparent/tree` (my copy, with the prototype). S =
`/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad`. File:line is in T
unless it says P. Header = `T/.cache/openvr/headers/openvr.h` (SDK 2.15.6); it describes the interface, not the
Frame's SteamVR 2.19.5.

Tags: **[code]** read in the source; **[header]** quoted; **[E108] [E109] [E110]** the evidence entries;
**[ran-fake]** I ran it here on the fake runtime; **[inference]** my reading, stated by no source.

## In one paragraph

At an expiry's withdrawal, and at a take-down, the bridge first uploads a fully transparent picture of the
layout's size with the call every frame already uses (`SetOverlayRaw`, all bytes zero), while the overlay is still
visible. It then waits until 50 ms after that call (polling events every 10 ms, recording a
`VREvent_ImageLoaded` if one comes, judging nothing on it), then calls `HideOverlay` exactly as today. Whatever the
runtime keeps showing after the hide is then the empty picture. The next frame's own upload replaces it, as every
frame replaces the one before. Nothing changes in the keepalive, the next frame's calls, or the paced
retirement. No `ClearOverlayTexture`, alpha, colour or flag call is added anywhere. The compositor sees one more
upload of a size and format it already takes five times a second, and never more than about five uploads a second.

---

## 1. The calls, in order

Today's calls are from the code (rendering.cpp:83-130, sensing.cpp:217-247, :313-335, :421-445, lifecycle.cpp:87-174)
and match the fake runtime's log in the map (map.md section 1.9, [ran-fake] by the map's author). The new ones
are from my prototype, P, run on the fake runtime ([ran-fake], section 6).

### 1.1 An expiry's withdrawal (the presented tile's deadline passes)

Today: `PollNextOverlayEvent`..., `IsOverlayVisible`, `HideOverlay`, `IsOverlayVisible`, then the settle loop
(rendering.cpp:107-141).

Design:
1. `has_image = false` (as today, rendering.cpp:109).
2. Only if the texture is not already blank (`texture_blank` false; a take-down may have blanked it):
   - `PollNextOverlayEvent` until empty (so a later `ImageLoaded` is taken as the blank's own; [inference]);
   - `SetOverlayRaw(handle, zeros, W, H, 4)`, with `blank_called_ns` before and `blank_returned_ns` after. W x H is
     the layout pinned at launch: 512 x 512 on the box panel (hud_contract.hpp:24-25), 320 x 128 on the strip
     (:11-12). The buffer is a member of `Overlay`, made once, never freed during the run.
   - If the call returned OK: `texture_blank = true`, count `blank_uploads`, then look every 10 ms
     (`kWithdrawalPollMs`, overlay_bridge.hpp:47) with `PollNextOverlayEvent` until `blank_called_ns + 50 ms`
     (`kBlankSettleMs`), recording the first `VREvent_ImageLoaded`. If the upload itself took 50 ms or more, no
     wait. If the call was refused: no wait.
3. From here exactly today's withdrawal: `PollNextOverlayEvent`..., `IsOverlayVisible`, `HideOverlay`,
   `IsOverlayVisible`, the settle by a reading or event that belongs to this hide within 250 ms of the hide's
   return (rendering.cpp:110-141; sensing.cpp:300-335).

Why this order:
- **Blank before the hide, not after.** The header says a hidden overlay "doesn't need to render frames"
  (openvr.h:922, `VREvent_OverlayHidden`) and says nothing about what a hidden overlay's texture does
  ([header]; map 4.1, 4.3). If the problem is that the last picture stays in view after a hide, then a picture
  uploaded after the hide may never be drawn, and the stale one stays the last one drawn ([inference]). Uploaded
  while the overlay is visible, the blank goes through the path the bridge already uses five times a second
  ([E108]: "A megabyte update five times a second was accepted for 14 s with none replaced"). It also keeps L23's
  rule: "no texture call microseconds after a hide during a run" (rendering.cpp:123-125). The blank is before the
  hide, not after it.
- **A wait between the two.** A transparent upload and a hide 10 µs apart could reach the compositor's
  frame together. If the hide wins, the stale picture can still be the last one drawn. The design waits until
  50 ms after the blank's call. That gives the runtime a few compositor frames to load the blank and draw it while
  the overlay is visible. 50 ms is a cloud choice: the header ties no setter to a frame boundary (map 4.2), and the
  Frame's refresh rate and load time are not in any evidence entry. At 90 Hz, 50 ms is about four frames
  ([inference]: arithmetic, not a measurement).
- **What the wait does not rely on.** `VREvent_ImageLoaded` is documented as "Sent to overlays when a
  SetOverlayRaw or SetOverlayFromFile call finishes loading" (openvr.h:929). Nobody has seen the Frame send it.
  The bridge never watches for it today (map 4.3). So it is recorded (`image_loaded_ns`) and never waited on
  or judged. A runtime that never sends it changes nothing. `VREvent_ImageFailed` (openvr.h:938) already ends the
  run (sensing.cpp:179), and would do so for the blank too.
- **Why not `WaitFrameSync`.** It "will block until the top of each frame" (openvr.h:4439-4441). It is a new call
  type that the bridge has never made on the Frame, and it blocks. A fixed wait adds no new call.
- **The wait blocks the loop.** It is at most 50 ms. Input stays in the pipe, and a frame that arrives waits up
  to 50 ms. A signal sets the stop flag and is acted on after the hide (section 4). The stall watchdog (5 s,
  hpp:43) is far away.

### 1.2 A take-down asked by the client (opcode 5, visible 0)

Today: `HideOverlay` (rendering.cpp:93 through `visibility_request`, sensing.cpp:217-247). `has_image` is left
true, so a later show request with no new frame shows the old picture again (rendering.cpp:85).

Design, in `visibility_request` when `hide && has_image` (and not validation):
1. `PollNextOverlayEvent`..., `SetOverlayRaw(zeros)`, the same wait up to 50 ms after its call;
   `has_image = false`.
2. Then today's `HideOverlay`, its lines and its awaited event.

What follows from it:
- A show request before the next frame is answered `no_image` (a `HideOverlay`), as after an expiry. The client
  never sends one: it sends a show only right after a frame (observed_frames.py:675-682), and its keepalive
  repeats the hide (observed_frames.py:683-686) [code]. Three bridge tests send one anyway and will change
  (section 6.2).
- The expiry that later reaches the same tile finds `texture_blank` true. It makes no second upload, only the
  hide, as today. That is E109's pattern of an expiry about a second after a take-down (e109.md:38).
- A take-down when no image is up (the keepalive's repeated hide, or a hide after an expiry) uploads nothing.

Why the take-down too: row L27 says both make the same `HideOverlay` (live-capture.md:681). If the hide alone
leaves the picture in view, a take-down leaves a vanished object's boxes in view just the same. The narrower
option (expiries only) is in section 9.

### 1.3 A keepalive during a pause

Unchanged: the show request with `has_image` false makes one `HideOverlay`, answered `no_image`
(rendering.cpp:85-93; sensing.cpp:231-244). No upload, because no image is up. [ran-fake] in
`test_a_pause_keepalive_uploads_nothing_and_the_next_frame_replaces_the_blank_and_shows`.

### 1.4 The next frame after a withdrawal

Unchanged: `SetOverlayRaw(frame)`, then `ShowOverlay` from `present()` after an expiry (rendering.cpp:95-101).
After a take-down: `SetOverlayRaw(frame)`, `HideOverlay` (present with `config.visible` false), then `ShowOverlay`
at the client's show request. The frame's upload sets `texture_blank = false`. The frame's deadline, sequence,
`frame_presented` line and counts are as today. [ran-fake]: the log after a pause reads `SetOverlayRaw zero:true`,
`HideOverlay`, `HideOverlay` (keepalive), `SetOverlayRaw zero:false`, `ShowOverlay`.

### 1.5 The final end (the paced retirement)

Unchanged in the retirement: hide, confirmed (up to 250 ms), 250 ms, `ClearOverlayTexture`, 250 ms,
`DestroyOverlay`, 250 ms, `VR_Shutdown` (lifecycle.cpp:87-174). `blank_tile()` refuses to run once
`retirement_attempted` is set, as `upload()` does (rendering.cpp:96).

What changes before it: the client's final hide (observed_frames.py:651-664) is an ordinary take-down. If a tile is
up, it now blanks first. A normal end therefore reads: `SetOverlayRaw(zeros)`, up to 50 ms, `HideOverlay` (the
client's), `HideOverlay` (the retirement's, about 0.5 ms later in the map's trace), then the paced steps.
[ran-fake] in `test_the_clients_final_hide_blanks_then_the_retirement_is_unchanged`. An end without the client's
hide (a signal, the parent's death, an error, the 10 s silence) goes straight to the retirement, as today, with
no blank. I chose not to add a blank to the retirement itself: it is the part that runs in the crash's
neighbourhood (E109), and E110 validated it once as it is.

### 1.6 An end that arrives during a withdrawal

- A signal during the blank's upload or wait: the flag is set (overlay_bridge.cpp:76-77); `withdraw()` finishes
  (the wait, then the hide); `read_exact` then sees `stopping` (sensing.cpp:255) and throws; `finish_pending`
  gives the hide the rest of its 250 ms bound (sensing.cpp:350-359, :451-457); then the retirement. The hide is
  never skipped. [ran-fake] `test_a_signal_during_the_blanks_settle_still_hides_and_retires_paced` (SIGTERM about
  25 ms into the wait: blank, hide 50 ms after the blank's call, one `frame_expired` line, status `stopped`,
  paced retirement).
- A stop packet cannot be read while the loop is in `withdraw()` (one thread). It is read after, and the end is
  today's.
- The parent's death arrives as a signal (`PR_SET_PDEATHSIG`, overlay_bridge.cpp:90-94): the same as above.
- SIGKILL: as today, nothing of the bridge runs.

### 1.7 What is unchanged

The keepalive; the next frame's calls; every hide's bookkeeping and its 250 ms settle; the `frame_expired` line's
existing fields (`texture_cleared` stays false); the paced retirement; the placement (one `SetOverlayAlpha` with
the contract's opacity, one width, one transform); the protocol (no new opcode or value); the validation mode
(nothing is uploaded there); the client's packets.

## 2. What changes, file by file

From the prototype (P, `S/l27w/design-transparent/prototype.patch`, 276 lines added, 5 removed), then what a full
change adds.

Bridge (native):
- `tools/overlay_bridge.hpp`: `kBlankSettleMs = 50` beside the retirement settles (hpp:58); `struct Blank`
  (attempted, ok, called, returned, image_loaded, error); `Withdrawal::blank`; `Overlay::texture_blank`,
  `blank_uploads`, `blank_pixels`, `blank_tile()`; the extra `Blank*` argument of `emit_visibility_returned`. The
  stale comment at hpp:178-181 (says the withdrawal clears the texture) is rewritten.
- `tools/overlay_bridge_rendering.cpp`: `upload()` sets `texture_blank = false` (rendering.cpp:95-98);
  new `blank_tile()`; `withdraw()` calls it before its poll and hide (rendering.cpp:107-113).
  In the full change the blank's width and height are handed to `Overlay` by `main` from the pinned layout:
  my prototype reads `layout_in_force(StreamMode::FixedHud)` inside the rendering unit, and
  `tests/test_overlay_bridge.py` forbids `StreamMode::FixedHud` in that unit (it failed, section 6.2).
- `tools/overlay_bridge_sensing.cpp`: in `expired()`, a refused blank is fatal after its hide, like a refused hide
  (sensing.cpp:328-332); in `visibility_request()`, the take-down blanks and sets `has_image = false` before
  `visibility()` (sensing.cpp:230-238), and a refused blank ends the run after the hide and its line; the
  report's `blank_uploads` beside `visibility_events_missing` (sensing.cpp:343). The stale comment at
  sensing.cpp:291-292 is rewritten.
- `tools/overlay_bridge_reporting.cpp`: `frame_expired` gains `blanked`, and when blanked `blank_called_ns`,
  `blank_returned_ns`, `blank_ok`, `blank_error` (on a refusal), `image_loaded_ns` (or null), `blank_settle_ms`
  (50). `hide_returned` of a take-down gains the same blank fields. In the full change `closed_report` also gets
  `blank_uploads: 0` (reporting.cpp:58-68).
- `tools/overlay_frame.hpp`, `tools/hud_contract.hpp`, `overlay_lifecycle.hpp`, `overlay_bridge.cpp` (apart
  from handing the size), `overlay_bridge_lifecycle.cpp`: no change. The retirement is untouched.

Names in the report and the log: "blank" (`blank_*`, `blank_uploads`, `blanked`). It is never called a frame: no
`frame_presented` line, no deadline commit, not in `frames_received`, `frames_submitted` or
`observed_frames_received`. `has_image` stays false, so nothing can show it.

Fake runtime:
- `tests/fixtures/fake_vrclient.cpp`: each `SetOverlayRaw` log line gains `zero` (every byte 0), so a test tells
  the blank from a frame; `FAKE_VR_IMAGE_LOADED_MS` hands out `VREvent_ImageLoaded` that long after each upload
  (none by default, because the Frame has never been seen to send it). Done in the prototype. `FAKE_VR_SetOverlayRaw_FAIL`
  and `_DELAY_MS` already exist (fake_vrclient.cpp:5-6).
- Still not modelled (and cannot be): what is displayed. The fake's `textured` flag is read by nothing
  (map 5.1).

Python client and reports (needed, not in the prototype):
- `sightcircuit/observed_frames.py:62-66` `EXPIRY_EVENT_FIELDS`: add the blank fields. Without that the client
  drops them [code, map 7].
- `sightcircuit/hud/synthetic_rows.py:62-63, :330-382`: today a stop counts `within_bound` only if the hide was
  called within 20 ms of the deadline (`HIDE_CALLED_WITHIN_MS = POLL_MS`). Under this design the hide is called
  about 50 ms after the deadline, so every stop would fail G9's driver as written. The stop summary must measure
  the start of the withdrawal from `blank_called_ns` when `blanked` is true (else `hide_called_ns`). It must also
  carry `blank_ok`, `blank_returned_after_deadline_ms`, `image_loaded_ns` and the blank's own duration. See
  section 3.
- `docs/templates/camera-hud-device-report.json` (the `stops` blocks at :475 and the like): the new keys.
- `tests/test_camera_hud_stage.py`, `tests/test_camera_hud_command.py`, `tests/test_scope_record.py`: the helpers
  that count every `SetOverlayRaw` as one sent frame (map 5.2) must count only `zero: false` uploads.
- Documents: docs/reference/overlay.md (the withdrawal at :296-310, the retirement section unchanged),
  hud-runtime.md, box-panel.md, camera-hud.md (stop fields at :857), docs/guides/camera-hud.md:364-365, the
  completion note. Rows L27 and G9 are the owner's wording (section 3).

What a scope record, manifest or digest binds:
- The manifest pins the bridge binary, its native sources and every `sightcircuit` module
  (runtime/manifest.py:59, :70-72; map 7). The scope record binds the manifest's digest and the commit
  (runtime/scope.py:9-14). So, as for any change, the headset needs a new commit of main, a pull, a rebuild of
  the bridge, a new manifest and a new one-run record. That is more than a rebuild of the bridge alone, because
  the Python stop summary changes too. Route step 3 already says this (live-capture.md:222-229).
- The HUD contract digest (`kContractDigest`, hud_contract.hpp:130) does not change if `kBlankSettleMs` stays in
  overlay_bridge.hpp, as the retirement settles do. I recommend that. Layout digests (`config_digest`, bound by
  the record as `hud_config_sha256`) do not change, because no layout field changes.
- The notices pinned sentence for sentence (poc-scope.md:175-176) do not need to change: "the panel must go
  blank within about a second" is still the promise.

## 3. Timing and row G9

### 3.1 What is added between the deadline and the picture going

Today, from the deadline: notice (at most one 20 ms poll; E110: 12.61 ms), hide called (E110: 12.864 ms), hide
returned (microseconds), first hidden answer (E110: 22.977 ms after the deadline, e110.md:52) [E110].

Design, from the deadline:
1. notice: unchanged (at most 20 ms);
2. blank called at once (about 12.9 ms on E110's figures);
3. blank returns after the upload. Its cost on the Frame **is not known**. No entry records an upload's duration.
   The weak bounds: E108 ran 1 MiB at 5 Hz for 14 s "with none replaced", and E110 presented 135 frames with
   none expired inside an upload [E108, E110]. On the fake the strip's blank returned in about 0.09 ms
   [ran-fake]; that says nothing about the Frame;
4. hide called at `max(blank_called + 50 ms, blank_returned)`: about 63 ms after the deadline if the upload takes
   under 50 ms;
5. first hidden answer about 10 ms after the hide (E110's 10.1 ms): about 73 ms after the deadline.

So the design adds about 50 ms (or the upload's cost, if longer) before the hide. On E110's numbers the hide
returns and is confirmed about 73 ms after the deadline, inside 250 ms with about 175 ms to spare. If the Frame's
1 MiB upload took longer than about 225 ms, G9 would fail. The device check measures this (section 7).

The picture going empty, if the blank works at all, happens somewhere between the blank's return and the hide. No
software time is a display time (hpp:248-251), and nothing here changes that.

### 3.2 Where G9's 250 ms would be measured

Today the report measures, from the deadline: hide called within one poll (20 ms), hide returned within 250 ms,
and the first hidden reading or event within 250 ms (synthetic_rows.py:330-348; map 6.3).

Proposal (the owner's decision; the wording is the owner's):
- **From:** the frame's deadline (1,000 ms after the last frame's observation), unchanged.
- **The start clause:** "the withdrawal began within one 20 ms poll of the deadline". That is `blank_called_ns`
  (or `hide_called_ns` for a stop whose tile was already blank; on the synthetic boxes that never happens,
  because a synthetic stop is not a take-down, synthetic_rows.py:7-9).
- **To:** unchanged. `hide_returned_ns` and the runtime's first hidden answer (`api_hidden_ns` or
  `hidden_event_ns`) each within 250 ms after the deadline, with `blank_ok` and `hide_ok` true. The blank's return
  always comes before the hide's call, so "both steps done" is the hidden answer, as today.
- New report fields: `withdrawal_called_after_deadline_ms` (from `blank_called_ns`),
  `blank_returned_after_deadline_ms`, `blank_ms` (its duration), `blank_ok`, `image_loaded_after_blank_ms` (or
  null). The existing `hide_called_after_deadline_ms` stays as a record, no longer judged against 20 ms.

**Does the row need restating? Yes.** Row G9 (live-capture.md:1305) and row L-D3 (:703) say "whose hide was called
within one 20 ms poll of the deadline". Under this design the hide is called about 50 ms after the deadline, so the
row as written would fail every stop. This is true of any design that puts any call before the hide, because the
notice alone takes up to 20 ms. A sketch of the wording, for the owner to accept, change or refuse: "at each of three
stops a `frame_expired` record whose withdrawal began (the transparent picture's upload called) within one 20 ms
poll of the deadline, whose `hide_returned_ns` and first hidden answer are within 250 ms after the deadline, with
`blank_ok` and `hide_ok` true, and the wearer sees the panel gone". The owner's acceptance of 2026-11-26 ("at each
pause the panel blank within about 1 s and seen gone", poc-scope.md:177) is not affected.

## 4. Failure handling

The bridge must never leave a panel up and must always end with the paced retirement. In every case below the hide
is still called and the retirement runs, except a call that never returns, which is today's limit too.

| Case | What the bridge does | Proven where |
| --- | --- | --- |
| Blank refused (`SetOverlayRaw` returns an error) | No wait. The hide is called at once, the `frame_expired` line is written with `blank_ok: false`, `blank_error`, then the run ends `SetOverlayRaw:<error>`, exit 1, paced retirement. At a take-down: the hide is called, the `hide_returned` line carries `blank_ok: false`, then the same end. Reason: a refused blank means the stale picture may stay; fail closed, as every refused call does (rendering.cpp:93) | [ran-fake] `test_a_refused_blank_still_hides_writes_its_record_and_ends_the_run_paced` (fake: `FAKE_VR_SetOverlayRaw_FAIL=2`; hide 0 to 5 ms after the refusal; status `error`; retired, paced) |
| Blank slow (returns late) | No added wait after a slow upload: the hide is called as it returns. The record keeps both times, and G9's driver judges the hide's return against 250 ms | [ran-fake] `test_a_slow_blank_is_followed_by_its_hide_at_once` (120 ms delay; hide called under 5 ms after the return) |
| Blank never returns | The stall watchdog (5 s, re-armed per loop step, hpp:43, sensing.cpp:254) writes its line and `_exit`s (overlay_lifecycle.hpp:74-83). No retirement can run while a call is blocked in the runtime. The same holds today for a hung frame upload or a hung hide: "A call that never returns still requires external containment" (rendering.cpp:87). What the runtime does with a dead client's overlay is not in the header (it says only that `VR_Shutdown` destroys an app's overlays, openvr.h:4280-4282). New exposure: one more call that can hang, and it comes before the hide | Not provable here beyond today's watchdog tests |
| Runtime ignores the blank (returns OK, keeps the old picture) | Undetectable by the bridge. The hide still follows, so the panel is no worse than today. `image_loaded_ns` null is recorded and not judged, because the Frame may never send the event. Only the wearer can tell | Only the headset |
| `VREvent_ImageFailed` after the blank | The run ends `overlay_image_failed` (sensing.cpp:179) at the next event read, then the paced retirement. In the prototype the blank's wait reads events without acting on them; the hide follows within 50 ms, and `events()` then throws. In the full change the wait should end at once on `ImageFailed` and hide | Not yet tested (the fake has no `ImageFailed`); a test to add |
| Hide refused after a good blank | As today: line, then `HideOverlay:<error>` (sensing.cpp:328-332). The panel holds the blank, if the runtime drew it | Today's tests |
| Signal, stop, parent's death during the blank | Section 1.6 | [ran-fake] SIGTERM case |
| Hide never confirmed | As today: `overlay_visible_after_hide` after 250 ms, paced retirement | Today's tests |

## 5. The risk to SteamVR and passthrough

### 5.1 What the evidence says

- E109: SteamVR's compositor died with SIGBUS in its render thread about 100 ms after a close that hid, cleared,
  destroyed and disconnected within 43 µs. The run had cycled 22 hides, 21 shows and 6 clears (e109.md:60-71,
  :85-88). "Not shown: the cause of the compositor's crash" (e109.md:110). No log line names an overlay, texture or
  buffer (e109.md:73-74).
- E108: the same bridge, a 30 s synthetic run, 1 MiB at 5 Hz for 14 s, one clear at an expiry, a fast close; the
  compositor carried on [E108].
- E110: today's bridge, 135 uploads, one withdrawal hide, one keepalive hide, the client's hide, the paced
  retirement; the compositor carried on, passthrough "Unchanged: colour, steady" [E110]. "That does not show that
  it prevents E109's crash" (e110.md:109-110).
- Header: `SetOverlayRaw` has "an upper bound on data that can be sent" (openvr.h:4505-4506), value not given.
  Third-party reports describe it "freezing after about 200 updates" (live-capture.md:1375); E81 ran 400 updates
  cleanly (ibid.).

### 5.2 What the design asks that today's bridge does not

1. **More uploads, of the same kind.** The same call, size (1 MiB on the box panel) and format as every frame. The
   only differences are that every byte is zero and that the buffer is a long-lived member, not a per-packet
   vector (sensing.cpp:370). It asks for no new call type, no texture release, and no alpha, colour or flag change.
2. **An upload 50 ms before a hide.** Today an expiry's hide comes about 1 s after the last upload. A take-down's
   hide comes at least a frame period (about 200 ms) after a frame (E109: "the last frame had been shown 200 ms
   before the end", e109.md:85-86). Under the design the gap from the last upload to the hide is about 50 ms.
3. **At a normal end: an upload about 50 ms before the client's hide**, about 0.5 ms before the retirement's hide,
   and at least about 500 ms before the retirement's clear (250 ms bound or less plus the 250 ms settle).

How many, in a 100-second run:
- Synthetic L-D3 (G9: at least 75 s, three stops): 3 blanks + 1 at the final hide = 4 more uploads beside at
  least 375 frames (about 1%).
- The pause observation's shape (8 stops, 110 s): 8 + 1 = 9 beside about 140 frames (about 6%).
- A camera run like E109 (22 take-downs and 6 expiries in 30 s, all 6 expiries after a take-down): about 73
  blanks in 100 s beside about 317 frames (about +23%). The expiries add none, because the tile is already blank.
  The hides and shows do not change in number.

Peak rate: in the camera path a take-down happens instead of a frame in that 200 ms slot (a result with no rows
sends no frame, camera_stage.py:1123-1126). So uploads never exceed the rate already run, about 5 a second
([inference] from the client's flow; a frame queued during the blank's 50 ms wait goes out after it).

### 5.3 Why I think it is safe, and what would show it is not

For: it adds nothing the compositor has not already done hundreds of times on the Frame (E108, E110). It adds no
clear during a run, which is the step L23 removed for its closeness to a hide. It leaves the paced retirement
exactly as E110 ran it. It keeps the upload rate at or under the rate the runs already used.

Against, honestly: the crash's cause is not known. If the cause is something about uploads near a hide or near
a disconnect, the design moves an upload closer to both (point 2 and point 3). If the cause is a count of raw
updates (the third-party reports), the design adds up to about 23% more in a camera run. Neither can be told from
E109's logs.

What would show it is not safe: a compositor crash, a "Compositor exited" line, a core file or a session restart
during or after the device check (as in E109); any change in passthrough during the run or its 30 s watch (the
standing rule then stops the camera track); `VREvent_ImageFailed` or a refused `SetOverlayRaw`; a blank's
duration far beyond a frame's. The first camera run on the changed bridge (L-D4) is the first time the rate of
blanks is high. That is the run that would show a count- or rate-dependent effect, and only under its own record.

## 6. What the cloud can prove, and what it cannot

### 6.1 What I ran (all in P; nothing in T; `tests/test_frame_claude_install.py` never run)

1. `cp -a S/l27w/tree S/l27w/design-transparent/tree`; the edits of `prototype.patch`;
   `bash scripts/build_overlay_bridge.sh` in P: built (twice; the second time after setting the wait's look to
   10 ms).
2. `python -m unittest tests.test_blank_withdrawal` (my new module, in P): "Ran 8 tests ... OK", twice (10.1 s and
   10.3 s). The eight:
   - `test_an_expiry_uploads_the_blank_while_visible_then_hides_after_the_settle`: the log is `HideOverlay,
     SetOverlayRaw(zero:false), ShowOverlay, SetOverlayRaw(zero:true, visible:true), HideOverlay, HideOverlay`;
     the blank is called within a poll of the deadline (plus this host's margin); the hide comes at least 50 ms
     after the blank's call; the hide's return and the first hidden reading are within 250 ms of the deadline;
     one `frame_presented`, `blank_uploads` 1, `frames_received` 1; `image_loaded_ns` null; retired paced.
   - `test_the_first_image_loaded_after_the_blank_is_recorded_not_judged` (with `FAKE_VR_IMAGE_LOADED_MS=5`).
   - `test_a_pause_keepalive_uploads_nothing_and_the_next_frame_replaces_the_blank_and_shows`.
   - `test_a_take_down_blanks_before_its_hide_and_its_expiry_and_keepalive_do_not_blank_again` (and a show
     request with no new frame is answered `no_image`).
   - `test_a_refused_blank_still_hides_writes_its_record_and_ends_the_run_paced`.
   - `test_a_slow_blank_is_followed_by_its_hide_at_once`.
   - `test_a_signal_during_the_blanks_settle_still_hides_and_retires_paced`.
   - `test_the_clients_final_hide_blanks_then_the_retirement_is_unchanged`.
3. The existing modules on the prototype, to see what the change meets:
   `python -m unittest tests.test_fixed_hud_runtime tests.test_overlay_bridge tests.test_box_panel_bridge`:
   "Ran 121 tests ... FAILED (failures=22)"; `python -m unittest tests.test_camera_hud_stage`: "Ran 49 tests ...
   FAILED (failures=7, errors=3)" (output in `S/l27w/design-transparent/camera_hud_stage.out`). I read each kind of
   failure. All are pins of today's behaviour that the design changes on purpose:
   - call-order and upload-count pins (an extra `SetOverlayRaw` with `first` 0): for example
     test_fixed_hud_runtime.py:170, the retransmission test's `[5]`, the box panel's "five updates" and
     "megabyte in flight" tests, and test_camera_hud_stage.py's `assert_nothing_shown_past_its_deadline` (IndexError:
     it counts every upload as a sent frame, map 5.2);
   - a show request after a take-down with no new frame, which today shows the old picture again
     (`test_each_visibility_request_says_when_its_api_reading_turned...` in two modules, and
     `test_a_hide_request_written_behind_a_megabyte_is_carried_out_once_the_frame_is_up`);
   - the source pin that forbids `StreamMode::FixedHud` in the rendering unit
     (`test_expiry_is_reported_supported_by_validation_and_the_fixed_hud_only`). The full change hands the size in
     from `main` (section 2).
   None of these failures was a crash, a hang, a missing retirement or a panel left visible. I did not run
   test_camera_hud_command, test_scope_record or test_hud_box_panel on the prototype.
   Timing: the machine is shared. None of my eight tests failed in either run.

### 6.2 What a full change must add or change in the tests

- Keep the eight tests above. Add: `ImageFailed` during the blank's wait (the fake must learn to send it on
  request, for example `FAKE_VR_IMAGE_FAILED=n`); a blank that hangs past the stall watchdog (`_DELAY_MS` of
  6000; expect the watchdog line and exit, as for a hung frame upload today); the box panel's 1 MiB blank
  (512 x 512, `zero: true`); the blank's buffer never moves into a report (`FAKE_VR_RAW_DUMP` of the last upload
  is all zeros, test only).
- `tests/test_overlay_bridge.py:446-453`: the statement order of `withdraw()` with `blank_tile()` first, still no
  `ClearOverlayTexture`. `:470-494` (the set of OpenVR calls) needs no change: `SetOverlayRaw` is already in it.
- The pins of 6.1 rewritten so that "uploads" means `zero: false`, and the take-down pins expect `no_image` for a
  show with no new frame.
- The Python side: the stop summary's new start clause and fields, `EXPIRY_EVENT_FIELDS`, the template, the
  command tests' expected keys.

### 6.3 What only the headset can show

Whether the blank empties the picture on the Frame, and how soon. Whether the hide following 50 ms later removes
anything more. Whether the blank works on a visible overlay as the design assumes. The Frame's 1 MiB upload cost.
Whether the Frame sends `VREvent_ImageLoaded`. Whether the extra uploads, and the upload 50 ms before a hide or the
end, touch the compositor's stability. The fake runtime "displays nothing and talks to no device"
(fake_vrclient.cpp:2).

## 7. The device check

One synthetic run, no camera, on the box panel, on the rebuilt bridge under a new one-run record. The pause card's
shape suits it (`camera_hud --synthetic-boxes --seconds 110 --stops 8 --stop-seconds 10`,
S/tcc/pause-and-camera-checks-card.md:68-74), or G9's at least 75 s with three stops.

The report must show:
- at each stop a `frame_expired` with outcome `hidden`, `blanked` true, `blank_ok` true, `hide_ok` true, settled
  by `api_reading` or `hidden_event`, `texture_cleared` false;
- the withdrawal began (blank called) within 20 ms of the deadline; hide returned and first hidden answer within
  250 ms of it;
- the blank's own duration on the Frame (`blank_returned_ns - blank_called_ns`), and whether `image_loaded_ns`
  came. This is the first upload cost measured on the Frame;
- `blank_uploads` = stops + 1 (the final hide); the keepalives answered `no_image` with no upload; nothing
  presented past its deadline; `cleanup_ok`, the paced retirement's times as in E110;
- SteamVR: no crash dump, no "Compositor exited", the same vrserver and vrcompositor processes before and after
  (as e110.md:72-75 recorded).

The wearer is told beforehand what the card already says (card:85-87: "gone", "back", "stuck" with the number,
"faint"). Afterwards the wearer is asked at once, word for word: did the boxes go in every pause; could you see any
box or name while they were away (nothing, some, faint, as before); did the number ever stop while boxes showed; at
the end, did the panel go away, and was anything left; passthrough during and 30 s after. The seven questions of
card:98-106 cover these.

Can the first counted synthetic run (L-D3, G9's run) be both the change's check and G9's run? **Yes, I recommend
it, on three conditions:** (a) the owner restates G9's and L-D3's start clause first (section 3.2), or the run
fails G9 on paper whatever the wearer sees; (b) L-D3's wearer instructions add the card's call-outs and the "any box
or name while away" question (today L-D3 asks only "Did the panel go blank in each pause?",
display_guide.py:77), which is the owner's wording; (c) the owner accepts that if the blank does not work, the one
run fails both and the next design needs another commit and sitting. A separate check would be the same run in
every respect except the counting, so it would only buy the option of not counting a run that works. Both runs
take three or more stops, no camera, and the 30 s watch. Against merging: L-D3 asks for at least 375 updates and
the right-way-up questions too, so a wearer has more to attend to in one run.

What one run cannot tell: whether the blank or the hide removed the picture. If the boxes go, either did, and the
acceptance needs only that they go. If they stay, the blank failed.

## 8. Size and order of the work

1. Bridge (about 80 lines in four units; the prototype is most of it): hand the size in from `main`, end the
   wait on `ImageFailed`, `closed_report`'s counter, rewrite the stale comments (hpp:178-181, sensing.cpp:260,
   :291-292, overlay_frame.hpp:59-61, reporting.cpp:120).
2. Fake runtime (about 20 lines): `zero`, `IMAGE_LOADED_MS` (done), and `ImageFailed` on request.
3. Tests: the new module (about 10 tests), and about 25 rewritten assertions across test_fixed_hud_runtime,
   test_box_panel_bridge, test_overlay_bridge, test_camera_hud_stage, test_camera_hud_command and, if they pin the
   last calls with uploads, test_scope_record and test_hud_box_panel.
4. Python: `EXPIRY_EVENT_FIELDS`, the stop summary in synthetic_rows.py, the template.
5. Documents: overlay.md, hud-runtime.md, box-panel.md, camera-hud.md and the guide, the card, the completion note;
   rows G9, L-D3 and L27 only by the owner's reviewed edit.
6. Review (the project reviews native changes several times; L23 took four), CI on x86_64 and ARM64, merge, then on
   the owner's word: pull, rebuild, new manifest and record, the device check.

Roughly one to two days of coding and tests, then the review rounds. The size is set by the review, not the code.

What stays unproven after it: whether the blank empties the picture (until the device check); the crash's cause;
whether the paced retirement prevents E109's crash; any display time; the rate of blanks in a camera run (until
L-D4); the upper bound of `SetOverlayRaw`.

## 9. The strongest argument against this design

It is a guess about a runtime we cannot see, and it only works if the reason the picture stays is one that a new
picture can fix. If the Frame's compositor keeps showing a hidden overlay's last composited image, the blank helps,
but only if it was drawn before the hide. 50 ms is my guess at "drawn", not a measurement. If the runtime holds the
texture and never redraws a static layer (for example, only on its own schedule), or if the hide freezes whatever
layer was last submitted, an upload 50 ms earlier may never be composited. Then the design changes nothing that the
wearer sees, and costs a native change, a review, a rebuild, a G9 restatement and a sitting. One synthetic run
cannot tell "the blank did it" from "the hide did it" or "the wearer missed it" (E110's own caveat,
e110.md:132-143). It also moves an upload close to every hide and close to the end, which is the neighbourhood of
E109's unexplained crash. And it adds about 23% more raw uploads in a camera run, against third-party reports of a
raw-upload freeze. An alpha-zero design asks the compositor for a different thing (a quad property, not a
texture) that may take effect without a new texture load. Against that, alpha 0 is a new call during a run whose
effect on a hidden overlay, and on the next show, is equally unknown (map 8.4). The narrower variant of this
design (blank at expiries only, not take-downs) would cut the camera-run cost to nearly zero. But it would leave a
taken-down panel's stale boxes in view if the hide alone fails, so I did not choose it. The owner may prefer it
for the synthetic runs and the acceptance, deferring take-downs to L-D4.

## Not known

- Whether a transparent `SetOverlayRaw` on a visible overlay empties the picture on the Frame, and how soon.
- Whether 50 ms between the blank's call and the hide is enough for the compositor to draw it, or more than needed.
- The Frame's 1 MiB `SetOverlayRaw` duration; no entry records an upload's duration.
- Whether the Frame sends `VREvent_ImageLoaded` at all, and whether it means drawn or only loaded.
- Whether the hide that follows the blank removes anything more, or brings anything back.
- The cause of E109's SIGBUS, and so whether an upload about 50 ms before a hide or the end, or about 23% more
  uploads in a camera run, raises that risk.
- What the runtime does with a client's overlay when the client dies with a call blocked (the stall-watchdog
  case).
- The bound on `SetOverlayRaw` data, and how long the runtime reads the buffer after return.
- Whether the third-party raw-upload freeze applies to the Frame at L-D3's and L-D4's counts.
