# retirement_hide_unconfirmed after a late hide: the fix and the route (key "judge-fix")

**First line: the defect is the bridge's, not only the fake's. The bridge calls ShowOverlay while a hide it is still waiting on has not been answered. The OpenVR header does not promise an answer for a hide that a show overtakes. The bridge's in-order record then never catches up. The smallest fix that holds under every runtime model tried is to change when the bridge acts, not how it counts: before a packet that leads to a ShowOverlay, the bridge waits for the outstanding hides to be answered. The wait has a bound, and the deadlines are judged after it. Prototype: about 40 native lines. On the fake, every repeated run with the fix ended clean (134 of 134, section 4), including every sequence and model that failed without it. It keeps every fail-closed rule. The five bridge test modules pass with it, after two existing tests are changed for the new contract. It is a native change, so the headset would need a new commit, every binary rebuilt, a new manifest and a review under row L12. Decision 9 is open and waits for this verdict, so fixing first and moving to that new main costs coder and review time, not an extra sitting.**

Written 2026-12-06. This was an investigation in the cloud, on the fake runtime only. Nothing ran on a headset. Nothing was committed, pushed or posted. No git command was run in any copy. `tests/test_frame_claude_install.py` was not run in any form. Nothing was written to `S/l27w/tree` or under `S/accard3`.

