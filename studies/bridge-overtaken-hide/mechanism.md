# retirement_hide_unconfirmed after a late hide: the mechanism (key "mechanism")

**First line: under model (a), with no hidden event for an overtaken hide or a hide on a hidden overlay, a camera-like sequence with 200 ms gaps ends clean at hide lags of 10, 50 and 150 ms (6 of 6 each). It fails only when a show comes inside the hide's lag. So the defect needs a show that overtakes a hide still due. It is not certain on the headset, but it is not only a quirk of the fake: under model (a), which is the header's literal reading, it fails exactly as on the fake's default.**

Written 2026-12-06. Investigation only, on the fake runtime in the cloud. Nothing ran on a headset. Nothing was committed, pushed or posted.

S = `S`. T = `S/l27w/tree` (main c4cd8ab, read only). M = `S/rhu/mechanism/tree` (my copy of T). File:line references are to T unless marked M.

Tags: **[ran]** I ran it here on the fake runtime. **[code]** I read it in the source. **[header]** quoted from `T/.cache/openvr/headers/openvr.h`. **[E108] [E109] [E110]** the evidence entries (headset reports relayed by the Frame manager, not checked from the cloud). **[inference]** my reading; no source states it.

## 0. Answer in short

- **Cause [ran][code].** The bridge keeps a queue of the shows and hides it has called, oldest first (`outstanding`). An answer is credited only to the call at the front of the queue. A hidden answer (a false reading or a hidden event) credits hides at the front. A shown answer credits shows at the front (sensing.cpp:116-122, :134-138). Suppose a `ShowOverlay` is called while a hide in that queue has not yet taken effect, and the runtime then never answers that hide. On the fake, the show cancels the hide still due (fake_vrclient.cpp:184), so no hidden event and no false reading ever follow for it. The hide then sits at the front for good. The show's own answer is dropped, because the front is a hide (sensing.cpp:116, :134). The next hidden answer, which belongs to a later hide, pops the stale hide block. But that later hide now sits behind a show that will never be answered. The queue stays one block out of step with the runtime. It never catches up: I tried up to six later camera cycles and up to three overtakes, and every run failed. The retirement's hide is credited only when it is the latest hide and is popped from the queue (lifecycle.cpp:123-126, :135-138; sensing.cpp:120, :135). It never is, so neither the reading nor the event confirms it. `times.confirmed()` is false and `ok` is false (lifecycle.cpp:160). The report says `status: cleanup_failure`, `cleanup_failure_reason: retirement_hide_unconfirmed`, exit 1 (reporting.cpp:295-298). In the fake the panel did go: `visible` was false 10 ms after the retirement's hide, and the hidden event arrived. The failure is in the bookkeeping, not on the display.
- **Worse than the end [ran].** After such an overtake, any later expiry withdrawal that no frame supersedes within 250 ms is never settled. That includes an expiry while the panel is taken down, which E109 had 6 times in 30 s. The bridge then ends the run at once with `overlay_visible_after_hide` (sensing.cpp:300-308): stage status `error`, exit 1 (section 5).
- **Rule [ran].** The run ends unconfirmed if and only if some `ShowOverlay` is called before an outstanding `HideOverlay` has taken effect, and the runtime does not answer that overtaken hide (section 3).
- **Whose fault.** The bookkeeping. Under model (b), a runtime that answers every hide in call order, nothing fails. Under model (a1), which is the header's own wording ("Reflects IVROverlay::IsOverlayVisible() becoming false"), it fails exactly as on the fake's default. The header comment on the queue describes a rule that would avoid this: "an event the first outstanding call of its kind (a call before it that had no event of its own is taken as passed)" (overlay_bridge.hpp:129-131). The code does not do that. It returns at sensing.cpp:116 when the front is of the other kind.
- **Camera exposure at E110's lag (at most about 10 ms) [code][ran].** A take-down and the next frame are at least one processing time apart, usually about 200 ms, so they do not trigger it. The keepalive does not trigger it either. One trigger remains: a stall of about 800 ms or more while a box is shown, after which the next frame arrives within about 10-25 ms after the shown tile's deadline. Through the real camera stage on the fake, at lag 10, this failed 10 of 10 when the frame came 3.4-14 ms after the deadline and was clean 5 of 5 at 33 ms. If the headset's lag is ever 200 ms or more, nearly every take-down then return fails: through the stage, alternating rows at 5 a second were clean at lags 10, 100, 150 and 180 ms and failed 5 of 5 at 250 ms. The real lag is known only from two E110 samples, each at most 10.1 ms.

## 1. Reproduction

### 1.1 Build [ran]
`cp -a S/l27w/tree S/rhu/mechanism/tree`, then `bash scripts/build_overlay_bridge.sh` in M: exit 0. The binary's SHA-256 is `39d593a5…0423` (T's own is `ee95fcb4…b654`). As the map already noted, the build is not byte-reproducible across directories. The native sources are T's, unchanged.

