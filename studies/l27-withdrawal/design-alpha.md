# Row L27 step (3): design "alpha" (key design-alpha)

Written 2026-12-06. A design study for the owner's decision 4 of "Stable version 1" (docs/live-capture.md:364-368).
It decides nothing. It applies only if the approved pause observation shows the boxes staying, fading or
flickering in a pause (live-capture.md:222). Nothing here ran on a headset.

Paths. S = `/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad`.
T = `S/l27w/tree` (main c4cd8ab, native code the same as the headset's 357b45b; read only).
P = `S/l27w/design-alpha/tree` (my copy of T with the prototype; built there).
The patch: `S/l27w/design-alpha/prototype.patch`. File:line references are to T unless marked P.

Tags: **[code]** read in the source; **[header]** quoted from `T/.cache/openvr/headers/openvr.h` (SDK 2.15.6,
`IVROverlay_028`; it describes the interface, not the Frame's runtime, SteamVR 2.19.5); **[E108] [E109] [E110]**
the evidence entries; **[ran-fake]** something I ran here on the fake runtime (no display, no device);
**[inference]** my reading, not stated by any source.

---

## 0. The design in five sentences

1. Before every hide that follows a show, the bridge sets the overlay's alpha to zero (`SetOverlayAlpha(handle,
   0)`), reads it back once (`GetOverlayAlpha`, recorded, never judged), then makes the same `HideOverlay` it makes
   today. The hide stays.
2. Right after the next `ShowOverlay` (which always follows an upload), the bridge sets the alpha back to the
   placement's value (1.0, `kHudOpacity` / the layout's `opacity`).
3. A hide that follows no show (the keepalive's hide in a pause, the hide at connect, a hide on a panel already
   lowered) makes no alpha call. So does the retirement after the client's final hide.
4. At an end with the panel up (a signal, the parent's death, an error while shown), the retirement's hide step
   sets the alpha to zero just before its hide. Nothing is ever set back at an end. No call is added between a hide
   and the clear, the destroy or the shutdown.
5. A refused alpha call ends the run (the hide is still made first), and the paced retirement follows as today.

The rule the code keeps is one flag pair (P tools/overlay_bridge.hpp:163-169, the prototype's
`alpha_zero_due` / `alpha_lowered`): a successful show makes a zero due; a successful zero makes the placement's
alpha owed back at the next show.

## 1. Why this order, and why the hide stays

**Why keep the hide.**
- Row G9 asks for "the runtime reporting the panel not visible" (live-capture.md:1305). The report's
  `api_hidden_ns` / `hidden_event_ns`, the settle rule (rendering.cpp:131-141, sensing.cpp:300-311) and the paced
  retirement's confirmation (lifecycle.cpp:114-143) all read `IsOverlayVisible` and `VREvent_OverlayHidden`.
  The header ties both to the hide alone: "VREvent_OverlayShown and VREvent_OverlayHidden reflect changes to this
  value" (openvr.h:4433) [header]. An alpha change has no event and no visible reading. Without the hide the
  bridge would have no runtime answer at all, and every row and report field that names one would need rewriting.
- If the hide does take the overlay out of composition, the compositor stops drawing it in the pause. The header
  says of the hidden event: "Indicates that an overlay is no longer visible to someone and doesn't need to render
  frames" (openvr.h:922) [header]. With alpha zero alone the overlay stays "visible" for the whole pause, and the
  header says nothing about whether a quad at alpha 0 is skipped or drawn [header, by its silence]. So alpha alone
  could keep the compositor composing a transparent quad for every pause, which today's bridge never asks.
- The keepalive turns into a hide on an empty panel (rendering.cpp:85-93; sensing.cpp:231-244). Keeping the hide
  keeps that behaviour and its report lines as they are.

**Why alpha before the hide, not after.**
- The header does not say whether a setter called on a hidden overlay is applied, kept for the next show, or
  dropped: "Sets the alpha of the overlay quad. Use 1.0 for 100 percent opacity to 0.0 for 0 percent opacity."
  (openvr.h:4329) is all it says [header]. Calling it while the overlay is still visible is the case where an
  applied alpha would change what is drawn, if anything does [inference].
- If the hide does nothing to the display, alpha first means the picture's removal is never later than the hide.
  Alpha after the hide would make it a call after a hide during a run. That is the pattern L23's review removed for
  the texture ("no texture call microseconds after a hide during a run", rendering.cpp:123-125). An alpha call is
  not a texture call, but alpha first avoids the question.
- The cost is that a hung alpha call delays the hide (section 4).

**Why restore after the show, not before it.**
- The upload has returned before either call (sensing.cpp:426-439; `present()` comes after `upload()`), so both
  orders restore the alpha over the new picture.
- Show first, alpha last means the alpha is the last step. If `ShowOverlay` is refused, `check()` throws before the
  restore (P rendering.cpp:90-101), and the panel stays at alpha zero, which shows nothing. Fail-safe.
- After a take-down the frame is uploaded while taken down. `present()` then calls a hide (rendering.cpp:85-93),
  and the alpha stays zero until the client's show request calls `ShowOverlay` and the restore. So the alpha comes
  back only when the client asks for the panel, as the show does today.
- Not done: waiting for `VREvent_ImageLoaded` before the restore. The header has "Sent to overlays when a
  SetOverlayRaw or SetOverlayFromFile call finishes loading" (openvr.h:929) [header], which suggests loading can
  end after the call returns [inference]. Today's show has the same exposure. See section 9.

## 2. The exact calls (point 1 of the task)

`A(x)` = `SetOverlayAlpha(handle, x)`; `G` = `GetOverlayAlpha` (read back, recorded); `p` = the placement's alpha
(1.0). `IsOverlayVisible` and `PollNextOverlayEvent` are as today and left out.

| Moment | Today (T) [code] | This design (P) [code], [ran-fake] |
| --- | --- | --- |
| Connect | `A(p)`, transform, `HideOverlay` (lifecycle.cpp:73-76, rendering.cpp:72-82) | unchanged (no show yet, no zero due) |
| Frame presented, panel up | `SetOverlayRaw`, `ShowOverlay` | unchanged (no restore owed) |
| Expiry withdrawal | `HideOverlay`, readings and events up to 250 ms (rendering.cpp:107-130) | `A(0)`, `G`, `HideOverlay`, then the same readings and events (P rendering.cpp:149) |
| Take-down asked by the client | `HideOverlay` (rendering.cpp:93) | `A(0)`, `G`, `HideOverlay` (P rendering.cpp:103-111) |
| Keepalive during a pause (show request, no image) | `HideOverlay`, `no_image` | unchanged: `HideOverlay` only, no alpha call |
| Next frame after an expiry | `SetOverlayRaw`, `ShowOverlay` | `SetOverlayRaw`, `ShowOverlay`, `A(p)` |
| Next frame after a take-down | `SetOverlayRaw`, `HideOverlay`; then on the client's show request `ShowOverlay` | `SetOverlayRaw`, `HideOverlay` (no alpha call); then `ShowOverlay`, `A(p)` |
| Frame whose upload returned after its deadline (`expired_before_show`) | `HideOverlay` (sensing.cpp:431-436) | `A(0)`, `G`, `HideOverlay` if a show came since the last zero; else `HideOverlay` |
| Client's final hide, then the stop | `HideOverlay`; then the retirement | `A(0)`, `G`, `HideOverlay`; then the retirement |
| Paced retirement after the client's final hide | `HideOverlay`, confirm (<= 250 ms), 250 ms, `ClearOverlayTexture`, 250 ms, `DestroyOverlay`, 250 ms, `VR_Shutdown` (lifecycle.cpp:87-174) | unchanged, call for call (alpha already zero) |
| Retirement at an end with the panel up (SIGTERM, SIGHUP, parent death, error while shown) | the same retirement | `A(0)`, `G`, then the same retirement, in the hide step before its `HideOverlay` (P lifecycle.cpp:105-110) |
| End that arrives during a withdrawal's settle | `finish_pending()` gives the rest of the bound, then the retirement (sensing.cpp:350-359, :451-457) | unchanged: the zero was made before the withdrawal's hide, so the retirement makes no alpha call |

The fake runtime's log of one prototype run (P tests/test_alpha_withdrawal.py,
`test_expiry_keepalive_next_frame_take_down_and_end`) [ran-fake]:

```
A1, HideOverlay                    connect
SetOverlayRaw, ShowOverlay         frame 1
A0, HideOverlay                    its expiry
HideOverlay, HideOverlay           two keepalives: no alpha call
SetOverlayRaw, ShowOverlay, A1     frame 2
A0, HideOverlay                    take-down
SetOverlayRaw, HideOverlay         frame 3 while taken down
ShowOverlay, A1                    its show request
A0, HideOverlay                    the client's final hide
HideOverlay, ClearOverlayTexture, DestroyOverlay   the retirement, unchanged (paced; assert_paced passed)
```

**Unchanged:** the texture is never cleared during a run (`texture_cleared` stays false); the retirement's steps,
order, settles (250, 250, 250 ms) and confirmation; the keepalive; the connect; the protocol (no new opcode, no new
value of opcode 5); the client's packets; the settle bound (250 ms from the hide's return); the fatal rules for a
refused or unconfirmed hide.

## 3. What changes (point 2)

**Bridge (native)** — all in the prototype except the comments:
- `tools/overlay_bridge.hpp`: `kWithdrawnAlpha = 0.0f` (not a contract value); `struct AlphaCall`; `Withdrawal::alpha`;
  `RetirementTimes::alpha`; `Overlay::alpha_zero_due`, `alpha_lowered`, two counts, `last_alpha`, `last_restore*`,
  `alpha_zero()`; `emit_visibility_returned` takes the overlay. Stale comments to fix: hpp:178-181 (says the
  withdrawal clears the texture).
- `tools/overlay_bridge_rendering.cpp`: `visibility()` (zero before the hide, restore after the show), new
  `alpha_zero()`, `withdraw()` (one line before `note_hide_call()`).
- `tools/overlay_bridge_sensing.cpp`: `expired()` ends the run on a refused alpha after writing the line (P
  sensing.cpp:334-338); `visibility_request()` resets the per-request record; the two `emit_visibility_returned`
  calls. Stale comments: sensing.cpp:260 ("every 2 ms"), :291-292 ("hide, confirm, clear").
- `tools/overlay_bridge_lifecycle.cpp`: `close()`'s hide step calls `alpha_zero()` before its hide; `ok` also needs
  the alpha (P lifecycle.cpp:163).
- `tools/overlay_bridge_reporting.cpp`: `frame_expired` gets `alpha_zero_attempted`, `alpha_zero_called_ns`,
  `alpha_zero_returned_ns`, `alpha_zero_ok`, `alpha_zero_error`, `api_alpha_after_zero`; the `hide_returned` /
  `show_returned` lines get `alpha_zero_*` and `alpha_restored`, `alpha_restore_called_ns`,
  `alpha_restore_returned_ns`; `retirement_times` gets `alpha_zero_attempted`, `alpha_zero_called_ns`,
  `alpha_zero_returned_ns`, `alpha_zero_ok`; the final report gets `alpha_lowered_count`, `alpha_restored_count`;
  `cleanup_failure_reason` may be `retirement_alpha_refused`.
- `tools/overlay_frame.hpp`: comments only (59-61). `tools/hud_contract.hpp`: nothing.

**Python client and reports** (not in the prototype):
- `sightcircuit/observed_frames.py:62-66` `EXPIRY_EVENT_FIELDS`: add the alpha fields, or the client drops them
  (the map, section 7). The visibility records (observed_frames.py:71-72 and the line parser) to keep
  `alpha_restored` if the report wants it.
- `sightcircuit/hud/synthetic_rows.py:305-382` `_stops`: add `alpha_zero_called_after_deadline_ms`,
  `alpha_zero_returned_after_deadline_ms`, `alpha_zero_ok`, `api_alpha_after_zero`; `within_bound` also needs
  `alpha_zero_ok` true; "called within one poll" measured from `alpha_zero_called_ns` (section 5). Report schema
  version bump if the project pins one for this report.
- `sightcircuit/hud/camera_stage.py`: wherever expiry events are judged (the tests at test_camera_hud_stage.py:1784
  check `("hidden", True, False, False)`), add the alpha.
- The report template and the pause card's expectations (`texture_cleared` false stays; add `alpha_zero_ok` true at
  each stop, `alpha_lowered_count` and `alpha_restored_count`).

**What a scope record, a manifest or a digest binds** [code, from the map, section 7, checked]:
- `kContractDigest` (hud_contract.hpp:130) does not change: `kWithdrawnAlpha` is in overlay_bridge.hpp, not in
  `sightcircuit/hud/contract.py` or the generated header. The placement limits (`kPanelOpacityMin = 0.2`,
  hud_contract.hpp:120-121) bound settings and layouts only (rendering.cpp:54; overlay_frame.hpp:117-133); the
  design does not touch them. A test should pin that `kWithdrawnAlpha` is used only in `alpha_zero()`.
- Layout `config_digest` (contract.py:205-211), bound by the scope record and listed in the manifest: unchanged (no
  `HudConfig` / `BoxPanelConfig` field changes).
- The checkpoint manifest pins the bridge binary and its native sources and every `sightcircuit` module
  (manifest.py:59, :70-72): any change means a new commit, a rebuild of the bridge on the Frame, a new manifest
  and a new one-run scope record. That is the same as any code change; nothing more (no helper rebuild, no
  watcher rebuild, no new record field).
- The wearer-facing notice ("In any scheduled pause the panel must go blank within about a second", card:81) does
  not need to change.

## 4. Failure handling (point 4)

| Case | What the bridge does | Panel at the end |
| --- | --- | --- |
| `A(0)` refused at an expiry | the hide is still made at once; the `frame_expired` line says `alpha_zero_ok: false` and the error; the run ends `SetOverlayAlpha:<error>` (P sensing.cpp:334-338); the retirement tries `A(0)` again (the zero is still due), then hide, clear, destroy, paced | retired; `cleanup_ok` true if the retry succeeded [ran-fake: `test_a_refused_alpha_at_an_expiry_still_hides_ends_the_run_and_the_retirement_tries_again`] |
| `A(0)` refused at a take-down | the hide is still made; the `hide_returned` line carries the error; the run ends; the retirement as above | retired |
| `A(p)` refused at a show | the run ends; the panel is shown at alpha zero (nothing drawn, if the alpha works at all); the retirement makes `A(0)` again (a show set the zero due), then the paced steps | retired |
| `A(0)` refused in the retirement | hide, clear, destroy still run (each step runs even if an earlier failed, overlay_frame.hpp:230-238); `cleanup_ok` false, `status: cleanup_failure`, `cleanup_failure_reason: retirement_alpha_refused`; the client's check of the native report (camera_stage.py:576 needs `cleanup_ok` true) marks the run unclean and the wearer is asked | retired [ran-fake: `test_a_refused_alpha_in_the_retirement_still_retires_and_is_not_clean`] |
| `A(0)` hangs during a run | the loop is one thread: the hide waits behind it. The run step watchdog (`kWatchdogStallSeconds = 5`, re-armed per loop step, hpp:43; sensing.cpp:254) ends the bridge. Same class as a hung `HideOverlay` today | whether SteamVR removes a killed bridge's overlay is not shown on the Frame (the fourth review, live-capture.md:666) |
| `A(0)` hangs in the retirement | the step alarm (`kRetireStepAlarmSeconds = 3`, hpp:50) ends the bridge before its hide | as above |
| `A(0)` slow but returns | the hide is delayed by the alpha's own time; the line shows both times [ran-fake: a 120 ms alpha delayed `hide_called_ns` 115+ ms after the deadline] | retired |
| Runtime returns OK and ignores the alpha | nothing in the bridge can tell; `api_alpha_after_zero` shows what the runtime holds (on the fake, 1.0 when told to ignore), recorded, not judged [ran-fake] | as today: the design adds nothing; only the wearer can tell |
| End (stop, EOF, signal, parent death) during a withdrawal | unchanged: `finish_pending()` then the retirement; the alpha is already zero | retired |
| Signal with the panel up | the retirement makes `A(0)` before its hide [ran-fake: `test_a_signal_with_the_panel_up_lowers_the_alpha_before_the_retirements_hide`, paced] | retired |

Why not judge `api_alpha_after_zero`: the header says `GetOverlayAlpha` "Gets the alpha of the overlay quad"
(openvr.h:4332) [header]; it is the runtime's stored value, not the display. A value other than 0 would show a
runtime that does not store the call; it would not show a runtime that stores it and draws the old picture. I would
record it only. The owner may prefer to drop `G` entirely (one IPC call fewer per withdrawal and the call set test
keeps one name fewer).

## 5. Timing and row G9 (point 3)

**What is added to the path from a deadline to the picture being gone.** Today: deadline -> noticed (one input
poll, 20 ms, sensing.cpp:262) -> `HideOverlay` called -> returned -> the runtime's reading or event. Here:
deadline -> noticed -> `A(0)` called -> returned -> `G` -> `HideOverlay` called -> returned -> reading or event.
Added before the hide: two IPC round-trips to vrcompositor. On the fake they cost microseconds [ran-fake]. On the
Frame they are not measured; the nearest figures are the Frame's other calls: `HideOverlay` returned 5.8
microseconds after its call [E108], the retirement's clear returned in 0.090 ms and its destroy in 0.053 ms [E110].
[inference] So expect well under a millisecond, but it is not known.

If the alpha removes the picture, it is gone some unknown time after `A(0)` returns; no field can be a display
time (no instrument looks at the Frame's display, e110.md:142).

**Where G9's 250 ms is measured.** Today the report measures from the frame's deadline to `hide_returned_ns` and
to the first hidden reading or event (synthetic_rows.py:331-348). Under this design:
- the origin stays the deadline (the row's own: "1,000 ms after the last frame's observation");
- "called within one 20 ms poll" should be measured at the withdrawal's first call, `alpha_zero_called_ns`, because
  that is the first call meant to take the picture away;
- the 250 ms end stays `hide_returned_ns` and the first hidden reading or event. The hide is made after the alpha
  returns, so `hide_returned_ns` within 250 ms implies the alpha returned within 250 ms too. The report adds
  `alpha_zero_returned_after_deadline_ms` beside them so the alpha's own time is visible.

**Does the row need restating?** Literally, G9 can still pass: the hide is called a few microseconds later than
today. But the row names the hide as the withdrawal, and under this design the hide is the second call. I would put
to the owner a restatement such as (the wording is the owner's): "at each of three stops a `frame_expired` record
whose withdrawal began (the overlay's alpha set to zero) within one 20 ms poll of the deadline, whose alpha call
and hide both returned OK within 250 ms after the deadline, and with the runtime reporting the panel not visible
within 250 ms after the deadline; and the wearer sees the panel gone". The owner's acceptance of 2026-11-26 ("at
each pause the panel blank within about 1 s and seen gone", poc-scope.md:177) needs no change: the wearer's
answer stays the only display evidence.

## 6. Risk to SteamVR and passthrough (point 5)

**What the design asks of the compositor that today's bridge does not.** One `SetOverlayAlpha` and one
`GetOverlayAlpha` per shown-to-hidden change, one `SetOverlayAlpha` per hidden-to-shown change. Nothing at the end
in the normal case. No texture call, no flag, no new overlay.

**How many in a 100-second run.**
- The pause observation's shape (110 s, 8 stops, card:68-74): 8 zeros at the expiries + 1 at the client's final
  hide = 9 `A(0)` and 9 `G`; 8 `A(p)` restores; plus the 1 placement at connect. About 27 alpha calls, against
  about 500 `SetOverlayRaw` and 500 `ShowOverlay` at 5 Hz and several thousand `IsOverlayVisible` the bridge
  already makes. The 40 keepalives add none.
- L-D3 (at least 75 s, 3 stops): 4 `A(0)`, 4 `G`, 3 `A(p)`, plus the placement.
- A camera run like E109 (30 s; 22 take-downs and 21 shows; its 6 expiries were on panels already taken down,
  e109.md:38): 22 `A(0)` + 22 `G` + 21 `A(p)`, about 65 calls in 30 s; the expiries add none (no show since the
  take-down).

**Why I think it is safe, and how far that goes.**
- E109's crash: SIGBUS in vrcompositor's RenderThread about 100 ms after a close that "hid, cleared, destroyed and
  disconnected within 43 microseconds", after "22 hides, 21 shows and 6 clears" (e109.md:60-71, :85-88). "Not
  shown: the cause of the compositor's crash" (e109.md:110). E108 cleared once mid-run and once at the close and the
  compositor carried on [E108]. E110 (today's bridge, no mid-run clear, paced end) survived once [E110].
- What the design keeps from L23: no texture call during a run, the paced end call for call when the client's
  final hide came first (the normal end). So the end that E110 survived is the end this design makes, plus one
  `A(0)` and `G` made before the client's final hide, about a second before the retirement's clear.
- What it adds is a scalar property of the quad. [inference] A SIGBUS is typically a touch of mapped memory that is
  gone (a shared buffer truncated or released); an alpha value is not a buffer. That is an inference about the
  signal, not knowledge of this compositor; no log line in E109 names an overlay, a texture or a buffer
  (e109.md:73-74).
- Alpha zero with the overlay "visible": only for the microseconds between `A(0)` returning and the hide, and
  between `ShowOverlay` and `A(p)`. During a pause the overlay is hidden and at alpha zero. If the hide does stop
  composition, nothing is drawn. If it does not (the case this design exists for), the compositor draws an alpha-0
  quad where it drew the stale picture before: [inference] no more work than today.
- Against it: E110 is one clean end with one withdrawal; no run on the Frame has made `SetOverlayAlpha` more than
  once per connection. The design asks for 10 to 65 such calls per run on a compositor whose crash we cannot
  explain. The fake runtime cannot show a compositor's reaction to anything.

**What would show it is not safe.** At the device check: a "Compositor exited", a crash dump, a vrcompositor or
vrserver process that is not the same before and after (E110's check, e110.md:72-75), any log line naming the
overlay near an alpha call, a change in passthrough during the run or its 30 s watch (that stops the camera
track, as the standing rule says), or the wearer seeing a flash or flicker at a pause's start or end.

## 7. What the cloud can prove, and what it cannot (point 6)

**Proven in the cloud on the fake runtime (prototype, ran):** the calls and their order at each moment of section
2; that every hide after a show comes right after an alpha zero, and that the fake's stored alpha is zero at that
hide; that keepalives, the connect and the normal retirement make no alpha call; that the retirement after a signal
with the panel up makes the zero before its hide and stays paced; that a refused alpha still hides, ends the run
and retires; that a refused retirement alpha retires and is reported unclean; that a slow alpha shows in the times;
that an ignored alpha is recorded.

**Fake runtime extensions needed** (in the prototype, `tests/fixtures/fake_vrclient.cpp`): the quad's alpha
stored (default 1.0, as the header says, openvr.h:4332) and written on every logged call's line as `"alpha"`;
`GetOverlayAlpha` answering the stored value (logged as a query); `FAKE_VR_IGNORE_ALPHA` (OK returned, nothing
stored). `FAKE_VR_SetOverlayAlpha_FAIL` and `_DELAY_MS` already work through the generic `Call` (fake_vrclient.cpp:72-81).

**Tests I would add** (the prototype's six, in `P/tests/test_alpha_withdrawal.py`, plus):
- a "picture spell" rule in `assert_nothing_shown_past_its_deadline` (test_camera_hud_stage.py:1757-1787): a spell
  is a run of calls with `visible` true and `alpha` > 0; it must end before each deadline. This catches a hide
  without its zero, and a restore before a show.
- `test_overlay_bridge.py`: `GetOverlayAlpha` in the call set (470-494); `result.alpha = alpha_zero();` between
  `already_not_visible` and `note_hide_call()` in the order test (446-452); `kWithdrawnAlpha` used only in
  `alpha_zero()`; no `SetOverlayAlpha` in the retirement's clear and destroy steps.
- `test_fixed_hud_runtime.py:180-188`: the placement's alpha once, plus exactly one zero per withdrawal.
- `test_camera_hud_stage.py:1749-1750`, `test_box_panel_bridge.py:358`: "exactly one `SetOverlayAlpha`" becomes "one
  at the placement's value, and zeros and restores in pairs".
- Python: the stop events and `within_bound` with the alpha fields; the client keeping them.

**Only the headset can show:** whether `A(0)` takes the picture out of the wearer's view on the Frame, how soon,
on a visible overlay; whether it holds through the pause with the overlay hidden; whether `A(p)` after the next
show brings back the new picture and not, for a moment, the old one; whether anything flickers; the real times;
and whether the compositor and passthrough stay unchanged.

## 8. The device check (point 7)

**One synthetic run on the headset, no camera**, on the rebuilt bridge, under its own scope record. It must show:
1. In the report, at every stop: `alpha_zero_attempted` and `alpha_zero_ok` true, `api_alpha_after_zero` 0, the
   alpha called within one poll of the deadline, `hide_ok` true, settled within 250 ms of the deadline,
   `texture_cleared` false; `alpha_lowered_count` = stops + 1 (the final hide), `alpha_restored_count` = stops;
   the retirement with `alpha_zero_attempted` false and paced as in E110; `cleanup_ok` true.
2. From the wearer, told beforehand the number and length of the pauses and using the pause card's call-outs
   ("gone", "back", "stuck", "faint"; card:85-87): "gone" at each pause within about a second of its expected time,
   nothing seen of any box or name during the pause (not faint, not flickering), "back" at its end with the
   counter advanced, and at the end "went away, nothing else". Asked at once afterwards: the card's seven questions
   (card:98-106), plus one: "When the boxes came back, did you see, even briefly, the old picture or the old
   number before the new one?"
3. SteamVR: the same vrserver and vrcompositor processes before and after, no crash dump, passthrough unchanged
   during the run and for the 30 s watch.

**Can the first counted L-D3 (G9's run) be both?** My answer: yes, if the owner agrees and the L-D3 card adds
the pause call-outs and the extra question. Row L-D3 already asks the wearer to see the panel blank at each stop,
nothing displayed past its deadline, the counter advancing, and passthrough normal (live-capture.md:703); that is
everything item 2 asks, with three stops. The report checks of item 1 are G9's with the alpha added. It saves one
sitting slot and one record.

Against it: three stops are less evidence than the observation's eight; if the change fails, G9's run is spent
and both repeat after another native change; and the check is only readable against the pause observation's
result (the hide alone did not clear). If the observation's result was unclear, a separate check with eight
pauses is the better first run. The design adds no mode that skips the hide, so no run can show the alpha alone.

## 9. Size and order (point 8)

Size: S to M in the cloud, then one device run.
1. Bridge (about 120 lines with the report fields; the prototype is 116 lines across five native files and the
   fake), with the stale comments fixed. A native review, as L23 had.
2. Fake runtime (in the prototype).
3. Tests: the new module (six tests, about 8 s here) and the six or so existing assertions that pin one alpha call
   or the call set.
4. Python: `EXPIRY_EVENT_FIELDS`, `_stops`, the camera stage's expiry check, the report template.
5. Documents: docs/reference/overlay.md (withdrawal and retirement), hud-runtime.md, box-panel.md, camera-hud.md,
   docs/guides/camera-hud.md, the L-D3 card, and the proposed G9 restatement put to the owner. Row L27's own text
   is changed only on the owner's word.
6. Rebuild on the Frame, new manifest, new record; the device check (section 8).

**Unproven after all of it:** why the hide alone did not clear the view (if it did not); the cause of E109's crash
and whether the paced end prevents it (an end like E109's needs the camera side); any display time; whether a
camera run's 20-plus zero/restore pairs in 30 s are as harmless as a synthetic run's handful.

## 10. The strongest argument against this design (point 9)

Nothing makes the alpha more likely to work than the hide. The header is as silent on one as on the other: no
timing, no word on a hidden overlay, no word on whether a quad at alpha 0 is skipped. If the Frame's runtime keeps
showing a hidden overlay's last picture because of something below the overlay interface (for example the
compositor reusing the last composed layer while the overlay produces nothing new), a quad property such as the
alpha may be held the same way, and the boxes stay. Then the design costs a native change, a review, a rebuild, a
record and a device run, adds tens of calls per run to a compositor whose crash we cannot explain, and teaches
only that the alpha does not help either. A transparent upload changes the pixels themselves and may survive that
case better; it brings back a texture call during a run, which L23 removed. Smaller points against: alpha first
puts the hide behind a call that could hang; the restore right after the show may show the old picture for a
moment if the upload loads after it returns; and no run of this design can separate the alpha's effect from the
hide's.

## 11. What I ran, and what I only read

Ran, all in my copies (T was not touched; `tests/test_frame_claude_install.py` was not run in any form):
1. `cp -a S/l27w/tree S/l27w/design-alpha/tree`; edited the five native files and the fake runtime; `bash
   scripts/build_overlay_bridge.sh` in P: built (SHA-256 fd93c870...).
2. `python -m unittest tests.test_alpha_withdrawal` in P: 6 tests, OK (one test first failed: see 4).
3. `python -m unittest tests.test_overlay_bridge tests.test_fixed_hud_runtime` in P: 70 tests, 2 failures, both the
   intended changes: the call set now has `GetOverlayAlpha`
   (`test_the_bridge_names_no_openvr_call_outside_the_present_set`), and the placement test counts 2
   `SetOverlayAlpha` calls where it pins 1
   (`test_the_placement_is_applied_once_and_a_tile_is_hidden_at_its_deadline_with_silent_stdin`, "(1, 2, 1) != (1,
   1, 1)").
4. A side finding, on the UNMODIFIED bridge (a second copy, `S/l27w/design-alpha/orig`, T's own built binary), with
   my scratch tests `orig/tests/test_seq_orig.py` and `test_seq_orig2.py`: with `FAKE_VR_HIDE_LAG_MS=10`, any run
   with a take-down followed by a frame and a show request ends `cleanup_failure`, `retirement_hide_unconfirmed`
   (3 of 3 repeats; 4 of 4 such variants); without the lag, or without the take-down, it ends clean. [inference]
   The fake cancels a hide still due when a show follows (fake_vrclient.cpp, `ShowOverlay`: "A show cancels a hide
   still due"), so the frame's hide (`present()` with the panel taken down) never gets its answer, and the
   bridge's in-order bookkeeping then never credits the retirement's hide. Whether the Frame's runtime behaves like
   that is not known. It does not touch the synthetic pause observation (no take-down before the final hide),
   but a camera run (take-down, frame, show) could end "unclean" for this reason. It is outside this design;
   worth its own look. My long-sequence prototype test runs without the lag for this reason.
5. `S/l27w/design-alpha/other_tests.out`: tests.test_box_panel_bridge, tests.test_camera_hud_stage and
   tests.test_hud_box_panel on the prototype (result in section 12).

Read only: everything else (the documents, the evidence entries, the header, the Python client).

## 12. Other modules on the prototype

Ran in P, after the prototype: `python -m unittest tests.test_box_panel_bridge tests.test_camera_hud_stage
tests.test_hud_box_panel` (output in `S/l27w/design-alpha/other_tests.out`): 133 tests in 234.8 s, 12 failures and
1 error. All 13 are the assertions that pin exactly one `SetOverlayAlpha` call per run, which this design changes on
purpose:
- 11 in `assert_retired` at tests/test_camera_hud_stage.py:1750 ("2 != 1 : SetOverlayAlpha" eight times, "4 != 1"
  three times: a run with one or with two hide-after-show changes);
- 1 in the placement test inherited by tests/test_box_panel_bridge.py (`BoxPanelRuntimeTests`, "(1, 2, 1) != (1, 1,
  1)");
- 1 error at tests/test_box_panel_bridge.py:358 (`alpha, = [...]`: "too many values to unpack").
No other assertion failed in these modules. Each would be changed to "one call at the placement's value, then zeros
and restores in pairs" (section 7). Together with section 11 item 3, that is 15 pinned assertions to change across
four modules, and no behaviour failure found on the fake runtime.
