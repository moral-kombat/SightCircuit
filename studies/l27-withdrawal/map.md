# L27 withdrawal: the map of facts (key "map")

Written 2026-12-06 for the designers of row L27's step (3). It designs nothing.

Paths. T = `S/l27w/tree` (main c4cd8ab, read only). M = `S/l27w/map/tree` (my copy, built there).
S = `/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad`.
File:line references are to T; the native files are the same at 357b45b (the headset's build): I ran
`git diff --stat 357b45b HEAD -- tools/overlay_bridge* tools/overlay_*.hpp tools/hud_contract.hpp` and it
printed nothing.

Tags used on every claim:
- **[code]** read in the source, with file:line.
- **[header]** quoted from OpenVR's header `T/.cache/openvr/headers/openvr.h` (SDK 2.15.6, commit 0924064,
  `IVROverlay_028`, lines 18-20 and 4596). The headset runs SteamVR 2.19.5 (E108), package
  `r26931722+6968e2a5-1` (E110): the header describes the interface, not that runtime's behaviour.
- **[inference]** my reading, not stated by any source.
- **[E108] [E109] [E110]** the evidence entries (device reports relayed by the Frame manager; "Nothing in this
  record was verified from the cloud", each entry says).
- **[doc]** a project document.
- **[ran-fake]** something I ran here on the fake runtime (no display, no device).

## What I ran, and what I only read

Ran (all in M, nothing in T):
1. `bash scripts/build_overlay_bridge.sh` in M: exit 0 ("Building sightcircuit-overlay-bridge against OpenVR
   0924064..."). The built binary's SHA-256 (702866e9...) differs from the one in T's artifacts (ee95fcb4...);
   the build is not byte-reproducible across directories [ran-fake]. Not investigated.
2. `S/l27w/map/pause_calls.py` (my script, outside the tree) against the fake runtime with
   `FAKE_VR_HIDE_LAG_MS=10` (a hide takes effect 10 ms after it returns, about E110's figure) and
   `FAKE_VR_LOG_QUERIES=1`: a frame, its expiry, two show requests in the pause (the keepalive's), the next frame,
   a take-down, a frame and its show request, the final hide and the stop. Output in `S/l27w/map/pause_calls.out`.
   The call sequence is quoted in section 1.9.
3. `python -m unittest tests.test_fixed_hud_runtime tests.test_overlay_bridge` in M: "Ran 70 tests in
   155.839s OK". Nothing else; tests/test_frame_claude_install.py was not run in any form.

Read only: everything else below.

---

## 1. What the bridge does today

### 1.1 The one overlay and its state [code]

- One overlay per process: `vr::VROverlayHandle_t handle` (tools/overlay_bridge.hpp:121). Key
  `sightcircuit.replay.<pid>`, name "SightCircuit replay" (tools/overlay_bridge_lifecycle.cpp:72-73).
- Visibility state the bridge keeps (overlay_bridge.hpp:122-148):
  - `has_image`: true from a presentation (`present()`, overlay_bridge_rendering.cpp:99-101) until a withdrawal
    (`withdraw()` sets it false, rendering.cpp:109).
  - `config.visible`: the last visibility request (opcode 5) received; set at sensing.cpp:230
    (`config.visible = !hide;`). Starts true for `--fixed-hud` (`hud_settings()` / `layout_settings()` return
    `visible=true`, rendering.cpp:58-67). An expiry does not change it; a take-down sets it false until the next
    show request.
  - The record of outstanding calls (`outstanding`, `latest_hide_seq`, `latest_hide_api_ns`,
    `latest_hide_event_ns`, `last_show_seq`, `known_visible`, `readings_caught_up`, `owed_*_events`), used so that
    only a reading or event that belongs to a hide settles it (hpp:127-146; sensing.cpp:77-146).
  - `withdrawal_pending` (hpp:148), `retirement_attempted` (hpp:123), `retirement_times` (hpp:125, struct at
    hpp:61-71).
- No state is kept for alpha, colour, flags or the texture's content. `config.alpha` holds the placement's value
  (hpp:73-77) and is used only in `configure()`. The bridge keeps no copy of the pixels after `SetOverlayRaw`
  returns: the frame buffer is the packet payload, a local `std::vector` in `stream()` (sensing.cpp:370).

### 1.2 Where each overlay property is set, and how often [code]

| Call | Where | How often in `--fixed-hud` |
| --- | --- | --- |
| `CreateOverlay` | lifecycle.cpp:73 | once, at connect |
| `SetOverlayInputMethod(None)` | lifecycle.cpp:74 | once |
| `SetOverlayTextureColorSpace(Gamma)` | lifecycle.cpp:75 | once |
| `SetOverlayWidthInMeters` | rendering.cpp:77 (in `configure`) | once: `configure` is called from `init` (lifecycle.cpp:76) and from a settings packet (sensing.cpp:377), which `--fixed-hud` refuses before reading it (`fixed_hud_refuses_settings`, overlay_frame.hpp:84) |
| `SetOverlayAlpha(s.alpha)` | rendering.cpp:78 | once, value `kHudOpacity` or the layout's `opacity`, both 1.0 (hud_contract.hpp:18, :31) |
| `SetOverlayTransformTrackedDeviceRelative(HMD, x, y, -distance)` | rendering.cpp:79 | once (head-fixed) |
| `HideOverlay` / `ShowOverlay` via `visibility()` | rendering.cpp:83-94 | at connect (end of `configure`, has_image false, so a hide), at every presentation, at every visibility request |
| `HideOverlay` in `withdraw()` | rendering.cpp:115 | at every expiry withdrawal |
| `HideOverlay` in `close()` | lifecycle.cpp:109 | once, at the end |
| `SetOverlayRaw(w, h, 4)` | rendering.cpp:97 (`upload`) | once per presented frame (5 Hz in the runs) |
| `ClearOverlayTexture` | lifecycle.cpp:146 | once, in the retirement only |
| `DestroyOverlay` | lifecycle.cpp:154 | once, in the retirement only |
| `IsOverlayVisible` | sensing.cpp:128 (`read_visible`) | many: before and after each withdrawal hide, each 10 ms while one settles, on every poll after a visibility request, in the retirement |
| `PollNextOverlayEvent` | sensing.cpp:150, :167 | every input wait |
| `SetOverlayFlag`, `SetOverlayColor`, `SetOverlaySortOrder`, `SetOverlayTexture`, `SetOverlayFromFile`, `SetOverlayTextureBounds`, `WaitFrameSync`, `GetOverlayImageData` | never called | the grep `api->` over tools/overlay_bridge*.cpp lists none; tests/test_overlay_bridge.py:470-494 pins the exact set of calls |

So the overlay's sort order is the default (0, by the header) and its flags are the defaults; the bridge never
sets `VisibleInDashboard` in `--fixed-hud` (the marker's `kCalibrationVisibleInDashboard`, hpp:34, is only
written into a validation description, rendering.cpp:185) [code].

### 1.3 At a frame's presentation [code]

Stream loop, observed frame (opcode 6) in `--fixed-hud` (sensing.cpp:421-445):
1. `settle(now, true)` ends a pending withdrawal's wait as `next_frame` (sensing.cpp:426).
2. `overlay.upload(w, h, rgba)`: `SetOverlayRaw` (rendering.cpp:95-98).
3. Deadlines re-read after the upload returns. If the old tile's deadline passed during the upload: a
   `frame_expired` line with outcome `replaced`, no hide (sensing.cpp:430). If the new frame's deadline passed: it
   is withdrawn at once with outcome `expired_before_show` (sensing.cpp:431-436).
4. Otherwise `deadline.commit`, `overlay.present()`: `has_image = true; visibility();` (rendering.cpp:99-101).
   `visibility()` calls `ShowOverlay` if `config.visible && has_image`, else `HideOverlay` (rendering.cpp:85-93).
5. `frame_presented` line: `presented_ns` is when the calls returned, "never a display time" (hpp:248-251;
   reporting.cpp:182-191).

Consequences [code]: after an expiry alone `config.visible` is still true, so the next frame's `present()` calls
`ShowOverlay` itself; after a take-down `config.visible` is false, so the next frame's `present()` calls
`HideOverlay`, and only the client's show request (opcode 5, visible 1) calls `ShowOverlay`. A `ShowOverlay` is
called on every presented frame, including on an overlay already visible; the bookkeeping treats that as a call
that changes nothing (sensing.cpp:77-86).

### 1.4 At an expiry (the presented tile's deadline passes) [code]

- Noticed on every input wait: `expire()` (sensing.cpp:338-346) calls `deadline.due(now)` (overlay_frame.hpp:214-219);
  the input poll is 20 ms, 10 ms while a withdrawal settles (sensing.cpp:262; `kWithdrawalPollMs = 10`,
  hpp:47). `read_exact` calls `expire()` before each poll (sensing.cpp:256).
- `expired(passed, now, "hidden", true)` (sensing.cpp:313-335): concludes any earlier pending withdrawal first,
  builds the record, counts `expired_frames`, then `overlay.withdraw()`.
- `Overlay::withdraw()` (rendering.cpp:107-130), in order:
  1. `has_image = false;`
  2. `poll_overlay_events_quietly();` and `read_visible();` (what was already answered is counted first).
  3. `result.already_not_visible = nothing_outstanding_and_hidden();`
  4. `result.hide_seq = note_hide_call();` then `hide_called_ns`, `api->HideOverlay(handle)`, `hide_returned_ns`.
  5. On a refusal: `hide_error`, `forget_last_call()`.
  6. `result.visible_after = read_visible();` (the instant answer, kept, not judged).
  7. `result.texture_cleared = false;` The comment at rendering.cpp:123-125: "The texture is no longer cleared
     here (L23 review: no texture call microseconds after a hide during a run): nothing is shown without a fresh
     upload (has_image), and the retirement clears it, paced."
  - Nothing else: no alpha, colour, flag, texture or transform call.
- A refused hide: the `frame_expired` line, then `throw "HideOverlay:<error>"` at once (sensing.cpp:328-332).
- A hide that returned OK: the withdrawal waits (`pending`, `withdrawal_pending = true`, sensing.cpp:333-334).
  Each look: `settle_withdrawal()` (rendering.cpp:131-141) reads `IsOverlayVisible` then polls events; if
  `answers_hide(hide_seq)` it records `api_hidden_ns` / `hidden_event_ns` the first time each says hidden.
  Concluded when both have been seen or `now >= hide_returned_ns + kVisibilityEventBoundNs` (250 ms,
  hud_contract.hpp:108). A frame presented first concludes it as `superseded` (`settled_by` `next_frame`).
- Settled = `api_hidden_ns != 0 || hidden_event_ns != 0` (hpp:95). `ok()` = `hide_ok && (settled() || superseded
  || already_not_visible)` (hpp:101).
- Not confirmed: `conclude()` writes the `frame_expired` line, then `throw "overlay_visible_after_hide"`
  (sensing.cpp:300-308). The run ends and cleanup retires the overlay. If the stream ends (stop, EOF, signal,
  error) while a withdrawal waits, `finish_pending()` gives it the rest of its bound and ends the run the same way
  (sensing.cpp:350-359, :451-457).
- The `frame_expired` line (reporting.cpp:129-175): `deadline_ns`, `observed_ns` (when the deadline was seen
  passed), `frame_id`, `frame_observed_ns`, `outcome`, `hide_called_ns`, `hide_returned_ns`, `hide_ok`,
  `hide_error`, `api_visible_after_hide`, `texture_cleared` (always false now), and after an OK hide
  `api_hidden_ns`, `hidden_event_ns`, `api_hidden_after_hide_ms`, `hidden_event_after_hide_ms`,
  `withdrawal_settled`, `already_not_visible`, `settled_by`, `settle_bound_ms` (250), `settle_bound_from`
  (`"hide_returned"`). Comment reporting.cpp:168-169: "The bridge's bound counts from the hide's return; the stop
  rule's allowance (row G9) from the frame's deadline."
- The final report counts `expired_frames` (reporting.cpp:62) and keeps `content_current` and
  `presentation_visible` (sensing.cpp:344-345), which are software state ("presentation_state_scope":
  "software_state_before_close_not_headset_evidence", reporting.cpp:65).

### 1.5 At a take-down requested by the client [code]

- Client side: a camera result with no rows calls `client.take_down()` (sightcircuit/hud/camera_stage.py:1123-1126,
  "No rows, or no boxes: one rule for both layouts. The tile is taken down; nothing is sent."); `clear()` also
  calls it (camera_stage.py:1156-1157). `take_down()` drops a waiting frame and sets `_want_hidden`
  (sightcircuit/observed_frames.py:586-604); the writer sends one visibility packet, visible 0
  (observed_frames.py:651-657).
- A synthetic stop is NOT a take-down: "stops in which no frame and no hide request is sent, so the bridge itself
  must take the tile down at the last frame's deadline" (sightcircuit/hud/synthetic_rows.py:7-9; the drive loop
  only waits, synthetic_rows.py:217-226). `SyntheticBoxes` is `SyntheticRows` "with another picture and nothing
  else" (synthetic_boxes.py:5-6).
- Bridge side: `visibility_request()` (sensing.cpp:217-247): `config.visible = false`, `visibility()` ->
  `note_hide_call(); HideOverlay` (rendering.cpp:93), lines `hide_requested`, `hide_returned`, then the event is
  awaited (`overlay_hidden` or `visibility_event_missing` after 250 ms) and one `visibility_api_reading` line.
  `has_image` is not changed by a take-down. A take-down does not run `withdraw()`, writes no `frame_expired`
  line, and a hide that is never confirmed does not end the run (only the missing-event line is written,
  sensing.cpp:204-216).
- The same `HideOverlay` call as a withdrawal; neither changes texture, alpha or a flag (row L27's analysis says
  the same, [doc] docs/live-capture.md:681).

### 1.6 At a keepalive during a pause [code], [ran-fake]

- Client: `KEEPALIVE_SECONDS = 2.0` (observed_frames.py:58). After 2 s without a packet the writer sends
  `self._visibility(not self.hidden)` (observed_frames.py:683-685). The client never learns of the bridge's
  expiry, so in a synthetic pause `hidden` is still false and the keepalive is a show request.
- Bridge: a show request with `has_image` false makes `visibility()` call `HideOverlay` (rendering.cpp:85-93); the
  return line says `call: "HideOverlay"`, `ok: false`, `reason: "no_image"` (sensing.cpp:231-244). No shown event
  can follow, so each such request ends in `visibility_event_missing`.
- [ran-fake] confirmed: the two show requests in the pause each produced one `HideOverlay` call and the lines
  `show_returned {call: HideOverlay, ok: false, reason: no_image}`, `visibility_api_reading {outcome:
  bound_passed}`, `visibility_event_missing`.
- So in a 10-second pause the runtime receives the withdrawal's hide and then a hide about every 2 s (the card
  expects 5 keepalives per pause, 40 in the run, "the fifth keepalive of each pause is answered by the next
  frame", S/tcc/pause-and-camera-checks-card.md:112, the report expectations).

### 1.7 At the next frame after a withdrawal [code], [ran-fake]

`SetOverlayRaw` then `ShowOverlay` from `present()` (no client show request is needed after an expiry). After a
take-down: `SetOverlayRaw`, `HideOverlay` (from `present()`), then `ShowOverlay` when the client's show request
arrives (the client sends it right after the frame, observed_frames.py:677-682).

### 1.8 At every end: the paced retirement [code]

Every end of real output reaches `Overlay::close()` from `main` (overlay_bridge.cpp:160-166): the bound or the
client's stop packet, end of input, a 10 s input silence (`stdin_timeout`, sensing.cpp:251, :258), SIGINT,
SIGTERM, SIGQUIT, SIGHUP (overlay_bridge.cpp:76-77), the parent's death (`PR_SET_PDEATHSIG`,
overlay_bridge.cpp:90-94), a runtime quit or close event (sensing.cpp:159-161, :178), an error. Ctrl-Z and terminal
stops are ignored (overlay_bridge.cpp:78). The cleanup watchdog is armed first (overlay_bridge.cpp:162).

Before the bridge's close, the client normally sends its final hide (visible 0) then the stop packet
(observed_frames.py:651-664; `close()` calls `end()` first, observed_frames.py:727). That hide is an ordinary
take-down on the bridge (1.5).

`close()` (lifecycle.cpp:87-174), through `retire_overlay(hide, clear, destroy)` (overlay_frame.hpp:230-238, each
step runs even if an earlier one failed):
1. Hide: re-arm the step alarm (3 s, `kRetireStepAlarmSeconds`, hpp:50); poll events; `already_not_visible`;
   `note_hide_call()`; `hide_called_ns`; `HideOverlay`; `hide_returned_ns` (lifecycle.cpp:100-113).
2. Confirm and clear: loop until `hide_returned_ns + 250 ms`: `read_visible()`, events, record
   `api_hidden_ns` / `hidden_event_ns` if they belong to this hide, break when both seen, sleep 10 ms; one more
   reading and event poll at or after the bound; `hide_confirmed_by` = first of the two, or
   `already_not_visible`, or null; then settle 250 ms (`kRetireSettleAfterHideMs`, hpp:58) from the moment the
   confirmation step ended (lifecycle.cpp:144: `settle_until(monotonic_ns() + 250 ms)`), then
   `ClearOverlayTexture` with `clear_called_ns` / `clear_returned_ns` (lifecycle.cpp:114-149).
3. Destroy: settle until `clear_returned_ns + 250 ms`, `DestroyOverlay` (lifecycle.cpp:150-157).
4. Settle until `destroy_returned_ns + 250 ms` (lifecycle.cpp:162-164), then `VR_Shutdown` with
   `shutdown_called_ns` / `shutdown_returned_ns` (lifecycle.cpp:166-171).
- A signal during a settle does not shorten it (lifecycle.cpp:79-85).
- `ok = retirement.ok() && times.confirmed()` (lifecycle.cpp:160); `retirement.ok()` needs hide, clear and destroy
  all returned OK (overlay_frame.hpp:228).
- After `retirement_attempted` is set, `upload()` and `visibility()` throw (rendering.cpp:84, :96).
- Report fields (reporting.cpp:251-301): `overlay_retirement_attempted`, `hide_returned_ok`,
  `clear_texture_returned_ok`, `destroy_returned_ok`, `runtime_shutdown_returned`, `retirement_hide_confirmed`,
  `retirement_times` {`hide_called_ns`, `hide_returned_ns`, `hide_confirmed_by`, `already_not_visible`,
  `api_hidden_ns`, `hidden_event_ns`, `api_hidden_after_hide_ms`, `hidden_event_after_hide_ms`,
  `hide_confirmed_after_ms`, `clear_called_ns`, `clear_returned_ns`, `destroy_called_ns`, `destroy_returned_ns`,
  `shutdown_called_ns`, `shutdown_returned_ns`, `settle_after_hide_ms`, `settle_after_clear_ms`,
  `settle_after_destroy_ms`, `settle_targets_ms` [250, 250, 250], `hide_confirm_bound_ms` 250}, `cleanup_ok`,
  and on failure `status: cleanup_failure` and `cleanup_failure_reason: retirement_hide_unconfirmed`, exit 1.
- Note: `settle_after_hide_ms` is reported from the confirmation (or the hide's return) to the clear's call
  (reporting.cpp:283); the code's settle counts from the end of the confirmation loop, which is at least the
  confirmation time (lifecycle.cpp:144) [code].
- The client's `cleanup_confirmed` in real output requires `hide_returned_ok`, `clear_texture_returned_ok` and
  `destroy_returned_ok` all true (observed_frames.py:733-734).

### 1.9 The call sequence on the fake runtime [ran-fake]

From `S/l27w/map/pause_calls.out` (times in ms after the first frame was sent; `visible` is the fake's
IsOverlayVisible state when the call returned, not a display):

```
 -8.7 CreateOverlay; SetOverlayWidthInMeters 0.32; SetOverlayAlpha 1.0; SetOverlayTransformTrackedDeviceRelative
 -8.6 HideOverlay                        (connect: configure() -> visibility(), no image)
  0.6 SetOverlayRaw first=1 ; 0.7 ShowOverlay
304.1 HideOverlay                        (expiry withdrawal; frame_expired outcome hidden, settled_by api_reading)
801.0 HideOverlay                        (show request in the pause -> no_image)
1101.3 HideOverlay                       (show request in the pause -> no_image)
1402.0 SetOverlayRaw first=2 ; ShowOverlay   (next frame after an expiry: present() shows)
1702.5 HideOverlay                       (take-down)
2003.1 SetOverlayRaw first=3 ; HideOverlay ; 2003.2 ShowOverlay (frame after a take-down, then its show request)
2303.6 HideOverlay                       (client's final hide)
2304.1 HideOverlay                       (retirement hide, 0.5 ms later)
2564.7 ClearOverlayTexture ; 2814.9 DestroyOverlay   (then VR_Shutdown about 250 ms later, in retirement_times)
```

No alpha, colour, flag or texture call between connect and the retirement. 50 `IsOverlayVisible` calls in 2.8 s.

### 1.10 Stale comments in the native code [code]

These say the bridge clears the texture at expiry; the code does not (rendering.cpp:122-128):
- overlay_bridge.hpp:178-181: "Take the tile down at its deadline: HideOverlay, then IsOverlayVisible at once
  (recorded, not judged), then ClearOverlayTexture so the expired pixels are gone from the overlay."
- overlay_bridge_sensing.cpp:291-292: "In real output the tile is first withdrawn (hide, confirm, clear)".
- overlay_bridge_sensing.cpp:260: "A withdrawal awaiting its settling is looked at every 2 ms" (the code polls
  10 ms, hpp:47; a test pins 10 ms, tests/test_fixed_hud_runtime.py:463).
- overlay_frame.hpp:59-61 ("the fixed HUD ... which clears each tile at its deadline") and reporting.cpp:120
  ("where the bridge clears the tile itself") use "clear" for the hide.

---

## 2. What changed with L23 (#137) at a withdrawal and at the end

### 2.1 E108's and E109's bridge (abd0ef2, both runs of 2026-11-28) [code, from `git show abd0ef2:...`]

- Expiry, `withdraw()` (abd0ef2 tools/overlay_bridge_rendering.cpp:105-118): `has_image = false`; `HideOverlay`;
  `visible_after = IsOverlayVisible` (same instant); `texture_cleared = ClearOverlayTexture(...)`. Then
  (abd0ef2 sensing.cpp, `expired`): the line is written and, if `!withdrawal.ok()` (instant reading true), `throw
  "overlay_visible_after_hide"`. No settle, no wait for an event.
- Take-down and keepalive: the same `visibility()` as today without the bookkeeping (abd0ef2 rendering.cpp:84-93:
  `ShowOverlay` if `config.visible && has_image`, else `HideOverlay`); `config.visible = !hide` and the
  `no_image` rule are the same (abd0ef2 sensing.cpp:144-152). The client's keepalive was the same 2.0 s show-or-hide
  repeat (abd0ef2 observed_frames.py:57, :606).
- End, `close()` (abd0ef2 lifecycle.cpp): `HideOverlay`, `ClearOverlayTexture`, `DestroyOverlay`, then
  `VR_Shutdown`, back to back, no confirmation, no settle, no timing fields.

### 2.2 Today's bridge (dc4b0a4 #137 onward; 357b45b on the headset) [code]

- Expiry: the same `HideOverlay`; the instant reading is kept but not judged; the withdrawal is settled by a
  reading or event that belongs to this hide within 250 ms of the hide's return; `ClearOverlayTexture` removed
  (rendering.cpp:107-141).
- End: the paced retirement of 1.8 (hide, confirmed, 250 ms, clear, 250 ms, destroy, 250 ms, shutdown, each
  timed). The `git log abd0ef2..357b45b` of the three native units lists dc4b0a4 (#137), 40d294f (#141, test panel
  removed) and b2054b4 (#144, `--stdin` and the marker's real output removed).

### 2.3 What the documents give as the reason [doc]

- Removing the expiry clear: docs/reference/overlay.md:301-303: "It no longer calls `ClearOverlayTexture`
  mid-run (L23 native review: no texture call microseconds after a hide while the runtime may still be using the
  buffer)." Same reason in the code comment rendering.cpp:123-125.
- The paced end: overlay.md:386-394: "On the Frame (2026-11-28) SteamVR's compositor died with SIGBUS in its
  render thread about 100 ms after a close that hid, cleared, destroyed and disconnected within 43 microseconds.
  One crash and one survival cannot tell a race from a state left by the run's hide and show cycling, so every end
  of a session ... now runs the same sequence". hpp:51-57 says the same and that the settles are "Cloud choices, on
  the generous side the owner allowed (about a second in all at the end of a run)".
- The settled hide: E108's same-instant reading (overlay.md:306-310).
- Row L23 (docs/live-capture.md:677) lists the change and says what E110 does not show: "Whether the retirement
  prevents that crash needs an end like E109's".
- overlay.md:421-424: "The pinned OpenVR header says only that `ClearOverlayTexture` releases the overlay's
  texture set and that interface pointers are invalid after `VR_Shutdown`. It says nothing of how long the runtime
  may use the buffer behind `SetOverlayRaw`."

### 2.4 Side by side

| | E108's and E109's bridge (abd0ef2) | Today (357b45b = c4cd8ab native) |
| --- | --- | --- |
| Expiry | HideOverlay; IsOverlayVisible same instant; ClearOverlayTexture; fatal if the instant reading said visible | HideOverlay; readings and events for up to 250 ms; no clear; fatal only if nothing confirms within 250 ms |
| Take-down | HideOverlay | HideOverlay (with bookkeeping) |
| Keepalive show in a pause | HideOverlay (`no_image`) | HideOverlay (`no_image`) |
| Next frame after expiry | SetOverlayRaw, ShowOverlay | the same |
| End | HideOverlay, ClearOverlayTexture, DestroyOverlay, VR_Shutdown within microseconds | HideOverlay, confirm (<= 250 ms), 250 ms, Clear, 250 ms, Destroy, 250 ms, VR_Shutdown |
| Texture cleared during a run | at every expiry | never |

What each run actually did, by its entry:
- E108: one expiry: hide returned in 5.8 microseconds, instant reading true, texture cleared, then fatal; the close
  hid, cleared again, destroyed and shut down ("VR_Shutdown called" 381 microseconds after the hide returned,
  E109:79-82). E109:83-84: "its texture was cleared once before the close cleared it again".
- E109: 22 take-downs and 21 shows; 6 expiries, each on a panel a take-down had already hidden, each with a clear;
  the final hide; then the close within 43 microseconds (E109:38, :62-66, :85-86).
- E110 (today's bridge): one expiry withdrawal, no clear; one keepalive show answered `no_image` (a hide); the show
  at the next update; the final hide; the paced retirement (E110:52-54, :102-106).

---

## 3. What the headset evidence records (quoted; nothing added)

### E108 (docs/evidence/e108.md), 2026-11-28, synthetic boxes, 30 s, one pause, abd0ef2

- "End | `error`, reason `overlay_visible_after_hide`, exit 1, `complete` false, after 14.5 s"
- "The pause | reached; the last update expired at its one-second deadline; the bridge noticed 15.2 ms after it,
  called `HideOverlay`, which returned OK 5.8 microseconds later; `IsOverlayVisible` on the next line answered
  true; the texture was cleared"
- "Bridge | retired itself: hide, clear, destroy and runtime shutdown all returned OK"
- "SteamVR | nothing logged by vrserver or vrcompositor between the bridge's connection and its disconnect; the
  compositor carried on"
- Wearer: "Asked at once: "Yes, the panel is gone". ... At the pause: "Boxes never went blank" (the boxes stayed
  until they went for good)."
- "Not shown: whether the hide alone blanks the panel (the destroy followed within a millisecond of it), a pause
  seen as a pause, the counter after a pause, or anything of row G9."
- Note [inference]: in E108 the pause was cut short by the run's own end (the fatal instant reading, then the
  close), so "never went blank" there is not a test of a hide left alone.

### E109 (docs/evidence/e109.md), 2026-11-28, camera boxes, 30 s, abd0ef2

- "Display | 95 frames sent and presented; 22 take-downs and 21 shows, each hide and show confirmed by the
  runtime's event but the final hide's; 6 expiries, each about a second after a take-down had already hidden the
  panel, each reading the overlay not visible" (e109.md:38)
- Wearer: "When the detector lost the bottle: "Went away and came back". "Room visible through panel", "Panel gone
  at the end"." (e109.md:49-51)
- "Shown about the hide: the runtime confirms a hide and a show by event (21 of 21 during the run, each within the
  bridge's 250 ms bound; by the spacing of the spells at least one within 188 ms), and its visible reading was
  false 650 to 670 ms after a hide, six times of six. ... where between 6 microseconds and 650 ms the reading
  turns was not recorded, because the report keeps no time for the events." (e109.md:98-104)
- The crash timeline (e109.md:60-71):
  - "20:22:11.313401 | the client's final hide written"
  - "20:22:11.313467 | `HideOverlay` returned in the bridge"
  - "20:22:11.313510 | the bridge's own log: "VR_Shutdown called", 43 microseconds later; the stop packet, the
    close's hide, clear and destroy lie inside them"
  - "20:22:11.313931 to .314055 | vrcompositor: "Socket closed", "Lost pipe connection from
    sightcircuit-overlay-bridge": its last lines"
  - "20:22:11.381, .398 | the camera LED off (the helper's reader released); the presence watcher's shutdown"
  - "20:22:11.4065 | a crash dump being taken"
  - "20:22:11.557 | "Process 2477 (vrcompositor) … terminated abnormally with signal 7/BUS"; the minidump is named
    for its RenderThread"
  - "20:22:12.269 | vrserver: "Compositor exited unexpectedly. Quitting everything.""
- "No vrcompositor or vrserver line between the disconnect and the crash names an overlay, a texture or a buffer."
  (e109.md:73-74)
- "here the last frame had been shown 200 ms before the end, after 22 hides, 21 shows and 6 clears during the run,
  and its only clear was inside the close. One crash and one survival do not tell a race from a state the cycling
  leaves behind." (e109.md:85-88)
- "Not shown: the cause of the compositor's crash" (e109.md:110).
- Spacing of expiry to take-down: e109.md:38 says "about a second after a take-down"; e109.md:100-101 says the
  reading was false "650 to 670 ms after a hide"; e110.md:127-128 says the bridge "cleared the texture at each
  expiry, 650 to 670 ms after the take-down". The entries do not reconcile "about a second" and "650 to 670 ms".

### E110 (docs/evidence/e110.md), 2026-12-03, synthetic boxes, 30 s, one pause, 357b45b (today's native code)

- "The pause | one, 3.199 s long, after update 68. That update expired at its one-second deadline; the bridge
  noticed 12.61 ms after the deadline and called `HideOverlay` 12.864 ms after it; the call returned OK; the
  visible reading taken at once still answered true, and at the bridge's next look, 10.113 ms after the hide, the
  reading answered false and the hidden event had arrived (10.119 ms): the withdrawal settled by the reading,
  22.977 ms after the deadline, inside the 250 ms bound. The texture was not cleared at the withdrawal. One
  keepalive (a show request) was sent during the pause and answered `no_image`" (e110.md:52)
- "The end | after the client's final hide request, the paced retirement in full: the hide called, the reading
  first seen false 10.073 ms later (the event at 10.077 ms; bound 250 ms); 250.169 ms after that confirmation, the
  clear, returned in 0.090 ms; 250.070 ms; the destroy, returned in 0.053 ms; 250.066 ms; `VR_Shutdown`, returned
  in 3.366 ms. Hide to `VR_Shutdown` 760.5 ms. Final report `closed`, exit 0, `cleanup_ok` true" (e110.md:54)
- Wearer, "Asked at 19:07, word for word. The pause: "Never went blank". The counter after the pause: "Yes, it
  advanced". The end: "Went away, nothing else". Passthrough during the run and for 30 s after: "Unchanged:
  colour, steady"." (e110.md:58-60)
- SteamVR: "No core file, no crash dump, no "Compositor exited", no session restart ... vrserver (41598) and
  vrcompositor (41681) were the same processes before the run and at 19:08:17." (e110.md:72-75)
- "By the report and the bridge's code the panel was hidden from 23 ms after the deadline until the next update,
  about 2.2 s ... By the wearer the panel never went blank." (e110.md:113-118)
- "This pause is the first time on the Frame that a hide had nothing after it for longer than about 0.67 s, and
  the wearer saw no blank. The picture was also the same from the first update to the pause ... so a hide that
  left the last picture in view would have looked like nothing happening at the pause ... whether the wearer had
  been told when to expect the pause is not in the report. One wearer's answer about one pause; no instrument on
  the Frame looks at the display itself. Whether the hide left the last picture in view, or the blank went
  unnoticed, is not known." (e110.md:132-143)
- "So the paced end did no harm after this synthetic run, once; that does not show that it prevents E109's crash."
  (e110.md:109-110)

---

## 4. What OpenVR's header says, and does not say

All quotes from `T/.cache/openvr/headers/openvr.h` (SDK 2.15.6).

### 4.1 Visibility

- `CreateOverlay` (4273): "Creates a new named overlay. All overlays start hidden and with default settings."
- `ShowOverlay` (4427): "Shows the VR overlay. Not applicable for Dashboard Overlays."
- `HideOverlay` (4430): "Hides the VR overlay. Not applicable for Dashboard Overlays."
- `IsOverlayVisible` (4433): "Returns true if the overlay is currently visible, applicable for all overlay types
  except Dashboard Thumbnail overlays. VREvent_OverlayShown and VREvent_OverlayHidden reflect changes to this
  value."
- Events (921-922): "VREvent_OverlayShown = 500, // Indicates that an overlay is now visible to someone and should
  be rendering normally. Reflects IVROverlay::IsOverlayVisible() becoming true." and "VREvent_OverlayHidden = 501,
  // Indicates that an overlay is no longer visible to someone and doesn't need to render frames. Reflects
  IVROverlay::IsOverlayVisible() becoming false."
- Not said: when a hide takes effect on the display; whether `HideOverlay` is synchronous; whether
  `IsOverlayVisible` or the hidden event mean the compositor has stopped drawing the overlay; what the compositor
  does with a hidden overlay's last texture (kept, released, drawn again on the next show). The header has no
  sentence about a hidden overlay's texture at all (a search for "hidden", "stale", "previous texture" finds
  nothing on overlays beyond the lines above).
- [inference] "visible to someone ... should be rendering normally" and "doesn't need to render frames" read as
  advice to the overlay's producer about whether to keep rendering, not as a statement about the display.
- [inference] The header says the reading and the events reflect the same value; the code's comment says the
  reading "may lag it by hundreds of ms on the Frame" (hpp:141-142). No evidence entry measures such a lag: E109
  did not record where the reading turned, and E110 saw reading and event 6 microseconds apart (10.113 / 10.119 ms).

### 4.2 Appearance

- `SetOverlayAlpha` (4329): "Sets the alpha of the overlay quad. Use 1.0 for 100 percent opacity to 0.0 for 0
  percent opacity." `GetOverlayAlpha` (4332): "Gets the alpha of the overlay quad. By default overlays are rendering
  at 100 percent alpha (1.0)."
- `SetOverlayColor` (4323): "Sets the color tint of the overlay quad. Use 0.0 to 1.0 per channel."
- `SetOverlayFlag` (4314): "Specify flag setting for a given overlay". `GetOverlayFlag` (4317): "Sets flag setting
  for a given overlay" (sic).
- Flags that could matter (enum at 4073-4161):
  - `VROverlayFlags_IsPremultiplied = 1 << 21`: "If this is set, alpha composition assumes the texture is
    pre-multiplied" (4127-4128).
  - `VROverlayFlags_IgnoreTextureAlpha = 1 << 22`: "If this is set, the alpha values of the overlay texture will
    be ignored" (4130-4131).
  - `VROverlayFlags_VisibleInDashboard = 1 << 15`: "If set, the overlay will be shown in the dashboard, otherwise
    it will be hidden." (4105-4106)
  - `VROverlayFlags_ProtectedContent = 1 << 18`: "If this is set, the overlay texture will be protected content,
    preventing unauthorized reads." (4116-4117)
  - `VROverlayFlags_NoBackside = 1 << 29`: "If this is set, the compositor won't draw any stylized backing when
    viewing the overlay from behind. NOTE: Overlays will only have a backside in the first place if build with
    OpenVR SDK 2.15.x and higher." (4156-4160)
  - `VROverlayFlags_SortWithNonSceneOverlays = 1 << 14` (scene application's overlays only, 4101-4103).
  - Others are input, dashboard, panorama and side-by-side flags (4076-4154).
- `SetOverlaySortOrder` (4342-4352): "Overlays are rendered this order: Overlays owned by the scene application,
  Overlays owned by some other application. Within a category overlays are rendered lowest sort order to highest
  sort order. Overlays with the same sort order are rendered back to front base on distance from the HMD. ...
  Sort order defaults to 0."
- `SetOverlayWidthInMeters` (4358): "Sets the width of the overlay quad in meters. By default overlays are rendered
  on a quad that is 1 meter across".
- `SetOverlayTransformAbsolute` (4393): "Sets the transform to absolute tracking origin."
  `SetOverlayTransformTrackedDeviceRelative` (4399): "Sets the transform to relative to the transform of the
  specified tracked device."
- `SetOverlayTextureBounds` (4384): "Sets the part of the texture to use for the overlay."
- Not said: when any of these takes effect on the display (the next compositor frame or later); whether alpha 0
  is drawn at all or skipped; whether alpha or colour applies to a hidden overlay; whether a call on a hidden
  overlay is kept for the next show. [inference] Nothing in the header ties any setter to a frame boundary;
  `WaitFrameSync` (4439-4441: "This function will block until the top of each frame, and can therefore be used to
  synchronize with the runtime's update rate.") is the only frame-timing call, and the bridge never calls it.
- The header gives no per-call cost or rate limit for any of these. (Whether the alpha "of the quad" composes with
  per-pixel alpha is not said; E108 says per-pixel transparency works on the Frame: "it is transparent where
  nothing is drawn (per-pixel alpha works)".)

### 4.3 Texture

- `SetOverlayTexture` (4495-4500): "Texture to draw for the overlay. This function can only be called by the
  overlay's creator or renderer process (see SetOverlayRenderingPid)."
- `ClearOverlayTexture` (4502-4503): "Use this to tell the overlay system to release the texture set for this
  overlay."
- `SetOverlayRaw` (4505-4507): "Separate interface for providing the data as a stream of bytes, but there is an
  upper bound on data that can be sent. This function can only be called by the overlay's renderer process."
  The bound's value is not given.
- `SetOverlayFromFile` (4509-4511): "Separate interface for providing the image through a filename: can be png or
  jpg, and should not be bigger than 1920x1080."
- Events (929, 938): "VREvent_ImageLoaded = 508, // Sent to overlays when a SetOverlayRaw or SetOverlayFromFile
  call finishes loading" and "VREvent_ImageFailed = 517, // Sent to overlays when a SetOverlayRaw or
  SetOverlayfromFail fails to load".
  - [inference] These two events suggest that loading after `SetOverlayRaw` may finish after the call returns. The
    header does not say so. The bridge ends the run on `ImageFailed` (sensing.cpp:179) and ignores `ImageLoaded`.
- `GetOverlayImageData` (4295-4297) can read back an overlay's RGBA data. The bridge never calls it.
- Not said: whether a texture uploaded to a hidden overlay replaces what a later show draws (it must, for the
  bridge's show after an upload, [inference] by design, not by header); whether `ClearOverlayTexture` on a hidden
  or visible overlay makes the quad draw nothing, black or the old picture; how long the runtime may use the
  buffer behind `SetOverlayRaw` (overlay.md:421-424 says the same).

### 4.4 Lifetime

- `DestroyOverlay` (4280-4282): "Destroys the specified overlay. When an application calls VR_Shutdown all
  overlays created by that app are automatically destroyed."
- Not said: when a destroyed overlay leaves the display, or what a destroy or shutdown right after a hide or clear
  asks of the compositor.

---

## 5. The fake runtime and the tests

### 5.1 What the fake models (tests/fixtures/fake_vrclient.cpp) [code]

- It "displays nothing and talks to no device" (fake_vrclient.cpp:2). Each logged call is one JSON line with
  start and end times on CLOCK_MONOTONIC and the fake's `visible` state at the call's end (fake_vrclient.cpp:84-95).
- Logged calls: `CreateOverlay`, `DestroyOverlay`, `SetOverlayWidthInMeters` (with value), `SetOverlayAlpha`
  (with value), `SetOverlayTransformTrackedDeviceRelative` (x, y, z), `ShowOverlay`, `HideOverlay`,
  `SetOverlayRaw` (width, height, depth, first byte), `ClearOverlayTexture`; `IsOverlayVisible` and
  `PollNextOverlayEvent` only with `FAKE_VR_LOG_QUERIES` (fake_vrclient.cpp:137-230).
- Not logged, not modelled: `SetOverlayFlag` and `GetOverlayFlag` (return success / false, fake_vrclient.cpp:159-165),
  `SetOverlayInputMethod`, `SetOverlayTextureColorSpace` (success, not logged). Every other `IVROverlay` call
  (`SetOverlayColor`, `SetOverlaySortOrder`, `SetOverlayTexture`, `GetOverlayAlpha`, `WaitFrameSync`, ...) is a
  generated stub returning `{}` (0, which is `VROverlayError_None`) and logs nothing (tests/fake_vrclient.py:30-43).
- Alpha: logged with its value, not stored; nothing depends on it. Colour, flags, sort order: nothing.
- Texture: a `textured` flag set by `SetOverlayRaw`, cleared by `ClearOverlayTexture` (fake_vrclient.cpp:204, :219),
  read by nothing. `FAKE_VR_RAW_DUMP` writes the last upload's bytes to a file for tests (fake_vrclient.cpp:206-211).
- Visibility: `visible` (what `IsOverlayVisible` answers) and `logical` (what events describe); events only for
  shown and hidden; delays and failures per call (`FAKE_VR_<Call>_DELAY_MS`, `_FAIL`); `FAKE_VR_STICKY_VISIBLE`,
  `FAKE_VR_HIDE_LAG_MS`, `FAKE_VR_ORDERED_LAG_MS`, `FAKE_VR_HIDE_EVENT_ONLY`, `FAKE_VR_EVENTS_ON_CHANGE_ONLY`,
  `FAKE_VR_SHOW_READING_LAG_MS` (fake_vrclient.cpp:5-20). It never sends `VREvent_ImageLoaded` or `ImageFailed`.
- What it cannot show: anything about the display or the compositor: whether a hidden overlay's last picture is
  drawn, whether alpha 0 or a transparent upload removes the picture, when anything reaches the eye, or whether a
  sequence of calls crashes a compositor.

### 5.2 What the tests pin today (a change to the withdrawal or the end would meet these) [code]

All in M passed when I ran the two first modules [ran-fake]; the rest I only read.

tests/test_fixed_hud_runtime.py (fake runtime, real bridge binary):
- `assert_retired` (139-146): `hide_returned_ok`, `clear_texture_returned_ok`, `destroy_returned_ok` all true and
  `cleanup_ok`; the last three drawing calls (`SetOverlayRaw`, `ShowOverlay`, `HideOverlay`,
  `ClearOverlayTexture`, `DestroyOverlay`, line 34) are exactly `HideOverlay, ClearOverlayTexture, DestroyOverlay`;
  the last call's `visible` false. Used by most tests below.
- `test_the_placement_is_applied_once_and_a_tile_is_hidden_at_its_deadline_with_silent_stdin` (148-188): the
  first five drawing calls are exactly `HideOverlay, SetOverlayRaw, ShowOverlay, HideOverlay, HideOverlay` (170):
  connect hide, upload, show, the expiry's hide, the retirement's hide, with no drawing call between; `texture_cleared`
  false (160-161); exactly one `SetOverlayAlpha` with the contract's opacity, one width, one transform (180-188).
- `assert_paced` (343-376): retirement order and settles: clear at least 250 ms after the hide's end, destroy at
  least 250 ms after the clear, shutdown at least 250 ms after the destroy, `settle_targets_ms == [250, 250, 250]`,
  the `retirement_times` names present, and nothing uploaded or shown after the retirement's hide began.
- `test_every_end_of_a_session_retires_the_overlay_paced` (378-413): stop, EOF, SIGTERM, SIGHUP, SIGINT, SIGQUIT, a
  second signal, the fatal expiry and a lagging hide all end paced, within 3 s.
- `test_a_failing_hide_and_an_overlay_that_stays_visible_end_the_run_after_the_record` (270-292),
  `test_a_hide_that_takes_effect_later_is_settled_by_the_api_reading_or_by_the_hidden_event` (294-319),
  `test_a_frame_arriving_while_a_hide_settles_is_presented_at_once_and_ends_the_wait` (321-341),
  `test_a_stale_reading_or_event_never_confirms_a_hide` (415-461),
  `test_a_withdrawals_wait_asks_the_runtime_every_ten_milliseconds_not_every_two` (463-475: 5 to 30 readings in
  190 ms), `test_a_reading_that_answers_no_call_changes_no_state` (477-510),
  `test_a_hidden_answer_confirms_the_hides_after_it_and_the_last_look_is_at_the_bound` (512-549, includes an
  "e109_sequence"), `test_an_unconfirmed_retirement_is_not_clean_and_the_client_says_so` (551-565),
  `test_a_signal_during_a_withdrawals_wait_gives_the_stop_packets_outcome` (567-586),
  `test_the_cleanup_alarm_covers_each_retirement_step_not_the_whole` (588-602): the settle, confirmation and
  outcome rules of 1.4 and 1.8.
- `test_an_upload_that_returns_after_the_deadline_is_never_shown` (209-225),
  `test_a_stalled_upload_records_the_old_tiles_expiry_and_does_not_show_its_late_successor` (227-254): no
  `ShowOverlay` after a late upload, `texture_cleared` false.
- `test_show_requests_keep_an_empty_bridge_connected_and_silence_ends_it` (800-834): a show request with nothing
  presented returns `ok: false, reason: no_image, call: HideOverlay`; no `SetOverlayRaw` or `ShowOverlay` from
  keepalives; four answered `no_image`.
- `test_each_visibility_request_says_when_its_api_reading_turned_and_the_client_summarises_it` (628-659),
  `test_input_ending_with_a_hides_event_pending_still_gives_its_api_reading_line` (661-681): the visibility lines.
- `test_end_of_input_and_sigterm_take_a_shown_tile_down` (741-758), `test_each_refused_packet_ends_the_run_with_the_overlay_retired`
  (760-787), `test_only_a_newer_observation_renews_a_deadline` (683-720),
  `test_a_retransmission_and_an_older_frame_change_nothing` (722-739): counts of `SetOverlayRaw` and `ShowOverlay`
  calls (an extra upload in a withdrawal would change these counts).

tests/test_overlay_bridge.py (source text, no runtime):
- `test_the_stream_loop_decides_on_the_shared_helpers_and_the_marker_modes_keep_their_refusal` (399-457): the order
  of statements in `withdraw()`: `has_image = false;`, `poll_overlay_events_quietly();`, `result.already_not_visible =`,
  `note_hide_call();`, `result.hide_called_ns = monotonic_ns();`, `api->HideOverlay(handle)`,
  `result.hide_returned_ns = monotonic_ns();`, `result.visible_after = read_visible();`,
  `result.texture_cleared = false;` (446-452); `assertNotIn("ClearOverlayTexture", withdraw)` (453).
- `test_the_fixed_hud_placement_comes_from_the_contract_and_is_applied_once` (459-468).
- `test_the_bridge_names_no_openvr_call_outside_the_present_set` (470-494): the exact set of OpenVR calls the
  units make. Adding `SetOverlayColor`, `SetOverlayFlag`, `SetOverlaySortOrder`, `SetOverlayTexture`,
  `WaitFrameSync` or any other call fails it. `SetOverlayAlpha` and `SetOverlayRaw` are already in the set.

tests/test_box_panel_bridge.py:
- `test_the_overlay_call_is_handed_the_renderers_bytes_unchanged_row_zero_first` (334-365): `alpha, = [...]`
  (358) requires exactly one `SetOverlayAlpha` in the log, value 1.0; uses `FAKE_VR_RAW_DUMP` (the last upload is
  the renderer's frame).
- 463 and 794: the last three calls `HideOverlay, ClearOverlayTexture, DestroyOverlay`.

tests/test_camera_hud_stage.py:
- `assert_retired` (1740-1755): exactly one `SetOverlayWidthInMeters`, `SetOverlayAlpha`,
  `SetOverlayTransformTrackedDeviceRelative` (1749-1750); last three calls as above.
- `assert_nothing_shown_past_its_deadline` (1757-1787): walks the fake's log; a "visible spell" begins at a call
  whose `visible` is true and ends at the first call that leaves it false; every `frame_expired` event has
  `("hidden", True, False, False)` for outcome, hide_ok, api_visible_after_hide, texture_cleared (1784-1786). It
  counts every `SetOverlayRaw` as one sent frame (`uploads == len(sent)`, 1783): an extra upload would break it.
- `test_rows_are_shown_empty_rows_hide_the_tile_and_the_next_rows_show_it_again` (1789-1818): after a take-down
  the next `SetOverlayRaw` has `visible` false and the first two of `SetOverlayRaw`/`ShowOverlay` after the hide are
  `SetOverlayRaw, ShowOverlay` (1810-1813).
- `test_a_slow_detector_leaves_the_bridge_to_hide_the_tile_at_its_deadline` (1820-): `texture_cleared` false.

tests/test_camera_hud_command.py: `assert_retired` (1929-1935: clear_texture_returned_ok and the last three calls),
synthetic rows and boxes stop events with `texture_cleared` (1954, 2222), and the last three calls at 2199, 2643,
2900, 2972, 3004, 3053, 3120; 721 requires `retirement_times`, `retirement_hide_confirmed`,
`cleanup_failure_reason` in the bridge report fields. tests/test_scope_record.py:1220: the last three calls.

The client: `EXPIRY_EVENT_FIELDS` keeps `texture_cleared` (observed_frames.py:62-66); the synthetic report's stop
events carry it (synthetic_rows.py:374); the card expects it false (S/tcc/pause-and-camera-checks-card.md:112, the report expectations).

---

## 6. Rows G9, L-D3 and the pause observation's card

### 6.1 Row G9 (docs/live-capture.md:1305) [doc]

"at each of three stops a `frame_expired` record whose hide was called within one 20 ms poll of the deadline
(1,000 ms after the last frame's observation) and whose `hide_returned_ns` is within 250 ms after the deadline,
`hide_ok` true and the runtime reporting the panel not visible, and the wearer sees the panel gone; nothing
displayed past its deadline; cleanup clean". Status: "Not run." The owner's acceptance of 2026-11-26 (docs/poc-scope.md:177):
"at each pause the panel blank within about 1 s and seen gone".

### 6.2 Row L-D3 (docs/live-capture.md:703) [doc]

"each stop gives a `frame_expired` record with the hide called within one 20 ms poll of the deadline and returned
within 250 ms after it (row G9's bound ...) and the wearer sees the panel blank; ... nothing displayed past its
deadline".

### 6.3 How the report measures it today [code]

`SyntheticRows._stops` (synthetic_rows.py:305-382), from the bridge's `frame_expired` line for the stop's last frame:
- From the deadline: `hide_called_after_deadline_ms` (`hide_called_ns - deadline_ns`) against
  `hide_called_within_ms` = one poll, 20 ms (`HIDE_CALLED_WITHIN_MS = POLL_MS`, synthetic_rows.py:62;
  `BRIDGE_INPUT_POLL_NS = 20_000_000`, sightcircuit/overlay.py:41); `hide_returned_after_deadline_ms` against
  `hide_returned_allowance_ms` = 250 (synthetic_rows.py:63); `settled_after_deadline_ms` = the first of
  `api_hidden_ns` and `hidden_event_ns` minus `deadline_ns`, against the same 250 (synthetic_rows.py:336-345),
  `settled_allowance_from: "deadline"`.
- `within_bound` = expired, hide called within 20 ms, returned within 250 ms, `hide_ok`, and settled within 250 ms
  of the deadline (synthetic_rows.py:346-348).
- Beside them, from the observation: `within_bound_as_written` = `hide_returned_ns - last_observed_ns <=
  EXPIRY_BOUND_MS` (1,000 + 20 ms) (synthetic_rows.py:60, :349, :363).
- The bridge's own bound (250 ms) counts from the hide's return (`settle_bound_from: hide_returned`,
  reporting.cpp:170).
- So today "hidden within 250 ms" is measured from the frame's deadline to (a) the hide's return and (b) the
  runtime's first hidden answer (reading or event). Neither is a display time. Nothing measures a later step (an
  alpha call, an upload) because none exists.
- The window's question for L-D3: "Did the panel go blank in each pause?" (`blank_in_each_pause`,
  sightcircuit/hud/display_guide.py:77).

### 6.4 The pause observation's card (S/tcc/pause-and-camera-checks-card.md, Part 1; approved, not run) [doc]

- Command: `camera_hud.py --synthetic-boxes --allow-hud-output ... --seconds 110 --stops 8 --stop-seconds 10`
  (card:68-74), under a new L-D3 record at 357b45b, no rebuild (card:19-23).
- The wearer is told beforehand (card:85-87): "Say 'gone' when all the boxes disappear, and 'back' when they
  reappear. If the boxes stay but the number stops changing, say 'stuck' and read the number; say 'moving' when it
  changes again. If you see only some boxes, or the boxes faint or flickering, say 'faint'."
- Expected by the code (card:91-94): "updates for about 3 s ... then no update for 10.2 s, eight times ... In each
  pause the last picture is allowed to stay for 1 s; then the panel should be hidden for about 9.2 s". If the hide
  takes the picture away the boxes go at about 4.2, 17.6, ... 97.6 s and return at about 13.4, ... 106.8 s; if it
  leaves the picture in view "the number stands still at `count 0034`, `0051`, `0068`, `0085`, `0102`, `0118` and
  `0134`" in pauses 2 to 8.
- Seven questions at once afterwards (card:98-106), e.g. "While they were away, could you see any box or name at
  all: nothing, some, faint, or as before?", "Did the number in the middle box ever stop changing while the boxes
  were still showing? How many times?".
- Report expectations (card:112): 8 stops, `within_bound` true, `keepalives_sent` 40, each stop `settled_by`
  `api_reading` or `hidden_event`, `texture_cleared` false; `show_requested` 40, all `answered_no_image`;
  `visibility_event_missing` about 33.
- A self-ended run (`overlay_visible_after_hide`) is "a result, not an operating error: do not repeat the run"
  (card:96).
- What the acceptance needs [doc]: SV1 closes L27 on "every pause seen to clear" (live-capture.md:140); route
  step 3 (live-capture.md:219-242) lists the outcomes; step (3) of L27 applies if "the boxes stayed, faded or
  flickered in any pause" (live-capture.md:222). Decision 4 (live-capture.md:364-368) asks for the design, "where
  G9's 250 ms is then measured from (a restatement of the row, with a reviewed edit), and whether the first L-D3 on
  the changed bridge serves as both that change's device check and G9's run". The section is "proposed on
  2026-12-06, not yet accepted" (live-capture.md:62).

---

## 7. The Python client and the protocol

- Packets (hud_contract.hpp:94-99): opcode 1 frame, 2 settings, 3 stop, 4 expiring frame, 5 visibility
  (`cycle` u32, `visible` u32; 8 bytes, hud_contract.hpp:85-87), 6 observed frame. `--fixed-hud` takes 6, 5 and 3
  only (overlay_frame.hpp:83-87; usage text reporting.cpp:46-47).
- What the client sends (observed_frames.py:246-270): observed frames; a hide on `take_down` / `end`; a show right
  after the next frame when the tile was taken down; the keepalive (the last request, repeated after 2 s without a
  packet); on close the hide then the stop packet. It never sends settings (`_refuse`, observed_frames.py:697-710).
- There is no packet that asks the bridge to withdraw content other than the visibility hide; the expiry
  withdrawal is the bridge's own and needs no packet. [inference] A change confined to what the bridge does at a
  hide or an expiry needs no new message; a change that asks the client for something new (for example a distinct
  "withdraw" request) would need a new opcode or a new value of opcode 5 (today `visible > 1` is refused,
  `invalid_visibility`, sensing.cpp:223, pinned by tests/test_fixed_hud_runtime.py:772).
- What the client reads back: `frame_expired` fields in `EXPIRY_EVENT_FIELDS` (observed_frames.py:62-66), the
  visibility lines (VISIBILITY_KINDS/EVENTS, observed_frames.py:71-72), `show_returned` with `no_image`
  (observed_frames.py:462-468), the final report; `cleanup_confirmed` requires the three retirement booleans
  (observed_frames.py:733-734). A new report field would be ignored by the client unless added to these lists
  [code].
- Digests:
  - `kContractDigest` (hud_contract.hpp:130) is the SHA-256 of every generated value (sightcircuit/hud/native.py:113-115).
    In the bridge it is reported only by `--render-calibration-marker` (rendering.cpp:195). I found no runtime
    comparison of the HUD contract digest (the comparisons at camera_stage.py:1382-1384,
    camera_hud.py:2222-2223 and camera_helper.py:524-527 import `sightcircuit.camera.native`, the camera helper's
    contract). [code] A new value added to `sightcircuit/hud/contract.py` and the header would change
    `kContractDigest` and needs `scripts/hud_contract_header.py --write` (hud_contract.hpp:1-3).
  - Layout configuration digests (`config_digest`, contract.py:205-211, over every field of `HudConfig` /
    `BoxPanelConfig`, including `opacity`) are bound by the one-run scope record (`hud_config_id`,
    `hud_config_sha256`, runtime/scope.py:21-25, :347, :640-641) and listed in the manifest
    (`layout_digests`, runtime/manifest.py:332-334, :372). A change to a layout's field changes its digest; a change
    outside the layout dataclasses does not.
  - The checkpoint manifest pins the bridge binary (`artifacts/overlay-bridge/sightcircuit-overlay-bridge`,
    manifest.py:59), the bridge's native sources (manifest.py:70-72) and every `sightcircuit` module; the scope
    record binds the manifest's digest and the commit (scope.py:9-14). So any native or Python change means a new
    commit, a rebuild, a new manifest and a new record (as SV7 and route step 3 already say, live-capture.md:146,
    :222-229).
  - Opacity limits: `kPanelOpacityMin = 0.2`, `kPanelOpacityMax = 1.0` (hud_contract.hpp:120-121); a settings
    packet outside them is refused (rendering.cpp:54) and a fixed layout outside them does not compile
    (overlay_frame.hpp:117-133). These limits apply to the placement's alpha; nothing in the code today calls
    `SetOverlayAlpha` with any other value.
  - The notices are pinned sentence for sentence by tests/test_camera_hud_command.py (poc-scope.md:175-176); the
    synthetic boxes notice says "In any scheduled pause the panel must go blank within about a second" (card:81).

---

## 8. What is not known, and can only be learned on the headset

1. Whether `HideOverlay` alone takes the last picture out of the wearer's view on the Frame, and how soon (the
   approved pause observation asks this; E110 has one ambiguous answer).
2. If it does not: whether the picture stays solid, fades or flickers, and whether it stays until the next frame,
   the clear, the destroy or the shutdown.
3. Whether `IsOverlayVisible` false or `VREvent_OverlayHidden` corresponds to anything on the display.
4. Whether `SetOverlayAlpha(0)` on this runtime removes the picture, how soon, and whether it does so on a visible
   overlay, a hidden one, or both; whether a later `SetOverlayAlpha(1)` or `ShowOverlay` brings the old picture back.
5. Whether uploading a fully transparent picture (`SetOverlayRaw` of zero-alpha pixels) removes the old picture,
   how soon after the call returns, and whether `VREvent_ImageLoaded` marks it (the bridge does not watch for it).
6. Whether `SetOverlayColor`, a flag such as `IgnoreTextureAlpha` / `IsPremultiplied`, the sort order, the width
   or the transform have any use here; the header gives none of their timing.
7. What made the compositor crash at E109's end (SIGBUS in its render thread): the cycling (22 hides, 21 shows,
   6 clears), the back-to-back close, the camera side ending, or something else. No log line names an overlay,
   texture or buffer.
8. Whether any added call during a run (an alpha change at every withdrawal and every show, or an extra upload at
   every withdrawal) or at the end raises that risk; nothing on the fake runtime can show it. E110 is one clean
   paced end after one withdrawal, with no camera.
9. Whether the paced retirement prevents E109's crash (row L23: "needs an end like E109's").
10. The real delay between any call and the display; the Frame's runtime has never been measured at the display
    (no instrument looks at it, e110.md:142).
11. Whether the keepalive's hide every 2 s on a hidden panel matters to the compositor or to the picture (E110 had
    one; the pause observation will have about 40).
12. The bound on `SetOverlayRaw` data; how long the runtime reads the buffer after the call returns.