S = `S`. T = `S/l27w/tree` (main c4cd8ab; its native code is the same as 357b45b's). File:line references are to T unless marked P (my prototype, `S/rhu/judge-fix/tree2`).

Tags: **[ran]** I ran it here on the fake runtime. **[code]** I read it in the source. **[header]** `T/.cache/openvr/headers/openvr.h`. **[E1xx]** an evidence entry: a headset report relayed by the Frame manager, not checked from the cloud. **[inference]** my own reading, which no source states.

## 1. Is the mechanism report right? (checked in the code)

The key steps all hold [code]:

- `note_hide_call` enters a hide into `outstanding` unless nothing is outstanding and the overlay is answered hidden (sensing.cpp:87-96). `note_show_call` does the same for shows (:77-86).
- An event answers only when the front of the queue is of its own kind. Otherwise it "answers no call" and returns (:116). It then pops only the run of calls of its kind at the front (:119-122).
- A reading pops only calls at the front that asked for the state it shows (:134-138).
- The retirement credits its hide only through `latest_hide_api_ns` or `latest_hide_event_ns` while `hide_seq == latest_hide_seq` (lifecycle.cpp:123-126, :135-138). Those are set only when that hide itself is popped (:120, :135), or as a "second answer" when the queue is empty (:108-109, :142-143). `ok = retirement.ok() && times.confirmed()` (lifecycle.cpp:160; `confirmed()` at hpp:70).
- The header comment on the record says "an event the first outstanding call of its kind (a call before it that had no event of its own is taken as passed)" (hpp:129-131). The code applies that only within one kind (:116). So the comment describes a rule the code does not apply.
- The fake: `ShowOverlay` clears every hide still due ("A show cancels a hide still due", fake_vrclient.cpp:184). A cancelled hide never sends an event or a false reading.

I reproduced the failure on the unmodified bridge [ran]. Sequence A is a frame, a take-down, then a frame and a show request at once, at a hide lag of 10 ms. It failed 10 of 10 pinned to one CPU, plus 6 of 6 unpinned in each of four models (section 4). I found nothing in the mechanism report to be wrong.

One addition [ran]: with events 30 ms late (a knob I added), sequence A ends clean on the unmodified bridge, 6 of 6. A traced run (`S/rhu/judge-fix/drv/one.py`) shows why. The retirement hide's false reading pops the two stale hides first. The overtaking show's late shown event then pops that show (the shown event zeroes the owed hidden count, :113), and the hidden event that follows confirms the retirement. That clean result is luck of order, not a sound rule. Sequence B (the expiry case) still fails under late events, 6 of 6.

## 2. Is the bookkeeping wrong whatever the runtime does?

Taking the candidate faults the task lists, one by one:

- **"A hide entered as awaiting an answer although the overlay is already hidden."** Not a fault. A hide on a panel answered hidden with nothing outstanding is not entered (sensing.cpp:92-93). The failing hides were all entered while the panel was visible or had a call outstanding, so an answer really was owed.
- **"A hide at once overtaken by a show."** This is the fault, but it lies in the calling, not in the counting. The record assumes every entered call is answered, in call order ("Events arrive in call order", sensing.cpp:111). The bridge then breaks that assumption itself: it calls ShowOverlay over a hide whose answer has not come. The header gives no answer for that case. It says only that the events "Reflects IVROverlay::IsOverlayVisible() becoming true/false" (openvr.h:921-922) and "reflect changes to this value" (4433) [header]. Read literally, a hide that a show overtakes changes nothing, so it sends no event [inference]. Under a runtime that answers every hide in order (model b), nothing fails [ran]. So it is not wrong under every runtime. But it rests on a promise the header does not make, and under the header's literal reading it fails [ran].
- **"Pending answers kept in strict order, so that one lost answer starves every later one."** True. But for a hide that is truly lost, starving is the fail-closed direction: the run ends unconfirmed, the panel is retired anyway, and the wearer is asked. I would not change it. Recovering by guessing is worse (section 3, the rejected options).
- **"The retirement's hide waiting for its own answer when a truthful reading already says hidden."** Not a fault on its own. Under a runtime that applies calls in order with a lag, a false reading taken after the retirement's hide can still belong to an earlier hide (the existing test `two_withdrawals`, test_fixed_hud_runtime.py, covers this). Crediting the retirement with any false reading would weaken fail-closed.

**My answer:** the counting rules are sound under their own premise. The defect is that the bridge creates the one situation those rules cannot resolve: a show over an unanswered hide. That situation is wrong whatever the runtime does, because whether it resolves depends on runtime behaviour the header leaves open. The right fix is to stop creating it, not to change how answers are credited.

## 3. The fix

### 3.1 What the prototype does (P, `S/rhu/judge-fix/prototype.patch`)

- `Overlay::hide_outstanding()` (P hpp:147-150): whether any hide is in `outstanding`.
- `Overlay::await_hides_answered(until_ns)` (P sensing.cpp:147-156): it reads (`read_visible`) and polls the overlay's events (`poll_overlay_events_quietly`) every 1 ms, until no hide is outstanding or `until_ns` passes. It returns whether every hide was answered. The events go into the record and into `deferred_events`, so `events()` still reports them, as before.
- In the stream loop (P sensing.cpp:382-398), after a packet is read and **before** the existing `expire()` and before any deadline is judged:
  - The bridge decides whether this packet leads to a ShowOverlay. It does for a frame while `config.visible`, and for a show request while `has_image`. It never does in validation, or for stop or settings packets.
  - If it does and a hide is outstanding, the bridge waits. The limit is 250 ms (`kVisibilityEventBoundNs`). While a withdrawal is pending, the limit is that withdrawal's own bound minus 2 ms.
  - Then it runs `expire()`. If the expiry made a new withdrawal (a new hide), it waits once more, at most two rounds.
  - Then everything goes on exactly as before.
- The counting rules, the retirement and `withdraw()` are not changed.

Why it is right whatever the runtime does:

- With no show called over an unanswered hide, every model reduces to the case the record was built for: each hide is answered by its reading or its event before any later show. Cancel-with-no-event, events only on change, hidden events only on change, hides answered in order, the hidden event first with the reading 650 ms later, events 30 ms late in order, and calls applied in order with nothing cancelled all behave the same way [ran, section 4].
- If a hide is never answered within the bound, the show is made as before. The record then starves as before, and the run ends unconfirmed. That is the fail-closed end the record exists for.

What stays the same (checked by the five modules passing, and by reading):

- A refused hide still ends the run: `check(... "HideOverlay")` (rendering.cpp:93), and the withdrawal's `HideOverlay:` throw (sensing.cpp:329-332).
- A withdrawal still unconfirmed at its bound still ends the run with `overlay_visible_after_hide` (sensing.cpp:300-308).
- The paced retirement runs unchanged at every end (lifecycle.cpp:97-165).
- A hide is never delayed. Only shows wait.
- Nothing is shown past its deadline. The deadlines are judged after the wait. A frame whose deadline passed during the wait is refused `expired_on_arrival`. A presented tile whose deadline passed is withdrawn, and a show request then answers `no_image`.
- A frame arriving while a withdrawal waits still ends that wait as superseded if the hide has not been answered by 2 ms before its bound, as today.

What changes (the new contract, to be put in the documents):

- A show that follows a hide still unanswered is made only after that hide's answer, or after the bound. At E110's lag that is at most about 10 ms later. It happens only in the rare case: no camera run in the L12 rehearsals ever had a show within 170 ms of a take-down (rehearse.md).
- A frame arriving during a withdrawal now usually lets the withdrawal settle by its own answer (`settled_by api_reading` or `hidden_event`), instead of `next_frame`.
- A frame with less life left than the hide's remaining lag is refused rather than shown late.
- `docs/reference/overlay.md:316-318` ("A frame that arrives meanwhile is presented at once, as after a completed hide, and ends the wait") must be rewritten. The record paragraph (overlay.md:320-336) should say that no show is called over an unanswered hide. The header comment hpp:129-131 should be corrected to what the code does.

### 3.2 A first prototype that I rejected (v1, `S/rhu/judge-fix/prototype-v1-rejected.patch`)

v1 waited inside `visibility()`, just before `ShowOverlay`. It passed all five modules. Then I wrote a test with a 6 ms tile after a take-down. **v1 called ShowOverlay after the tile's deadline in 5 of 5 runs [ran]**, because the deadline is checked before `present()`. The unmodified bridge never does this. That is why the wait sits in the stream loop, before the deadlines are judged.

### 3.3 Other options rejected (reasoned, not prototyped)

- **A shown event passes the hides ahead of it** (the header comment's rule across kinds). This fixes the fake's default. It does not fix the header's literal model (a1): there a show on a still-visible panel changes nothing and sends no shown event, so nothing ever passes the stale hide.
- **Drop an overtaken hide after the bound.** Under a runtime that applies calls in order with a lag over 250 ms, a stale true reading would pass the show. The stale hide's later false reading would then confirm the retirement's hide too early, which is fail-open. Today that case fails closed.
- **Let a final false reading confirm the retirement.** The same objection.
- **A matching wait before a hide** (for the mirror case below). This would delay take-downs, which the display rules forbid.

### 3.4 Tests added or changed (P, tests/test_fixed_hud_runtime.py)

New tests. The models come from the fake's knobs. Four knobs exist already (`FAKE_VR_HIDE_LAG_MS`, `FAKE_VR_EVENTS_ON_CHANGE_ONLY`, `FAKE_VR_HIDE_EVENT_ONLY`, `FAKE_VR_ORDERED_LAG_MS`). Two come from the mechanism report's patch (`FAKE_VR_HIDDEN_ON_CHANGE_ONLY`, `FAKE_VR_SHOW_FLUSHES_HIDES`). One is mine (`FAKE_VR_EVENT_DELAY_MS`: events delivered late, still in order). All are off by default.

1. `test_a_show_right_after_a_take_down_never_leaves_the_retirements_hide_unconfirmed`. Sequence A in seven models, the six plus ordered. The run must end clean and confirmed. The unmodified bridge fails it under cancel, a1, a2 and hidden-event-first; b, late and ordered act as controls.
2. `test_a_frame_right_after_an_expirys_hide_never_leaves_the_retirements_hide_unconfirmed`. Sequence B: a 200 ms tile at lag 60, the next frame 25 ms after the deadline, then a second expiry left to settle. Six models. The unmodified bridge fails in all six. In five it fails truly (the second withdrawal never settles, and the run ends `error`). Under b it fails only on the new contract's assertion: the first withdrawal is settled, not superseded.
3. `test_a_show_that_waited_for_a_hide_never_shows_a_tile_past_its_deadline` (the v1 trap). The unmodified bridge fails it because the run ends `error`/unconfirmed; v1 failed it on the deadline.
4. `test_a_hide_never_answered_still_ends_the_run_unclean_and_the_show_waits_only_the_bound` (`FAKE_VR_STICKY_VISIBLE`). The show waits between 250 ms and 250 ms plus the margin, the run ends `cleanup_failure`/`retirement_hide_unconfirmed`, and the retirement still runs paced.

Changed tests (the new contract; both fail on the unmodified bridge as changed):

- `test_a_frame_arriving_while_a_hide_settles_is_presented_at_once_and_ends_the_wait` is renamed `..._ends_the_wait_and_is_shown_by_the_bound`. The time from send to present is now under 250 ms plus the margin, not 100 ms.
- The `two_withdrawals` case of `test_a_stale_reading_or_event_never_confirms_a_hide` gives tile 2 400 ms of life, not 50 ms. Tile 2 now waits for tile 1's hide (ordered lag 180), so with 50 ms it would be refused on arrival. The first withdrawal is now settled by its own answer. The test still checks that the second withdrawal is settled only by an answer at least 130 ms after its hide. `test_box_panel_bridge` inherits both.

### 3.5 The bridge's test modules (run by name, in my copies)

| Build | Module | Result | Load (1-min) before, after |
| --- | --- | --- | --- |
| v1 | test_fixed_hud_runtime | 28 OK (after the one contract test was changed) | 0.24 |
| v1 | test_overlay_bridge | 45 OK | 0.08 |
| v1 | test_box_panel_bridge | 54 OK | 0.22 |
| v1 | test_camera_hud_stage | 49 OK | 0.15 |
| v1 | test_hud_box_panel | 33 OK | 0.34 |
| P (final) | test_fixed_hud_runtime | first run: 1 failure, `two_withdrawals` (cause above, new contract); after the change 29 OK | 0.32→0.14; 1.16→0.47 |
| P | test_overlay_bridge | 45 OK | 0.14→0.04 |
| P | test_box_panel_bridge | first run: 1 failure, the same inherited `two_withdrawals`; after the change 55 OK | 0.04→0.18; 0.47→0.18 |
| P | test_camera_hud_stage | 49 OK | 0.04→0.38 |
| P | test_hud_box_panel | 33 OK | 0.38→0.43 |

`two_withdrawals` alone with P: 5 of 5 OK (load 0.47→0.41). On the unmodified bridge with P's test file, `test_fixed_hud_runtime` shows 12 failures, all in the new or changed tests (`S/rhu/judge-fix/modules_fix2b.txt`). `uvx ruff@0.14.2 check` on the test file passes. `git diff --no-index --check` on the native file is clean. Logs: `S/rhu/judge-fix/modules_fix.txt` (v1), `modules_fix2.txt` and `modules_fix2b.txt` (P).

## 4. Repeated decisive runs [ran]

Driver: `S/rhu/judge-fix/drv/rep.py`, which uses the `Run` class of tests/test_fixed_hud_runtime.py. "orig" is my copy of T with the unmodified bridge and the extended fake. "P" is the fix. Load is the first field of /proc/loadavg, before and after each batch.

| Batch | orig | P | Load |
| --- | --- | --- | --- |
| A, lag 10, 6 each: cancel / a1 / a2 / hidden-event-first | unconfirmed 6/6 each | clean 6/6 each | 0.38-0.54 |
| A, lag 10, 6 each: b / late events / ordered | clean 6/6 each | clean 6/6 each | same |
| A, cancel, pinned `taskset -c 2`, 10 each | unconfirmed 10/10 | clean 10/10 | 1.07-1.11 |
| B, lag 60, 6 each: cancel / a1 / a2 / hidden-event-first / late | `error`, retirement unconfirmed, 2nd withdrawal unsettled, 6/6 each | clean 6/6 each, both withdrawals settled by their own answer | 0.78-0.94 |
| B, model b, 6 | clean 6/6 | clean 6/6 | same |
| Camera cycles (3 frames 200 ms apart, take-down, 200 ms, frame + show, three times), lag 10, cancel and a1, 5 each | clean 10/10 | clean 10/10 | 0.94-1.09 |
| The same at lag 250 | unconfirmed 10/10 | clean 10/10 | 1.28-1.70 |
| Real camera stage, stall of 800-860 ms, lag 10, two sweeps (the mechanism report's `MechStall`), next frame less than 25 ms after the shown tile's deadline | 8 `error`/`overlay_client_failed` with bridge `retirement_hide_unconfirmed`, 2 clean (gaps 3.9-22.7 ms) | clean 10/10 (gaps 2.9-24.3 ms) | 1.20-1.75 |
| The same, next frame 25 ms or more after the deadline, or no expiry | clean 16/16 | clean 16/16 | same |

Outputs: `S/rhu/judge-fix/drv/batch_a.txt`, `batch_b.txt`, `batch_c.txt`, `batch_c250.txt` and `batch_stall.txt`. The load rose to about 1.7 during the later batches (other agents). The pinned batch gave the same pattern as the unpinned ones. Every orig-versus-P difference was 100% one way, so load does not explain it.

## 5. The route

**Today's build (357b45b, the same native code as main):**

- The pause observation is not affected. It is synthetic with pauses of about ten seconds, and the next frame after a pause comes seconds after the withdrawal's hide was answered. In E110's run and in L-D3's rehearsal, every pause settled by its own reading about 10 ms after the hide (E110; rehearse.md). It ran on 2026-12-06 by the Frame manager's report. If its record shows a clean end, nothing here touches it.
- The camera checks are not affected. They display nothing, so the bridge is not in them.
- **L-D3 (synthetic boxes, three stops), L-D2 (the canary picture at 5 Hz, no take-downs), B4 (targets with pauses) and the short synthetic run ended by the window's Stop** are not exposed at any hide lag shorter than their pauses. In the rehearsal with a 10 ms lag they had one take-down each (the client's final hide, followed by the stop, not by a show). Their keepalives fell on a hidden panel, which is a no-op and never entered (sensing.cpp:92-93). Their frames after a pause came seconds after the withdrawal (rehearse.md: L-D3, L-D2 and B4 clean 5/5 each). [code + ran on the fake; inference for the headset]
- **L-D4 and L-D5 are exposed.** At E110's lag (two samples, at most 10.1 ms each, synthetic, no camera load) the only path is a stall of about 0.9 s while a box is shown, after which the next frame lands within about the lag of the expiry's hide. The rehearsal failed L-D4 that way in 10 of 39 forced stalls. If the hide lag under camera load reaches the take-down-to-frame gap (about 170-200 ms), every L-D4 and L-D5 fails. No evidence entry bounds the lag under camera load. If it happens, the run fails closed (the panel is retired and the wearer is asked), the step fails, and a repeat is a new approval.

**What a fix means.** By route step 2: "the fix means a new commit of main with every binary rebuilt and a new manifest, on the owner's word, before any counted run, and decision 9 is put again" (docs/live-capture.md:274-281). Decision 9 (live-capture.md:540-562) is open and waits for this verdict. In order:

1. The coder's pull request (brief below), its checks on x86_64 and an ARM64 run, its review.
2. The review under row L12 again, for what changed: the native bridge's show path, and the documents that state the withdrawal contract.
3. A rehearsal of the five steps on the fake with the hide lag (5, 10 and 20 ms, plus 200 and 250 ms, and the forced stall), at the new commit. This proves the change on the window path, not only in the stage.
4. Decision 9 put again. Moving to the new main also brings #167, which needs the helper rebuilt and its notice sentence handled (decision 9's text).
5. On the owner's word: a pull and a rebuild on the headset, every binary rebuilt, and a new manifest. Then the sitting's card is re-pinned.

This costs coder and review time and a rebuild before the sitting, not a sitting.

**Why not run part of the sitting on 357b45b first.** SV7 requires every counted run on one commit and one manifest. If L-D3, L-D2 and B4 pass on 357b45b and a fix lands later, all of them are repeated on the new build. If the owner keeps 357b45b for the whole sitting, the first three steps are safe in practice. The risk then sits in L-D4 and L-D5, and a failure there would bring the same rebuild plus repeats of every counted run. Fixing first is the cheaper route [inference].

**Can the sitting be judged as it stands if nothing is fixed?** Yes. Every failure of this kind fails closed and shows on the card's existing rules: rule (e) for an `error` end, and the panel question when `cleanup.ok` is false (rehearse.md). Nothing would be passed wrongly. The cost is a failed step and its consequences, not a false pass.

## 6. The brief a coder would get

**Title:** Bridge: never call ShowOverlay over a hide still unanswered.

**Why:** with a hide that takes effect late (E110 saw about 10 ms), a show that follows an entered hide before it took effect can leave that hide unanswered for good. OpenVR's header does not promise an event for a hide that a show overtakes, and the fake runtime cancels it. The record of outstanding calls then never credits a later hide. The run ends `cleanup_failure`/`retirement_hide_unconfirmed`, or `overlay_visible_after_hide` at a later expiry, although the panel went. Reproduced on the fake. Not seen on the headset.

**Change (tools/ only):**

- In `overlay_bridge.hpp`, add `bool hide_outstanding() const noexcept` and `bool await_hides_answered(std::uint64_t until_ns) noexcept`. Correct the comment at hpp:129-131: an event answers the first outstanding call of its kind only when the front is of that kind.
- In `overlay_bridge_sensing.cpp`, define `await_hides_answered`: read, then poll events, every 1 ms, until no hide is outstanding or `until_ns` passes. It returns whether all hides were answered and it never throws.
- In `stream()`, after the payload is read and before `expire()`: if the packet will lead to a ShowOverlay (a frame packet while `config.visible`, or a show request with `has_image`; never in validation, stop or settings), then while a hide is outstanding, for at most two rounds, wait. The limit is now + `kVisibilityEventBoundNs`, or the pending withdrawal's `hide_returned_ns + kVisibilityEventBoundNs - 2 ms` if earlier. If not answered, stop waiting. If answered, run `expire()`.
- The prototype is `S/rhu/judge-fix/prototype.patch`. Start from it.

**Must not change:**

- The counting rules (sensing.cpp:77-146).
- The retirement (lifecycle.cpp).
- `withdraw()` and `settle_withdrawal()`.
- That every hide is called at once.
- That a refused or unconfirmed hide ends the run.
- The paced retirement.
- Marker mode (sensing.cpp:490 onwards).
- The bounds.

**Tests:**

- The four new tests and the two changed ones of section 3.4.
- The fake's knobs `FAKE_VR_HIDDEN_ON_CHANGE_ONLY`, `FAKE_VR_SHOW_FLUSHES_HIDES` and `FAKE_VR_EVENT_DELAY_MS`, each with a comment saying which runtime model it stands for. The mechanism report's query-log change to `PollNextOverlayEvent` may be kept as a diagnostic or dropped.
- Run the five bridge modules by name and the checks in CLAUDE.md. Do not use `discover`, which would include `tests/test_frame_claude_install.py`. Run the full suite only in CI.

**Documents:**

- docs/reference/overlay.md:316-318 and :320-336: the new contract.
- The pull request's own work-order row, written as it will read once merged, as CLAUDE.md requires.
- No evidence entry, because nothing ran on a headset.
- Regenerate status if a row changes.

**Out of scope, to note in the pull request:**

- The mirror case (a hide over a show still unanswered) is not handled.
- Optionally, call `events()` after a completed wait so that the take-down's hidden event is reported as `overlay_hidden` rather than `visibility_event_missing`. That changes the counts, so it is the owner's or reviewer's call.

## 7. Open points

- What SteamVR on the Frame does with an overtaken hide (no answer, or a hidden and then a shown event) is not known. No evidence entry has a show inside a hide's lag.
- The headset's hide lag under camera load is not known. E110 gives two samples of at most 10.1 ms each, upper bounds set by the 10 ms poll, from a synthetic run.
- **The mirror case is not fixed and not modelled.** If shows also lag on the headset, a hide called over a show still unanswered gives a queue of [show, hide]. A hidden answer cannot pass the show at the front (sensing.cpp:116, :134), so the record stalls the same way. Example: a show request, then a take-down within the show's lag. The fake's shows are synchronous unless `FAKE_VR_ORDERED_LAG_MS` or `FAKE_VR_SHOW_READING_LAG_MS` is set. With ordered lags the record still works, because shows are not cancelled. The camera client spaces a show and the next take-down by a processing time (about 200 ms), so the exposure needs a show lag of that size [inference].
- With the fix, a show waits up to the hide's lag, and at most 250 ms if a hide is never answered. On the headset at about 10 ms this is invisible. At large lags, frames can be refused `expired_on_arrival` while they wait. That is correct (nothing shown late) but changes the counts.
- The fix's window-path rehearsal at the new commit (the five steps with the hide lag) was not run. Only the stage path and the bridge alone were run.
- The fake applies due calls only when queried (fake_vrclient.cpp:128-136). The exact window edges are the fake's.
- The mechanism report's query-log change to `PollNextOverlayEvent` is in the patch, because it came with that report's fake patch. It is a diagnostic only.
- `S/rhu/judge-fix/tree` (v1) has a `.venv-replay` symlink that I added. It is not in either patch.

## 8. Files

- `S/rhu/judge-fix/prototype.patch`: the fix (tools/overlay_bridge.hpp, tools/overlay_bridge_sensing.cpp), the fake's knobs (tests/fixtures/fake_vrclient.cpp) and the tests (tests/test_fixed_hud_runtime.py), against `S/l27w/tree`.
- `S/rhu/judge-fix/prototype-v1-rejected.patch`: v1, kept to show why the wait sits before the deadlines.
- `S/rhu/judge-fix/tree2` (P, built), `S/rhu/judge-fix/tree` (v1, built), `S/rhu/judge-fix/orig` (the unmodified bridge with the extended fake and P's tests, built).
- `S/rhu/judge-fix/drv/`: rep.py, one.py, summ.py, the batch outputs, and test_fixed_hud_runtime.v2.py (P's test file).
- `S/rhu/judge-fix/modules_fix.txt`, `modules_fix2.txt`, `modules_fix2b.txt`: the module runs.