### 1.2 The study's scratch tests, in M, with M's binary [ran]
- `tests.test_seq_orig`, run twice (load 0.22 to 0.27): 6 of 6 attempts `1 cleanup_failure retirement_hide_unconfirmed None`.
- `tests.test_seq_orig2`, run twice (load 0.24 to 0.27): identical both times. With lag 10, every variant with a take-down failed (4 variants × 2 runs = 8 of 8), and every variant without one was clean (8 of 8). Without the lag, all 16 were clean.

### 1.3 My own driver [ran]
`S/rhu/mechanism/drv.py` drives the bridge through `tests/test_fixed_hud_runtime.py`'s `Run` class with a small step language. `sweep.py` holds the batches. Outcomes are counted per batch, and the load average (first field of /proc/loadavg) is noted before and after each batch.

Smallest failing sequence: **frame; take-down (hide request); show request at once; stop.** No second frame is needed. The client always puts a frame between the take-down and the show (observed_frames.py:668-682). The bridge does not need it.

| Sequence (lag 10 unless said) | Outcome | Load |
| --- | --- | --- |
| frame, take-down, show at once | unconfirmed 12/12; pinned to CPU 2: 10/10 | 0.16-0.21 |
| frame, take-down, frame at once, show at once | unconfirmed 12/12; pinned: 10/10 | 0.16-0.21 |
| the same, no lag | clean 12/12; pinned: 10/10 | ~0.1-0.2 |
| frame, take-down, frame 50 ms later, show at once | clean 12/12 | ~0.2 |
| frame, take-down, frame 200 ms later, show | pinned: clean 10/10 | 0.11 |
| frame, take-down, frame at once (no show) | clean 5/5 | 0.19 |

### 1.4 Logs of one failing and one clean run [ran]
The full logs have every bridge line with the time it was read, every fake call, every `IsOverlayVisible` and `PollNextOverlayEvent` query, and the event each poll handed out. Files: `S/rhu/mechanism/log_fail_B.txt` (smallest failing sequence), `log_fail_A.txt` (with the frame), `log_clean_D.txt` (frame 50 ms after the take-down), and their `.json` (all fields). Times are in ms from the first frame sent. Bridge lines are placed when the driver read them, so each line's own time fields are in its text. Repeated identical queries are folded. The fake's log gained the polled event (an investigation change, section 4.1). Failing run B (frame, take-down, show at once), condensed:

```
 -0.505 FAKE   HideOverlay visible_after=False                (connect: configure() -> visibility(), no image)
  0.622 FAKE   SetOverlayRaw ; 0.630 ShowOverlay visible_after=True ; 0.677 Poll -> 'shown'
  0.906 BRIDGE frame_presented {visible: true}
  1.085 CLIENT sent_hide 1
  1.160 FAKE   HideOverlay visible_after=True                 (take-down; due at +10 ms)
  1.322 BRIDGE hide_requested {cycle 1}   1.472 hide_returned {HideOverlay, ok}
  1.510 CLIENT sent_show 2
  1.544-1.556 FAKE IsOverlayVisible true (x3), Poll -> none
  1.589 FAKE   ShowOverlay visible_after=True                 (cancels the take-down's hide; pushes 'shown')
  1.616 FAKE   Poll -> 'shown'
  1.735 BRIDGE visibility_api_reading {cycle 1, hide, outcome superseded}
  1.943 BRIDGE visibility_event_missing {cycle 1, waited_ns 405132}
  2.099 BRIDGE show_requested {cycle 2}   2.255 show_returned {ShowOverlay, ok}
  2.286 CLIENT sent_stop
  2.363 FAKE   HideOverlay visible_after=True                 (retirement's hide)
  2.469 BRIDGE visibility_api_reading {cycle 2, show, turned 0.049 ms}   2.569 overlay_shown {cycle 2}
 12.497 FAKE   IsOverlayVisible false ; 12.524 Poll -> 'hidden'   (the retirement's hide took effect)
 22.7 ... 257.3 FAKE IsOverlayVisible false / Poll none every ~10 ms (the confirmation loop to its bound)
507.420 FAKE   ClearOverlayTexture ; 757.577 DestroyOverlay
1009.0  BRIDGE closed {status cleanup_failure, cleanup_ok false, cleanup_failure_reason retirement_hide_unconfirmed,
               retirement_hide_confirmed false, visibility_events_missing 1, hide_confirmed_by null,
               api_hidden_ns null, hidden_event_ns null, settle_after_hide_ms ~506}
```

Clean run D (frame, take-down, frame 50 ms later, show at once), condensed:

```
  0.971 FAKE   HideOverlay (take-down)        21.283 Poll -> 'hidden'
 21.640 BRIDGE visibility_api_reading {cycle 1, hide, turned 20.25 ms}   21.737 overlay_hidden {cycle 1}
 51.918 FAKE   SetOverlayRaw ; 51.926 HideOverlay visible_after=False   (present(), taken down: a no-op hide)
 52.336 FAKE   ShowOverlay visible_after=True ; 52.372 Poll -> 'shown'  (cancels the no-op hide; harmless)
 54.6/54.9 BRIDGE show_requested / show_returned ; 55.07 api_reading turned ; 55.13 overlay_shown
 55.142 FAKE   HideOverlay (retirement) ; 65.330 Poll -> 'hidden'
315.5 Clear ; 565.7 Destroy ; 816.9 BRIDGE closed {status closed, cleanup_ok true, retirement_hide_confirmed true}
```

