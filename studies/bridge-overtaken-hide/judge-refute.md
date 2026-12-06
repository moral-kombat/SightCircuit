# judge-refute: can today's bridge end a camera display run "retirement_hide_unconfirmed" on the headset?

S = S.
Code: my copy S/rhu/judge-refute/tree of S/l27w/tree (main c4cd8ab; native code as in 357b45b).
Everything below is on the fake runtime or from reading. Nothing ran on a headset. No git command ran in my copy.
tests/test_frame_claude_install.py was not run.

## 1. Verdict

I could not refute the claim. I could only narrow it.

- The defect is real, and it is in the bridge's bookkeeping, not in the fake. It also fails under the header's
  literal reading (events only on a change). So it is not just an artefact of the fake.
- Whether it fires on the headset depends on one thing no evidence records: what SteamVR does with a hide that a
  show overtakes before the hide takes effect. If SteamVR answers that hide in order (a hidden event, then a shown
  event), the bridge never fails. If it drops it, the bridge fails.
- At E110's hide lag (10 ms at most), the client's take-downs and keepalives cannot set up the overtake. The camera
  steps meet it only through rare events (section 4). At a hide lag of about 170 ms or more, every camera run meets
  it.
- It is worse than reported in two ways. (1) If a show also takes effect late on the headset and a hide cancels it,
  Stop or the presence stop landing within the lag after a box came back fails the run the same way (new, tested
  here). (2) After one overtake, any later expiry not replaced by a frame within 250 ms ends the run early with
  overlay_visible_after_hide. In camera runs such expiries follow every take-down that lasts over a second.
- No panel is left up by this defect. The retirement still hides, clears and destroys. Only the confirmation is
  missing, and the run fails closed.

So my classification is: **not decidable in the cloud**. The bookkeeping defect is real and fails under the
header's literal model, so it cannot be dismissed. But whether SteamVR answers an overtaken hide, and how often a
camera run on the Frame stalls into the narrow window, are not known from any evidence.

## 2. What I ran (fake runtime, my build)

Driver: the mechanism agent's drv.py copied into S/rhu/judge-refute/ (it drives tests/test_fixed_hud_runtime.py's
Run class with my tree's bridge). Batches: S/rhu/judge-refute/sweep.py. Outputs: out_core.txt, out_mirror2.txt,
out_pinned.txt. Six repeats per row. Load is /proc/loadavg's first field before and after each batch.