### 1.5 The bookkeeping, traced [ran]
To show the queue itself, I built a second copy, `S/rhu/mechanism/trace/tree`. Its bridge adds one trace line per bookkeeping step to `$BRIDGE_TRACE`. The patch is `S/rhu/mechanism/trace/trace.patch`: wrappers only, with no change to any decision. Failing run A (frame, take-down, frame, show at once; lag 10):

```
  0.687 ShowOverlay noted   outstanding=[S2]           known_visible=0
  0.756 event shown         outstanding=[]             known_visible=1
  1.158 HideOverlay noted   outstanding=[H3]           latest_hide=3      (take-down)
  2.131 HideOverlay noted   outstanding=[H3 H4]        latest_hide=4      (present() of frame 2, taken down)
  2.574 ShowOverlay noted   outstanding=[H3 H4 S5]                        (show request; the fake cancels H3, H4)
  2.613 event shown         outstanding=[H3 H4 S5]     (unchanged: front is a hide, sensing.cpp:116)
  3.258 HideOverlay noted   outstanding=[H3 H4 S5 H6]  latest_hide=6      (retirement's hide)
 13.462 reading false       outstanding=[S5 H6]        known_visible=0 owed_hidden=2   (pops H3 H4 only)
 13.473 event hidden        outstanding=[S5 H6]        owed_hidden=1   (consumed as owed; H6 never credited)
```

Files: `S/rhu/mechanism/trace/*.trace` with `*.json`, and `fmtt.py` to merge them.

## 2. The mechanism, step by step [code], with what the fake does [code][ran]

### 2.1 Every HideOverlay and ShowOverlay call, and what each enters in the queue
- **`visibility()`** (rendering.cpp:83-94) calls `ShowOverlay` and then `note_show_call()` if `config.visible && has_image` (:85-91). Otherwise it calls `note_hide_call()` and then `HideOverlay` (:93). It is used:
  - at connect, the end of `configure()` (rendering.cpp:81). No image, so a hide.
  - by **present()** for each frame (rendering.cpp:99-102). After an expiry alone, `config.visible` is still true, so a show. After a take-down it is false (sensing.cpp:230), so a hide.
  - by **each visibility request** (sensing.cpp:217-247, call at :238). A take-down or the client's final hide calls a hide. A show request calls a show if `has_image`. With no image it calls a hide and answers `no_image` (:234-236, :244).
- **The expiry's withdrawal**, `withdraw()` (rendering.cpp:107-130): it polls events and reads first (:110-111), then `note_hide_call()` (:113) and `HideOverlay` (:115). It waits until `settle_withdrawal` (rendering.cpp:131-141) sees `answers_hide(hide_seq)` (hpp:139), or until 250 ms after the hide returned. A frame presented first concludes it as superseded (sensing.cpp:426 `settle(…, true)`, :303).
- **The retirement's hide**, `close()` (lifecycle.cpp:100-113): it polls events, sets `already_not_visible = nothing_outstanding_and_hidden()` (:105), then `note_hide_call()` (:106) and `HideOverlay` (:109).
- **What is entered.** `note_show_call()` (sensing.cpp:77-86): if nothing is outstanding and the overlay is answered visible, the show is not entered (one shown event is owed). Otherwise it is pushed and becomes `last_show_seq`. `note_hide_call()` (sensing.cpp:87-96): every hide becomes `latest_hide_seq`. If nothing is outstanding and the overlay is answered hidden, the hide counts as answered at once and is not entered (one hidden event is owed). Otherwise it is pushed. A refused hide is removed again (`forget_last_call`, sensing.cpp:97-101).

### 2.2 How answers are credited, and what "in order" means
- **A reading**, `read_visible()` (sensing.cpp:126-146). `IsOverlayVisible` counts only once "caught up", that is, after one reading equal to `known_visible` (:129-130). Then it pops every call at the front of the queue that asked for the state it reports (:134-138). A popped latest hide gets `latest_hide_answered` and `latest_hide_api_ns` (:135). The popped calls' events become owed (:140). A false reading that pops nothing records `latest_hide_api_ns` only as the latest hide's "second answer": it must already be answered, the queue empty, and no show called since (:142-143). **A true reading with a hide at the front answers nothing.**
- **An event**, `note_overlay_event()` (sensing.cpp:102-125). An event of one kind clears what is owed of the other kind (:113). An owed event is consumed and can serve only as a second answer (:115). If the front is of the other kind, or the queue is empty, the event "answers no call" (:116). Otherwise it pops the front run of calls of its own kind (:119-122) and sets `known_visible`. **A shown event with a hide at the front is dropped.**
- **"In order"** therefore means this: the bridge assumes every call is answered, by a reading or an event, before any later call of the other kind. The comment says so: "Events arrive in call order" (sensing.cpp:111-112). There is no rule that retires a hide which a later show has overtaken. The header comment of the queue (overlay_bridge.hpp:127-133) speaks of "the first outstanding call of its kind (a call before it that had no event of its own is taken as passed)". The code applies that only to calls of the same kind as the event (:119-122). It does not apply it to calls of the other kind in front (:116).
- **A pending hide when a show follows.** The bridge leaves it at the front of the queue. Nothing in the bridge ever removes it except a later hidden answer, and that answer then pops the stale hide in place of its own hide.

### 2.3 When an answer is given up
- **Visibility requests.** One request's event is awaited at a time (`await_visibility`, sensing.cpp:182-191). The next request reports the pending one as missing at once: `settle_visibility(request_ns, true)` (sensing.cpp:228; :184). Otherwise it is reported after 250 ms (`kVisibilityEventBoundNs`, hud_contract.hpp:108; sensing.cpp:204-216). The stop forces it too (sensing.cpp:459). A `no_image` show request waits for a shown event that cannot come. This reporting is only lines and a count: it changes nothing in the queue.
- **Withdrawal.** It is concluded at the bound; if not settled and not superseded, the bridge throws `overlay_visible_after_hide` (sensing.cpp:300-308).
- **Retirement.** The loop runs until `hide_returned_ns + 250 ms` (lifecycle.cpp:118-129), followed by one more look (:132-138).

### 2.4 Why the retirement's hide ends unconfirmed in the failing run
The retirement credits its hide only through `latest_hide_api_ns` or `latest_hide_event_ns`, and only while `hide_seq == latest_hide_seq` (lifecycle.cpp:123-126, :135-138). Those two times are set only when the retirement's hide is popped from the queue (sensing.cpp:120, :135), or, as a second answer, when the queue is empty (:108-109, :142-143). In the failing run the queue at the retirement is `[H3 H4 S5 H6]`.
- **The reading.** The first false reading (10 ms later) pops H3 and H4 and stops at S5 (:134). Later false readings find S5 at the front. They answer nothing, and the second-answer branch needs `latest_hide_answered` and an empty queue (:142). So the reading never serves.
- **The event.** The one hidden event (on the fake's default, one per hide that took effect, here H6's) is consumed as owed: the reading that popped H3 and H4 set `owed_hidden_events = 2` (:140, :115). With S5 at the front it could not credit H6 anyway (:116). So the event never serves.
- `already_not_visible` is false: the queue is not empty (lifecycle.cpp:105; hpp:146).
- So `hide_confirmed_by` is null (lifecycle.cpp:139-143), `times.confirmed()` is false (hpp:70), `ok` is false (lifecycle.cpp:160), and the report says `cleanup_failure` / `retirement_hide_unconfirmed`, exit 1 (reporting.cpp:295-298). Hide, clear and destroy all returned OK. The paced retirement ran in full.

### 2.5 What the fake does under the lag (tests/fixtures/fake_vrclient.cpp) [code][ran]
- **`HideOverlay`** with `FAKE_VR_HIDE_LAG_MS=L` (fake:190-198): queues `(now + L, hide)` in `due` (:194). `IsOverlayVisible` stays true. Nothing is pushed yet.
- **Due calls are applied only inside `IsOverlayVisible` and `PollNextOverlayEvent`** (`apply_due`, fake:128-136, called at :199 and :223). When a due hide is applied, `take_effect()` sets `visible = false` and pushes a hidden event (:118-127, :108-116). With a lag, `per_call()` is true (fake:107), so **every hide that takes effect pushes a hidden event, changed or not**, unless `FAKE_VR_EVENTS_ON_CHANGE_ONLY` is set.
- **`ShowOverlay`** without the ordered lag (fake:178-189): `due.clear(); reading_false_ns = 0; // A show cancels a hide still due.` (:184). Then `set_visible(true)` (:185) makes the reading true at once and, under the lag, pushes a shown event per call. **A cancelled hide never sends an event and never makes the reading false.**
- **What a hide does to a show still due.** Under `FAKE_VR_HIDE_LAG_MS` shows are synchronous, so there is never a show still due. Under `FAKE_VR_ORDERED_LAG_MS` both kinds are queued and applied in call order, each with its event (fake:181-182, :193-194), and nothing is cancelled. Under `FAKE_VR_SHOW_READING_LAG_MS` a hide that takes effect clears a pending true reading (fake:115, :121).
- Because the bridge reads `IsOverlayVisible` just before each show request's `ShowOverlay` (`settle_api_turn` at sensing.cpp:227, which reads at :194), a hide whose time has passed is applied before the show. So on the fake an overtake happens only when the show is called less than L after an outstanding hide returned.