| Case | Outcome | Load |
| --- | --- | --- |
| A: frame, take-down, frame and show at once; no lag | clean 6 | 0.37-0.42 |
| A; FAKE_VR_HIDE_LAG_MS=10 | unconfirmed 6 | 0.42-0.47 |
| A; lag 10 + FAKE_VR_EVENTS_ON_CHANGE_ONLY (a1, the header's literal reading) | unconfirmed 6 | 0.47-0.51 |
| Camera-like, 4 cycles, 200 ms gaps; lag 10 | clean 6 | 0.51-0.49 |
| The same; lag 10, a1 | clean 6 | 0.49-0.32 |
| Tile life 200 ms, next frame at deadline + 5 ms; lag 10 | unconfirmed 6 | 0.32-0.27 |
| The same at deadline + 40 ms; lag 10 | clean 6 | 0.27-0.25 |
| Deadline + 5 ms; lag 10, a1 | unconfirmed 6 | 0.25-0.23 |
| Deadline + 5 ms; no lag | clean 6 | 0.23-0.20 |
| Overtake (A), then a tile left to expire with no next frame; lag 10 | status error, error overlay_visible_after_hide, retirement unconfirmed: 6 | 0.20-0.16 |
| Pinned (taskset -c 3): A, lag 10 | unconfirmed 6 | 0.11-0.10 |
| Pinned: deadline + 5 ms, lag 10 | unconfirmed 6 | 0.10-0.09 |
| Pinned: camera 4 cycles, lag 10 | clean 6 | 0.09-0.11 |

The mirror case (a show takes effect late and a hide cancels it). This needed a new knob, FAKE_VR_SHOW_LAG_MS, in my
copy's fake only (patch S/rhu/judge-refute/fake_vrclient.patch, off by default). Sequence: frame, 200 ms, take-down,
200 ms, frame and show request, then the client's final hide x ms later, then the stop.

| Case (show lag 10) | Outcome | Load |
| --- | --- | --- |
| final hide + 0 ms | unconfirmed 6 | 0.12-0.11 |
| + 0 ms, a1 | unconfirmed 6 | 0.11-0.09 |
| + 2 ms | unconfirmed 6 | 0.09-0.08 |
| + 2 ms, a1 | unconfirmed 6 | 0.08-0.14 |
| + 20 ms | clean 6 | 0.14-0.21 |
| + 20 ms, a1 | clean 6 | 0.21-0.18 |
| camera 4 cycles, 200 ms gaps | clean 6 | 0.18-0.24 |
| two frames, final hide + 0 (no show request: frame over frame is not entered) | clean 6 | 0.24-0.22 |
| show request, 200 ms, a frame, final hide + 0 | clean 6 | 0.22-0.19 |
| frame, take-down 2 ms later, frame and show 200 ms later | unconfirmed 6 | 0.19-0.16 |
| take-down, frame and show, 300 ms, final hide | clean 6 | 0.16-0.15 |
| Pinned: final hide + 2 ms | unconfirmed 6 | 0.11-0.10 |

The first mirror batch I ran (out_mirror.txt) had a flawed sequence (the take-down came 1 ms after the first
frame's lagged show). Its failures are that same mirror cause one step earlier. I discarded it and ran the batch
above.

Every decisive outcome was 6 of 6, at low load and pinned. No outcome changed with load. This is not timing noise.

One dump each (dump_A.json, dump_exp.json, dump_mirror.json) shows the fake's call order. In A: take-down hide at
1.627 ms, present()'s hide at 2.905 ms, ShowOverlay at 3.232 ms (1.6 ms after the take-down's hide), the
retirement's hide at 3.978 ms, then clear at +504 ms and destroy at +250 ms.

## 3. The mechanism report's code reading, checked line by line (read)

All confirmed in my copy.

- visibility(): ShowOverlay then note_show_call() if config.visible && has_image; otherwise note_hide_call() then
  HideOverlay (tools/overlay_bridge_rendering.cpp:83-94). present() sets has_image and calls it (:99-102).
- note_show_call() skips the entry only when nothing is outstanding and the overlay is answered visible
  (overlay_bridge_sensing.cpp:77-86). note_hide_call() skips it only when nothing is outstanding and the overlay is
  answered hidden (:87-96).
- An event pops only if the front is of its own kind. Otherwise it "answers no call" (:116). A reading pops only
  calls at the front of the kind it reports (:134-138). Nothing removes a hide that a later show overtook.
- The header comment says an event answers "the first outstanding call of its kind (a call before it that had no
  event of its own is taken as passed)" (tools/overlay_bridge.hpp:129-131). The code does not do this across kinds
  (sensing.cpp:116). The comment and the code disagree. This supports the mechanism report.
- The withdrawal settles only through latest_hide_api_ns / latest_hide_event_ns and answers_hide()
  (rendering.cpp:131-141; hpp:139). Those are set only when that hide itself is popped (sensing.cpp:120, :135) or
  as a second answer with an empty queue (:107-109, :142-143). Unsettled at 250 ms means overlay_visible_after_hide
  (sensing.cpp:300-308).
- The retirement credits its hide the same way (overlay_bridge_lifecycle.cpp:123-126, :135-138).
  already_not_visible needs an empty queue (:105). ok = retirement.ok() && times.confirmed() (:160). Then status
  cleanup_failure and reason retirement_hide_unconfirmed (overlay_bridge_reporting.cpp:293-298).
- The fake: "A show cancels a hide still due" (tests/fixtures/fake_vrclient.cpp:184). Due calls are applied only
  inside IsOverlayVisible and PollNextOverlayEvent (:128-136, :199, :223). Under the lag an event is pushed for every
  call unless FAKE_VR_EVENTS_ON_CHANGE_ONLY is set (:106-111).

## 4. Attempts to refute, one by one

**(a) The failure needs a timing no camera run meets.** Partly true. Not enough.