### 2.6 Is that model plausible for SteamVR? [header][E110][inference]
- The header says: `ShowOverlay`: "Shows the VR overlay. Not applicable for Dashboard Overlays." (openvr.h:4427). `HideOverlay`: "Hides the VR overlay. Not applicable for Dashboard Overlays." (4430). `IsOverlayVisible`: "Returns true if the overlay is currently visible, ... VREvent_OverlayShown and VREvent_OverlayHidden reflect changes to this value." (4433). `VREvent_OverlayShown = 500, // ... Reflects IVROverlay::IsOverlayVisible() becoming true.` and `VREvent_OverlayHidden = 501, // ... Reflects IVROverlay::IsOverlayVisible() becoming false.` (921-922). `CreateOverlay`: "All overlays start hidden" (4273). The header says nothing about timing, about calls being queued or merged, or about events for calls that change nothing.
- [inference] Read literally, the events mark changes of the visible value. Under that reading, a hide overtaken by a show before it took effect never makes the value false, so no hidden event comes (and no shown event either). A hide on a hidden overlay changes nothing, so no event comes. That is model (a1) below, and the bridge fails under it just as on the fake's default (section 4).
- [E110] On the headset the reading was "true" at once after the withdrawal's hide and "false at the bridge's next look, 10.113 ms after the hide", with "the hidden event had arrived (10.119 ms)". At the end, the reading was "first seen false 10.073 ms later (the event at 10.077 ms)". The bridge looks every 10 ms (hpp:47), so each figure is an upper bound on the lag, not a measurement of it (E110 says so too: "that is an upper bound, not the runtime's own delay"). [inference] A lag of up to one compositor frame fits an asynchronous call applied at the compositor's next update. Whether a hide and a show inside one update give no events, both events, or only the shown event is not recorded anywhere.
- [E109] (old bridge abd0ef2) "22 take-downs and 21 shows, each hide and show confirmed by the runtime's event but the final hide's". In that run, each show request followed a frame whose `present()` had called a no-op `HideOverlay` microseconds earlier (the same `visibility()`, map 2.1). So the headset sends a shown event when a show follows a no-op hide on a hidden overlay. The old bridge did not look for hidden events after no-op hides, so E109 does not say whether those hides sent one.

### 2.7 E110's end: which hide did the one hidden event belong to?
[ran] I reproduced E110's shape on the fake with the trace build (`trace/e110_end.*`, lag 10): frame, expiry, keepalive show answered `no_image`, frame, final hide, stop. The result matches E110: `closed`, `visibility_events_missing` 2, retirement confirmed by `api_reading` about 10.2 ms after its hide, event just after. The trace shows how the bridge credits it:
- The final hide is entered as `[H6]`, and the retirement's hide 0.9 ms later as `[H6 H7]` (the queue was not empty). The stop cut off the final hide's wait: `visibility_event_missing` (sensing.cpp:459), which is E110's "whose wait the stop cut off".
- The first false reading pops H6 and H7 together (sensing.cpp:134-138), because consecutive hides are answered as one. That sets `latest_hide_answered`, `latest_hide_api_ns` and `owed_hidden_events = 2`.
- The first hidden event is consumed as owed and recorded as the latest hide's second answer (sensing.cpp:115, :107-109). This is E110's "event at 10.077 ms". On the fake's default a second hidden event followed and was consumed silently. Under model (a1) only one came. **The bridge's result is the same either way** (`e110_end_a1`: also `closed`, `api_reading`).

So, from E110: the reading turned false about 10 ms after the retirement's hide. That covers both hides, which were called less than a millisecond apart. One event time is reported. **E110 cannot say whether that event was the final hide's or the retirement's, or whether a second hidden event came.** The bridge reports only the first event time and a boolean `overlay_hidden_event_seen`. Owed events are consumed silently. It also cannot say whether the headset sends a hidden event for a hide on an overlay already hidden, or about to be. The `no_image` keepalive (a hide on a hidden overlay) waited for a shown event (sensing.cpp:185, `visibility_pending_hide` false), so a hidden event for it would have gone unrecorded.

## 3. The exact conditions [ran]

Six repeats per row unless said. The load stayed between 0.00 and 0.27 throughout. The windows tested are coarse (milliseconds against a machine nearly idle), and the edge cases sit where the rule puts them. Batches `S/rhu/mechanism/out_*.txt`.

| What was varied | Values → outcome |
| --- | --- |
| Hide lag, sequence frame, take-down, frame and show at once (show about 1.6 ms after the take-down's hide returned) | 0: clean 6; 1: clean 6; 2: unconfirmed 4 / clean 2; 5, 10, 20, 50: unconfirmed 6 each |
| Take-down → frame gap, show at once, lag 10 | 0, 5: unconfirmed 6; 20, 50, 100, 200, 400: clean 6 |
| The same, lag 50 | 0, 5, 20: unconfirmed 6; 50, 100, 200, 400: clean 6 |
| Frame → show gap (take-down → frame 0), lag 10 | 0, 2, 5: unconfirmed 6; 8: unconfirmed 5 / clean 1; 12, 20, 50: clean 6 |
| Shown tile (life 200 ms) left to expire, next frame at deadline + d, lag 10 | d = 0, 5, 10: unconfirmed 6; 20, 30, 50, 200: clean 6 |
| Expiry settled, keepalive show (`no_image`), frame g later, lag 10 | g = 0, 5, 20, 200: clean 6 |
| Keepalive at deadline + 2 or + 5 (withdrawal still pending), frame at once, lag 10 | unconfirmed 6 each (the frame's show overtakes the withdrawal's hide; the keepalive's hide is behind it) |
| Take-down; keepalive hide 200 ms later; frame g later + show, lag 10 | g = 0, 5, 20, 200: clean 6 (a hide on an overlay answered hidden is a no-op, not entered) |
| Two take-downs 200 ms apart, or at once, then frame and show 200 ms later, lag 10 | clean 6, clean 6 |
| Two take-downs at once, frame and show at once, lag 10 | unconfirmed 6 |
| Take-down; 200; frame; show; final hide x later, lag 10 | x = 0, 2, 5, 20: clean 6 |
| Frame; final hide x later, lag 10 | x = 0, 5: clean 6 |
| `FAKE_VR_ORDERED_LAG_MS=10` alone (hides and shows lag, in order, every call answered) | sequence A: clean 6; camera 3 cycles: clean 6 |
| `FAKE_VR_HIDE_EVENT_ONLY` alone (1 ms, or 650 ms reading lag), no hide lag | A: clean 6 / clean 6; camera: clean 6 / clean 6 |
| `FAKE_VR_HIDE_EVENT_ONLY=1` + lag 10 | A: unconfirmed 6; camera: clean 6 |
| `FAKE_VR_EVENTS_ON_CHANGE_ONLY` alone (no effect without a lag, fake:107) | A: clean 6; camera: clean 6 |
| `FAKE_VR_EVENTS_ON_CHANGE_ONLY` + lag 10 (model a1) | A: unconfirmed 6; camera: clean 6 |
| `FAKE_VR_SHOW_READING_LAG_MS=10` + lag 10 | A: unconfirmed 6; camera: clean 6 |
| One overtake, then 1, 2, 3 or 6 camera cycles at 200 ms, final hide, lag 10 | unconfirmed 6 each (no recovery) |
| Two or three overtakes, then 2 cycles | unconfirmed 6 each |
| Expiry overtake (frame at deadline + 0), then 3 cycles | unconfirmed 6 |
| Overtake; later a shown tile left to expire with no frame after it | `error` (`overlay_visible_after_hide`) + retirement unconfirmed 6; control without the overtake: clean 6 |
| Overtake; take-down; the tile's deadline passes while taken down (1.2 s) | `error` + unconfirmed 6; control: clean 6 |
| Overtake; tile expires; next frame 100 ms after the deadline (supersedes) | unconfirmed 6 (no mid-run error) |

"Camera N cycles": frames every 200 ms (three per spell), take-down, 200 ms, frame and show at once, repeated N times, then the final hide 200 ms after the last frame, then stop.

**Why, by the mechanism.** Every failing row has a `ShowOverlay` (from a show request, or from `present()` after an expiry, when `config.visible` is still true) called while an entered hide was still due in the fake. The fake drops that hide (fake:184), so the queue keeps a stale hide at the front, the show's answer is dropped (sensing.cpp:116, :134), and the record never realigns. Every clean row has no such show. Either each entered hide had taken effect, and been applied by the bridge's read just before the show (sensing.cpp:227, fake:199), or the hide being overtaken was a no-op that was never entered (sensing.cpp:92-94). The no-op case covers the `present()` hide after an answered take-down, the keepalive hide on a hidden panel, a withdrawal on a hidden panel, and the `no_image` hide after an answered withdrawal. Lag 1 is clean because the show came about 1.6 ms after the take-down's hide, after it was due. A show 8 ms after a frame that came at once is at the edge of 10 ms.

**The rule.** The run ends `retirement_hide_unconfirmed` if and only if, at some point in the run, a `ShowOverlay` is called before an outstanding `HideOverlay` has taken effect, and the runtime then never answers that overtaken hide (no hidden event, no false reading). A hide counts as outstanding if it was entered in the bridge's queue: the overlay was not answered hidden with nothing outstanding when the hide was called (sensing.cpp:92-93). On the fake, the second condition always holds: a show cancels every hide still due. The first holds when the show comes less than the lag after such a hide returned. The cases are a take-down followed within the lag by a frame and its show request, or by a show request alone; and an expiry's withdrawal (the deadline noticed within one 20 ms poll, or on the frame's arrival) followed within the lag by a frame, whose `present()` shows. A single overtake is enough, anywhere in the run. The record never recovers, so the run's end does not matter. If, after the overtake, any expiry withdrawal goes 250 ms without a frame, the run ends at once with `overlay_visible_after_hide` (status `error`). Without a lag, under the ordered lag, or under model (b), there is no overtake and no failure.

## 4. The two models for the headset [ran]

### 4.1 What I added to the fake, in M only (patch `S/rhu/mechanism/fake_vrclient.patch`)
- `FAKE_VR_HIDDEN_ON_CHANGE_ONLY`: hidden events only when the visible state changes; shown events per call as before. This is model (a2).
- `FAKE_VR_SHOW_FLUSHES_HIDES`: a show first makes every hide still due take effect, in order, each with its hidden event, then shows. Every hide call is answered by a hidden event, in call order. This is model (b).
- Logging only: with `FAKE_VR_LOG_QUERIES`, each `PollNextOverlayEvent` log line carries the event handed out (`"event"`).

Model (a1) needed no new knob. `FAKE_VR_HIDE_LAG_MS` with `FAKE_VR_EVENTS_ON_CHANGE_ONLY` already means: hidden events only on a change (none for a hide on a hidden overlay, none for an overtaken hide), shown events only on a change (none for a show on an overlay that never went hidden), and a reading that is truthful after the lag (fake:107, :111). The defaults of every knob are unchanged. I did not re-run the repository's own suites against the changed fake.

### 4.2 Results (6 repeats each; load 0.00 to 0.15)

| Model | Camera 6 cycles, gaps 200 ms | Camera 3 cycles, gap 0 (overtake) | Camera 3 cycles, gap 100 |
| --- | --- | --- | --- |
| (a1) on-change events, lag 10 / 50 / 150 | clean / clean / clean | unconfirmed / unconfirmed / unconfirmed | lag 150: unconfirmed |
| (a2) hidden on change only, lag 10 / 50 / 150 | clean / clean / clean | unconfirmed ×3 | not run |
| (b) every hide answered in order, lag 10 / 50 / 150 | clean ×3 | **clean ×3** | lag 150: clean |
| fake default, lag 10 / 50 / 150 | clean ×3 | unconfirmed ×3 | lag 150: unconfirmed |
| lag 250, gap 200 (gap below the lag) | a1: unconfirmed; default: unconfirmed; b: clean | | gap 100: a1 and default unconfirmed, b clean |

Sequence A (frame, take-down, frame, show at once), lag 10: a1, a2 and the default unconfirmed 6/6 each; b clean 6/6.

**So:** (a) does not fail with 200 ms gaps while the lag is shorter than the gap. It fails whenever a show overtakes an entered hide, exactly as the fake's default does. The fake's "show cancels a hide still due" is not needed for the failure; a runtime that is merely silent about overtaken hides is enough. (b) never fails. The defect is the bookkeeping's. Whether it bites on the headset depends on two things nothing has measured: what SteamVR does with an overtaken hide, and how long its hide lag can be.

## 5. Camera display runs [code][ran]

### 5.1 The client's real timing [code]
- **Take-down.** A result with no rows calls `client.take_down()` (camera_stage.py:1123-1126). So does the pipeline's clear when the last presented result's expiry passes (pipeline.py:352-359 → camera_stage.py:1156-1157). `take_down()` drops a frame still waiting and sets `_want_hidden` (observed_frames.py:586-604). The writer sends one hide (:651-657). A later `submit_observed` clears `_want_hidden` (:581), so a take-down and the next frame are never sent in one writer pass.
- **Frame then show.** After a frame is written while hidden, the show request is written at once, unless a take-down came meanwhile (observed_frames.py:668-682). On the bridge, the frame's `present()` hide and the show request's `ShowOverlay` are therefore microseconds apart. That is harmless when the take-down's hide was already answered, because the `present()` hide is then a no-op and not entered.
- **Spacing of results.** The latest-only loop sets `next_start = now + period` before processing (pipeline.py:516-517). It submits only after prepare, detect and present (pipeline.py:389-438). So two consecutive submits are at least one processing time apart: about period ± processing jitter normally, and the processing time alone after a stall. E109: 4.93 results a second, processing p95 86.8 ms, inference p95 69.5 ms [E109]. **A take-down and the next frame are therefore some tens of ms apart at the least, and about 200 ms usually.** That is above E110's lag of at most 10.1 ms.
- **Keepalive.** `KEEPALIVE_SECONDS = 2.0` (observed_frames.py:58). It repeats `not self.hidden` (:683-685). While taken down it is a hide on a hidden panel, a no-op. While shown with an image it is a show on a visible panel, a no-op. It cannot overtake an entered hide unless a withdrawal is still pending, and then the overtaking show is the next frame's, not the keepalive's.
- **The one camera trigger at a lag of about 10 ms.** A box is shown and no result arrives for about 800 ms (a stall, skipped stale inputs, or a slow inference). The bridge's withdrawal hide is called at the deadline, noticed within one 20 ms poll or on the frame's arrival. The next result's frame arrives within about notice + lag after the deadline. `present()` then calls `ShowOverlay` (`config.visible` is still true: no take-down came, because the pipeline was inside `_process`) and overtakes the withdrawal's hide.

### 5.2 Through the real camera stage on the fake [ran]
Scratch test `M/tests/test_mech_stage.py`: the real `CameraHudStage`, the fake camera helper, a scripted detector, the observed-frame client and M's bridge, 5 results a second.

| Run | Outcome |
| --- | --- |
| Rows / no rows alternating (12 results), lag 10, 100, 150, 180 | clean 5/5 each (load 0.10-0.12) |
| The same, lag 250 | 5/5: stage `status: error`, `reason: overlay_client_failed`, `cleanup.bridge_ok: false`, `cleanup.ok: false`, `exit_code()` 1; bridge `cleanup_failure` / `retirement_hide_unconfirmed`, exit 1 |
| Detector call 3 delayed 800 ms (next frame 3.4-4.7 ms after the shown tile's deadline), lag 10 | 5/5 the same failure; the expiry `settled_by: next_frame` |
| Delayed 810 ms (next frame 12.7-13.4 ms after the deadline), lag 10 | 5/5 the same failure |
| Delayed 830 ms (33-36 ms after), lag 10 | clean 5/5 |
| Delayed 800 ms, then 8 empty results (a take-down whose tile expires while down), lag 10 | 5/5: stage `status: error`, `reason: overlay_visible_after_hide`, exit 1; bridge `error` `overlay_visible_after_hide`, retirement unconfirmed; the run ended early |

A first single scan at 780, 790, 820, 840, 850 and 860 ms was clean (780 and 790 had no expiry at all).

### 5.3 Expected frequency in L-D4 (40 s) and L-D5 (100 s) [inference]
- **If the headset's hide lag stays at about 10 ms** (E110's two samples): take-downs and keepalives give no exposure. The only exposure is a stall of at least about 800 ms while a box is shown, after which the next frame lands within about 10-25 ms of that tile's deadline. E109's 30 s camera run had no expiry while shown (all 6 expiries came after take-downs, which are no-op withdrawals today). If a stall happens, the chance that it ends inside the window is about the window over the spread of arrival times. With results 200 ms apart that is roughly 10%, and less with a wider spread. **Expect zero in most 40 s and 100 s runs; I cannot rule out one.** The headset's stall rate during a camera display is not known. E109 is one 30 s run on the old bridge.
- **If the lag can reach the take-down → frame gap** (about 70 ms in the worst case after a stall, about 200 ms normally), the first such cycle fails the run. L-D4 has about 15 take-downs and L-D5 about 51 (the L12 rehearsal's counts), so at a lag of 200 ms or more a failure is near certain in both. Between about 70 and 200 ms it falls on the cycles with short gaps. E109 does not bound the lag below 188 ms ("at least one within 188 ms"; events within 250 ms). E110 bounds it at 10.1 ms twice, on a synthetic run with no camera load.
- **What the run would show.** If the overtake happens and the run reaches its bound: stage `status: error`, `reason: overlay_client_failed`, `cleanup.bridge_ok` false, `cleanup.ok` false, exit 1. The bridge's final report says `status: cleanup_failure`, `cleanup_failure_reason: retirement_hide_unconfirmed`, `retirement_hide_confirmed: false`, `hide_confirmed_by: null`, while hide, clear and destroy all returned OK, and exit 1. If any tile expires afterwards with no frame within 250 ms, which is likely in a camera run (E109 had 6 expiries after take-downs in 30 s), the bridge ends the run at once: stage `status: error`, `reason: overlay_visible_after_hide`, exit 1, and the retirement unconfirmed as well. Either way the panel is retired paced (fails closed). The step does not pass.

## 6. What I ran and what I only read
Ran (all in `S/rhu/mechanism/`, nothing in T or under S/accard3; no git command in any copy):
1. `cp -a` of T to `tree` and to `trace/tree`; `bash scripts/build_overlay_bridge.sh` in each (exit 0).
2. The study's `test_seq_orig` and `test_seq_orig2`, copied into M, twice each.
3. My driver batches (`drv.py`, `sweep.py`, `t1.py`-`t3.py`), outputs in `out_lag.txt`, `out_gap.txt`, `out_showgap.txt`, `out_b1.txt`, `out_b2.txt`, `out_b3.txt`, `out_pinned.txt` (the last pinned with `taskset -c 2`, 10 repeats each).
4. The trace build's runs (`trace/tr.py`, `trace/*.trace`).
5. The stage scratch test `M/tests/test_mech_stage.py` (classes `Mech`, `MechStall`, `MechMidRun`), by name only.
6. Not run: `tests/test_frame_claude_install.py` in any form, any `discover` run, the repository's own suites against the changed fake, and the window rehearsal of S/accard3 with a lag.

Read only: the bridge sources, the fake, the client, the stage and the pipeline; the header; E108, E109 and E110; the map, design-alpha section 11 and judge-safety point 6.

## 7. What is not known
1. What SteamVR on the Frame does with a hide that a show overtakes before it takes effect: no event, a hidden then a shown event, or the hidden event alone. No evidence records a show inside a hide's lag.
2. Whether the headset sends a hidden event for a hide on an overlay already hidden, or about to be. E110's end and keepalive cannot tell (2.7). E109's old bridge did not look.
3. The headset's real hide lag and its spread under camera load. Two E110 samples are each at most 10.1 ms (an upper bound set by the 10 ms poll). E109 bounds nothing below 188 ms.
4. Whether a show also lags on the headset. If it does, and a hide can overtake a show still due with no shown event, the mirror case (a show stuck at the front) would fail the same way. Not modelled or tested.
5. How often a camera display on the Frame stalls for about 800 ms or more while a box is shown, and so how often the one trigger at a 10 ms lag occurs. E109 (30 s, old bridge) had none.
6. Whether the fake's reading of "lag" (a hide applied only when queried, fake:128-136) differs from the headset's in a way that moves the window by a poll period. The window's edges in section 3 are fake-specific.
7. Whether the L12 window rehearsal (S/accard3) would show the same with `FAKE_VR_HIDE_LAG_MS` set. I did not run it. The stage runs in 5.2 cover the same code path, not the window.