- *Take-down then a frame and show within the lag: not reachable from the client at 10 ms.* A take-down is sent
  from submit() on the pipeline thread (sightcircuit/hud/camera_stage.py:1123-1126) or from the pipeline's clear
  (sightcircuit/pipeline.py:352-357, called at the loop's top, :500). The next frame is submitted only after a full
  _process() on the same thread (pipeline.py:376-444, :516-517). So the gap at the client is at least one prepare
  plus detect. E109 measured inference p95 69.5 ms. A later submit also cancels a pending hide (observed_frames.py:
  581), so the two never go out in one writer pass. The rehearsal measured the smallest take-down-to-show gap as
  173-197 ms, under load too.
- *Keepalive: not reachable.* A keepalive is sent only after 2 s with no packet (observed_frames.py:58, :683-686).
  A withdrawal settles within about 23 ms (E110), so a keepalive never meets a hide still due. A keepalive hide on a
  hidden panel is not entered (sensing.cpp:92-94).
- *Still reachable: the bridge's own overtake after a stall.* Suppose the next result arrives within about
  notice + lag after the shown tile's deadline. The bridge calls expire() before it handles any packet
  (sensing.cpp:256, :372). It withdraws (HideOverlay, entered), then presents the frame (ShowOverlay) 0.3-10 ms
  later (sensing.cpp:426-440). The client sends nothing wrong here. The bridge sequences the hide and the show
  itself. A detector stall blocks the pipeline's own clear, because that clear runs on the same loop
  (pipeline.py:500). So the rehearsal's SIGSTOP imitation is fair for a slow detector call. A camera stall that ends
  with a frame whose processing crosses the deadline works too.
- *How narrow.* The tile's deadline is the frame's observation + 1 s (camera_stage.py:1117-1119; contract.py:90).
  A frame is submitted about 160 ms after observation (E109 p50 159.1 ms). So the gap between two submits must be
  about 0.84-0.9 s, and it must land in a band about 10-30 ms wide (the notice is up to 20 ms, read_exact's
  poll(…, 20) at sensing.cpp:262; E110 noticed at 12.6 ms; plus the lag). E109's whole 30 s run had a maximum
  capture-to-display of 197 ms. E110's validation had processing_ms_max 127.8 ms. No headset record shows a stall
  near 0.8 s. A stall that big would itself show as frame_expired.count > 0, which the rehearsal notes is already a
  rule (e) question at L-D4.
- *Also reachable (inference, not tested on the headset): bunching inside the bridge.* If the bridge is blocked in
  one SetOverlayRaw or present for longer than one processing time, the hide request and the next frame and show
  wait in the pipe. They are then handled back to back, which is case A. This needs a bridge-side stall of at least
  about 70-200 ms.
- *Reachable at a large lag.* If the headset's hide lag under camera load reached about 170 ms, every take-down
  cycle would overtake (the rehearsal: L-D4 failed 6 of 6 at 200 and 250 ms, and was clean 3 of 3 at 150 ms).
  E110's two samples are each at most 10.1 ms, on a synthetic run without the camera.

**(b) The fake's model is not what SteamVR does.** Cannot be refuted or confirmed.

- The header says only that the events "Reflects IVROverlay::IsOverlayVisible() becoming true/false"
  (openvr.h:921-922, as quoted in the mechanism report; I did not re-read the header). Read literally, an overtaken
  hide never makes the value false, so it sends nothing. That is model a1, and a1 fails 6 of 6 (case A, and the
  expiry case).
- A runtime that handles calls in order and sends an event per call (model b) never fails. The mechanism report
  shows this with its knob.
- E110's 10 ms delay with the reading and the event arriving together (10.113 / 10.119 ms) fits either model. The
  delay could be a compositor frame that samples the wanted state, which would favour model a (a hide and a show
  inside one frame are never seen). Or it could be an in-order queue that sends events as it goes, which is model b.
  This is inference. No evidence separates the two.

**(c) E110's end shows the bridge crediting a hide correctly in the case at issue.** No. E110's end was the client's
final hide followed by the retirement's hide less than 1 ms later, with no show between them. Two hides of the
same kind are popped together by one false reading (sensing.cpp:134-138). E110 never had a show inside a hide's
lag. Its pause had the next frame about 3.2 s after the withdrawal. So E110 does not test the failing case at all.

**(d) The client never sends the failing sequence.** True for the take-down path at 10 ms. False for the expiry
path, where the bridge makes the overtake itself (see (a)). False again for the mirror path, if shows lag on the
headset. There the client's normal end (final hide, then stop; observed_frames.py:651-663) only has to land within
the lag after a show request.

**(e) The rehearsal's failing runs were load artefacts.** No. They were deliberate: a 200/250 ms lag, or a SIGSTOP
stall. Its runs with no stall at lag 5/10/20 were all clean, also under load 4.4-6.4. My runs fail or pass 6 of 6
both unpinned and pinned at load 0.07-0.51.

## 5. Worse than reported

1. **The mirror case (new; tested on the fake with my knob only).** Suppose a show also takes effect late on the
   headset, and a hide called before it takes effect cancels it. Then a hide within the lag after an entered show
   fails the run: [S, H, H_ret], and nothing ever pops S. The final hide at +0 or +2 ms failed 6 of 6 (pinned too).
   At +20 ms it was clean 6 of 6. On a camera run this means Stop, the presence stop or the client's output bound
   landing within the show lag after a box came back. Only show requests after a take-down are entered. A frame over
   a frame is not (sensing.cpp:80-82). A rough figure (inference): with a 10 ms show lag, about 15 shows x 10 ms /
   40 s, roughly 0.4 % for L-D4, and 51 x 10 ms / 100 s, roughly 0.5 % for L-D5. That holds only if shows lag at
   all, which no record says: frame_presented carries no reading (overlay_bridge_reporting.cpp:182-190), and E110's
   only show request was the no_image keepalive.
2. **An early end after any overtake (confirmed, 6 of 6).** After one overtake the queue is never empty again. So
   no later withdrawal can settle (answers_hide works, but latest_hide_api_ns is never set). Any later expiry not
   replaced by a frame within 250 ms throws overlay_visible_after_hide (sensing.cpp:300-308). In camera runs a
   bridge expiry follows every take-down that lasts over a second (E109: 6 in 30 s). So after an overtake early in
   L-D4 or L-D5, the run most likely ends early. It fails closed either way.
3. **Two results within the lag: not reachable.** Submits are sequential on one thread (pipeline.py:516-517).
4. **A presence stop or Stop just after a show, with only the hide lagging: clean** (the mechanism report: final
   hide 0/2/5/20 ms after a show, clean 6 each). It fails only in the mirror case above.
5. **A panel left up: no.** retire_overlay runs hide, clear and destroy whatever the confirmation
   (lifecycle.cpp:99-157). The fake's log in every failing run shows hide, clear, destroy, then shutdown. Under model
   a on the headset the panel would have been up during the run because a frame was meant to be shown, which is
   correct. The cost is the run's verdict, not a stuck panel.

## 6. What would decide it on the headset

- **What decides it:** one observation of what SteamVR on the Frame does after HideOverlay and then ShowOverlay
  called less than one lag apart on a visible overlay (and, for the mirror, Show then Hide on a hidden one). It needs
  every event's type and time, and IsOverlayVisible read about every 1 ms for about 100 ms. A hidden event before
  the shown event means model b, and the defect cannot fire. No hidden event and no false reading means model a, and
  the defect is live. A cheaper proxy is a HideOverlay on an overlay already hidden. A hidden event for it means
  events are sent per call, which makes model b likely. None at all fits model a.
- **Nothing on the headset today can produce this without new code.** The synthetic modes' stops are 2-10 s
  (sightcircuit/hud/synthetic_rows.py:57, :111), far past the 1 s deadline, so no synthetic run puts a show inside
  the lag. A probe, or a bridge that logs every event, is a code change and a displayed step. Under route step 2 that
  means a new commit and manifest.
- **E110's saved report cannot settle it, by construction.** The bridge keeps no per-event record. An owed hidden
  event is consumed silently (sensing.cpp:94, :115). The report keeps only two flags, overlay_shown_event_seen and
  overlay_hidden_event_seen (reporting.cpp:244-245), and the hidden flag was already true from the pause. In E110
  the only hide on an already-hidden overlay was the no_image keepalive during the pause. It was not entered, and
  the request awaited a shown event, so a hidden event for it would leave no trace. Still, these lines of that run
  bound the question and are cheap to ask for (field names only, no pixels):
  - The keepalive's cycle: show_requested.request_ns; show_returned.returned_ns, call (expected "HideOverlay"),
    ok, reason ("no_image"); visibility_api_reading.hide, outcome, api_turned_ns, api_turned_after_request_ms;
    visibility_event_missing.waited_ns. These confirm the keepalive's HideOverlay landed on a hidden overlay, about
    2 s after the withdrawal settled.
  - The final hide's cycle: hide_requested.request_ns; hide_returned.returned_ns, call, ok;
    visibility_api_reading.outcome, api_turned_ns; any overlay_hidden line with its observed_ns; and
    visibility_event_missing.waited_ns. Together with retirement_times.hide_called_ns these give the gap between
    the final hide and the retirement's hide.
  - retirement_times: hide_called_ns, hide_returned_ns, already_not_visible, api_hidden_ns, hidden_event_ns,
    api_hidden_after_hide_ms, hidden_event_after_hide_ms, hide_confirmed_by. Also the final report's
    overlay_shown_event_seen, overlay_hidden_event_seen and visibility_events_missing.
  - The frame_expired line of the pause: hide_called_ns, hide_returned_ns, api_visible_after_hide, api_hidden_ns,
    hidden_event_ns, api_hidden_after_hide_ms, hidden_event_after_hide_ms, settled_by.
  - The frame_presented line of the first update after the pause: presented_ns and visible. This bounds when the
    show came after the keepalive. It carries no show reading.

  None of these counts hidden events. They can rule out a misreading of the times. They cannot tell one hidden
  event from two at the end, or none from one for the keepalive. A further question for the Frame manager: do the
  65 SteamVR logs saved that evening carry any line naming the bridge's overlay key between 19:06:01 and 19:06:32
  (a show, a hide or a visibility change)? I do not know whether SteamVR logs these. If it does, those lines would
  settle the event question without a new run.

## 7. What it means for the route

- The pinned build 357b45b has the defect in native code (sensing.cpp:102-146). A fix means a new bridge build.
  Under route step 2 (a proposal the owner has not accepted) that is a new commit, every binary rebuilt and a new
  manifest before any counted run.
- L-D2, L-D3 and B4 do not reach the trigger at any lag up to E110's. Their stops are 2 s or more, and there are no
  take-down-then-show cycles inside a lag. The rehearsal ran them clean at lag 10. They could run at the pinned build
  before a fix.
- L-D4 and L-D5 at E110's lag: the failure is reachable only through a stall of about 0.85-0.9 s that lands in a
  band of about 10-30 ms, through a bridge-side stall, or, if shows lag, through a stop within the show lag after a
  box came back. The chance per run is small (inference: well under a few per cent at the stall rates E109
  suggests), but it is not known. A failure spends the one-run record and the step fails (fail closed; the window
  asks whether the panel is gone). At a hide lag of about 170 ms or more under camera load, failure would be near
  certain. E110 does not exclude that for camera load.

## 8. Fix (sketch; not prototyped by me)

Change only the bookkeeping, in tools/overlay_bridge_sensing.cpp, note_show_call() and note_hide_call():

- When a call is entered while calls of the other kind are still outstanding, remove those earlier calls from the
  queue. They are superseded: the runtime's final state is the latest call's.
- Count them as owed events of their kind, so that under model b their late events are consumed and never credited
  to a later call. Under model a nothing comes, and the existing rule "a shown event clears owed hidden events"
  (sensing.cpp:113) tidies up.
- Then the stale front cannot block a later hide. Under model b a transient reading of the overtaken state, taken
  before the show applies, still pops nothing, because the front is now the show.
- Update the header comment (hpp:127-133) to match.

It must not change:
- The no-op rules (sensing.cpp:80-82, :92-94).
- The 250 ms bounds.
- The paced retirement.
- Fail closed when the runtime really never confirms (the STICKY_VISIBLE tests must still fail).
- The in-order event assumption (:111).

Tests in tests/test_fixed_hud_runtime.py: case A and the expiry case at FAKE_VR_HIDE_LAG_MS=10, both default and
EVENTS_ON_CHANGE_ONLY, must end closed. The same under ORDERED_LAG (model b) must end closed. A mirror knob like mine,
with a final hide 2 ms after a show, must end closed. One overtake followed by an expiry must settle. The existing
suites test_fixed_hud_runtime, test_overlay_bridge, test_box_panel_bridge and test_camera_hud_stage must stay green.

## 9. Not known

- What SteamVR on the Frame does with an overtaken hide (model a or b), and whether it sends a hidden event for a
  hide on a hidden overlay.
- Whether shows take effect late on the Frame, and whether a hide cancels a show still due.
- The Frame's hide lag under camera load. Only E110's two synthetic samples exist, each at most 10.1 ms.
- How often a Frame camera run has a submit gap of about 0.85-0.9 s, or a bridge upload slower than about 70 ms.
- My band widths and edges are the fake's. The fake applies due calls only when queried (fake_vrclient.cpp:128-136).
- I did not re-run the window rehearsal, the stage tests or the repository's suites against my knob. The knob is
  off by default and only in my copy.
- I did not re-read openvr.h myself; the header quotes are the mechanism report's.
