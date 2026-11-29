# Proof-of-concept scope and decisions

This page owns the product goal, work-package definitions and accepted
choices. [Current work](live-capture.md#current-work-order) owns progress,
blockers and ordering. [Status](status.md) owns verified results.

## Decision

Since 2026-11-24 the POC is: **detect objects in the left Arcturus SDK
camera's image and draw a box with a name around each, over the scene, in
attended bounded runs, without the display feeding back into detection and
without disturbing passthrough.** The display is a transparent panel fixed in
front of the head. Its claim is that a box sits on its object while the head
is still, within a tolerance the wearer agrees; during a head turn the box
trails by the display age, and no world position is claimed. The
[decision row of that date](#architecture-decisions-2026-11-07) has the
owner's answers, and [current work](live-capture.md#box-display-scope-change-adopted-2026-11-24)
has the reasoning, the three levels and lane B. The paragraphs below are the
decision as it stood before, kept because the strip remains in the code as
the names-only fallback and its reasoning explains the mirror route.

Until 2026-11-24 the POC was: **detect objects in live Frame mirror input and show their names,
each with an approximate view-relative direction arrow, in a fixed
head-relative strip at the edge of the view, without the HUD feeding back into
detection and without disturbing passthrough.**

The HUD is a fixed edge tile, not a world-locked or scene-anchored marker, and
it makes no claim of spatial accuracy. No label, arrow or leader line crosses
the scene. The scene pixels under the strip and its mask margin are an explicit
blind region.

Deferred until this works: world-locked labels (pose logging, projection,
tracking and a world-locked overlay mode; see
[deferred work packages](#deferred-work-packages)), the dedicated camera
provider, stereo depth and Gaussian splats. The provider track stays frozen (no
producer synchronization exists; live reads are blocked).

Reasons: the only live source proven on Frame is the SteamVR mirror (E48, E60),
and head-relative panels already work on merged `main` (E55, E58). The mirror
includes our own output (E18). A fixed strip whose full footprint is masked at
native mirror resolution is the smallest output that can keep itself out of
detection without a compositor exclusion mode. A world-locked label adds pose
and frame-time alignment and a projection model, each a separate unproven link.

## Constraints that shape the design

- The mirror includes our own VR panel (E18). Mask the **full HUD footprint**
  (background, text, arrows and edge effects) at native mirror resolution
  before any resizing, filtering or inference, with a calibrated conservative
  margin and the union of both eye footprints where stereo composition
  applies. Masking only detected text or a resized image does not establish
  exclusion, and dimensions alone do not identify the footprint. The
  [qualification method](hud-qualification.md#proposed-g4-method) defines the
  required mapping evidence.
- The HUD layout and capture mapping are fixed and versioned together.
  Unexpected capture dimensions, crop, eye layout, orientation, source or
  session, or HUD configuration changes fail closed: stop presentation and
  inference and expire prior content. Never reuse an old mask, silently
  recalibrate or enlarge the visible HUD beyond the qualified mask.
- Results expire on their own clock, independently of inference and
  heartbeats, so a stale name disappears.
- Detections overlapping the masked region or crossing an eye boundary are
  rejected.
- The mirror view is composited and its physical camera identity, field of view
  and timing are unknown (E14, E18). Arrows are approximate view-relative
  directions, not calibrated bearings.
- V4's software stop and cleanup fields are explained by recovered, verified
  evidence ([E75](evidence/e075.md)). Its green Arcturus outcome and the later
  recurrence remain unexplained. G2 closed under the accepted recovery-rehearsal
  alternative ([E79](evidence/e079.md)); this does not identify the cause or
  prove the procedure cures green input. Any green input aborts a run.

## Work packages

Work-package IDs are stable references, not priority numbers. Their definitions
remain unchanged; current implementation and acceptance belong in the
[current work table](live-capture.md#current-work-order).

| ID | Purpose | Completion criterion |
| --- | --- | --- |
| WP1 | Audit the E61 preprocessing/model miss | Explain the reproduced miss or attribute it to the image/model with evidence; the original still and verified digest are available on Frame ([E80](evidence/e080.md)) |
| WP2 | Evaluate detectors on representative Frame stills | Factual annotations and comparable evaluation before a detector-default choice |
| WP7 | Keep documentation navigable and evidence traceable | Concise entry points, maintained ownership and reproducible generated summaries |
| WP9 | Observe and qualify the HUD mapping | Accepted observation plus reviewed composition, all-copy, margin and operating-limit evidence |
| WP10 | Establish lifecycle and cleanup acceptance | Truthful software cleanup and evidenced physical recovery |
| WP11 | Validate HUD feedback exclusion and expiry | Qualified mapping, no HUD-footprint detections during motion, and physical expiry evidence |
| WP12 | Demonstrate the combined live HUD | The acceptance run below, after its gates pass |

### Deferred work packages

WP3 (pose/time logging), WP4 (projection), WP5 (world-locked overlay), WP6
(tracking/smoothing) and WP8 (world-locked live loop) remain deferred with
world-locked labels. Dedicated camera capture, stereo depth and splats also
remain outside the current proof of concept.

## Acceptance

One real object named in the HUD for 60 seconds while the wearer turns their
head, with its arrow pointing within a tolerance the wearer agrees to before
the run; no detections from the HUD's own footprint; the name expiring when
the object leaves view; normal passthrough and tracking during and after; a
clean shutdown with truthful cleanup reporting; and the report recorded as a
numbered evidence entry separate from cloud results. Detection accuracy beyond
that object, and any world position, are not claimed.

On the box display (owner, 2026-11-24) "named in the HUD" becomes boxed and
named on the panel, and the arrow clause becomes the box sitting on the
bottle with the head still, judged by the wearer at cued positions; the
numbers are proposals until lane B's item B6 restates rows G8 to G10.

On the camera route (owner, 2026-11-16) the object is a bottle held within
1 m, the input is the left SDK camera, and "no detections from the HUD's own
footprint" is replaced by the measured absence of feedback (row G8 of the
[acceptance table](live-capture.md#edge-hud-acceptance-gates)); the arrow
clause applies if the offline position check of step L-D1 passes and is
otherwise replaced by names only. Rows G7 to G10 carry the numbers.

## Owner decisions (2026-11-03)

These are the accepted decisions recorded in this checkout. Device approvals
in the table are historical, scoped records; they are not reusable permission
for a new run. Decisions do not supply evidence or open production gates.
The results of the recorded runs now live in E79–E83, integrated by
[SightCircuit PR #1](https://github.com/moral-kombat/SightCircuit/pull/1).
The chair decision below was added on November 4.

| Topic | Decision |
| --- | --- |
| Who authorizes device runs | The owner. Each step below is approved once; repeating a step, or changing it, needs a new approval. |
| G2 without a root cause | If the saved logs do not explain the green input, G2 may close on a written recovery procedure. The owner rehearses that procedure on the headset first, and any green input aborts the run. Unexplained physical failures remain recorded as unknown. |
| G2 log analysis | The approved read-only saved-log analysis is recorded in [E79](evidence/e079.md). It did not identify the green-input cause; the owner-rehearsed recovery procedure closed G2 |
| WP9 / G3 | The approved November 3 attempt and owner-approved retry are recorded in [E83](evidence/e083.md). Both stopped before a marker appeared. A further attempt needs a reviewed precondition change and new approval, following the [device checkpoint](hud-qualification.md#next-device-checkpoint) |
| Catch-up session | The completed regression, pacing, 400-frame panel, mirror and five-still evaluation session is recorded in [E81](evidence/e081.md). The invalid initial mirror/stills attempt is retained and excluded from scoring |
| WP1 | Check the original still and digest locally without uploading. [E80](evidence/e080.md) found and verified it, so the missing-input retirement alternative does not apply. The reproduced miss remains unexplained |
| POC object | **Chair**, changed by the owner on November 4 after the catch-up stills. Both detectors found the chair (0.98 and 0.78); neither found the clearly visible bottle above 0.05. This is an owner choice on five unboxed stills, not a detector-default decision; [E81](evidence/e081.md) |
| Arrow tolerance | The arrow is one of eight directions, or a dot near the centre. It must point toward the side of the view where the object is. No bearing accuracy is claimed. |
| Strip edge | Lower right (the current `HudConfig`). Choosing among several named positions comes after acceptance. Each position needs its own qualified mapping, because a mask is bound to its configuration digest. |
| Mask fill (G5, E76) | The coder tests a neutral fill for the masked area offline. The strict overlap rule stays as it is. |
| Frame agent (PR #16) | Guarded Phase 0 setup and guard settings were installed on Frame; [E82](evidence/e082.md). Live guard enforcement and the Tier A task runner still have no recorded Frame test |
| Tracking-token binding (package I) | Answered later on 2026-11-03, in the coder session that recorded E77 and E78. The tokens stay bound when `MirrorSource` is declared: a first `tracking_state` must reach the `TrackingObserver` before the source is created. A state first seen later leaves `tracking_origin` and `recenter_epoch` undeclared for the run, so a bound mask rejects every frame. Late binding was not adopted. |
| Unobserved session token (handoff item 2) | Answered on 2026-11-03, in the coder session that recorded E77 and E78. A session token that the marker observer did not observe rejects the observer-to-candidate conversion (`hud_validation_report.py --from-observer`). There is no declared fallback, behind a flag or otherwise; `--declared-context` keeps only the non-token context fields, and its `native_format` must equal the observer's capture format. |
| Observer /proc reads (handoff item 2) | Answered on 2026-11-03, in the coder session that recorded E77 and E78. The marker observer reads session tokens from the real /proc only behind an explicit flag, `--record-session-tokens`, which is off by default, so the approved G3 run is unchanged. Using the flag on Frame is a separate approval. |

## Architecture decisions (2026-11-07)

The owner accepted these eight decisions on 2026-11-07 from a decision memo,
and three independent code reviews then checked them against revision
`45771fe`. The [dated council record](history/2026-11-07-architecture-council.md)
preserves the memo, the reviews and the reasoning. The decisions change no
gate, add no evidence and grant no device permission. The
[planned structure](architecture.md#planned-structure-2026-11-07) describes the
resulting design; the
[work order](live-capture.md#architecture-plan-work-order-2026-11-07) owns the
sequence and its state.

| Topic | Decision |
| --- | --- |
| D1. End state of this phase | Superseded on 2026-11-24 by the box display (the row of that date); as decided on 2026-11-07: The fixed edge HUD is the product of this phase. Pose logging and projection stay out of the plan. The native tracking reporter is a diagnostic behind its explicit flag, integrated only because mapping qualification needs its tracking tokens; it ranks below the HUD path. |
| D2. Input strategy and exit rule | The SteamVR mirror with a full-footprint mask stays the input. Further marker observation (G3) attempts have a budget: a file-only still analysis of the planned view first; one attempt on a checkout containing package O3; if that stops at the scene precondition, one statistics-led limit revision and at most one more attempt. If G3 is still open after the budget, the project switches to the fallback design (time-multiplexed exclusion: the HUD is hidden during each capture window) instead of tuning further. The fallback is drafted and costed now and built only then. |
| D3. Qualification depth | Two tiers, each a reviewed change to `sightcircuit/gates.py` and its call sites, never a flag or configuration value. A **diagnostic tier** governs the 60-second acceptance run: one pinned runtime and session, fixed HUD geometry, no recenter, monitored motion and display states, a mask that is the union of every observed marker copy plus the error-budget margin (so eye identity is not required), a one-run scope bound to digests and an absolute deadline, and a bounded duration. Full G4, as written in the [qualification method](hud-qualification.md#proposed-g4-method), remains the requirement for any production use beyond that run. |
| D4. Lifecycle and process topology | One supervision primitive in `sightcircuit/runtime`, adopted in order: the agent runner (its own review), the live pipeline and mirror launcher, then the paused capture supervisor. The Python side owns escalation and the cleanup verdict; the bridge may end itself on its watchdog or parent death but supervises nothing else. The bridge source is split into lifecycle, rendering, reporting and sensing units before the tracking reporter is integrated. |
| D5. Packaging and entry points (item 5) | Hashed lock files generated from the existing pins, one per requirement set; console entry points for the active commands, with the script files kept as thin wrappers so documented commands keep working; the paused capture-provider scripts stay quarantined in place. |
| D6. Detector default and evaluation set | No model change before the representative set exists: at least twenty boxed native stills on the Frame covering the chair at several distances and lighting, annotated and scored file-only on the device, with only JSON results and digests leaving it. The default-detector rule is chair recall at the POC threshold with Frame inference time inside the live budget. WP1 closes by attribution after this evaluation if no cause is found, and the record says so. |
| D7. The agent runner's place | `sightcircuit/agent` stays in the package as operations tooling outside the production gates, documented as such, with its own evidence path and its own group in the checkpoint manifest. |
| D2 refinement, A5 scope (2026-11-07, evening) | The owner accepted that the one reviewed change the D2 budget allows before the last G3 attempt is a change to the marker or its tag decode for the scale the mirror gives, since the first counted attempt failed at the tag decode and not at the scene precondition ([E89](evidence/e089.md)). The scene-limit revision D2 named is not needed; the budget stays at one remaining attempt. |
| D2 exit reached, fallback chosen (2026-11-08, night) | The last budgeted G3 attempt ran: the reviewed decode change worked and the run was rejected on marker movement under head motion ([E90](evidence/e090.md)). The owner chose to follow D2 as written ("Yes, fallback"): the project switches to the time-multiplexed exclusion design ([fallback reference](reference/hud-fallback.md), work F1 to F8) and makes no further marker-observation attempt. The mask, mapping and qualification path (A7 to A10, gates G3 and G4 as the production route) is superseded for this phase; its code stays until F8 retires or quarantines it after an accepted fallback run. The same evening the owner approved the evaluation session C5 with C6 and asked for the Phase 2 guard-enforcement test to be scheduled (scope written in the cloud first, the run under its own approval). |
| SDK camera-input lane opened, cloud-only (2026-11-08, night) | The owner accepted the Arcturus Vision Camera Preview SDK agreement (version 2026-11-08) and obtained the SDK, confirmed 2026-11-09; its two public headers and the agreement are vendored with pinned checksums (#54), the client library is never committed, fetched or linked in CI, and the [dated input review](history/2026-11-09-arcturus-sdk-input-review.md) records what the SDK provides and the owner decisions it raises. The owner opened the SDK camera-input lane cloud-only ("Yes, open it cloud-only"): containment and a fake backend, metadata-only probe modes and an operator procedure, with the owner's own session's implementation adopted as the lane's code ("Yes, adopt my branch"). D2 is unchanged: the mirror stays the input until the lane's Phase B probe answers the passthrough question, and F4 to F8 are held until then ("Yes, hold F4 to F8"). Device probes (Phase A, Phase B) each need a separate approval after the staged F3 and C5/C6 sittings and never in the same session as them; any passthrough disturbance stops the SDK track. |
| SDK lane rules and the proof-of-concept goal (2026-11-09) | The owner set the goal of a working proof of concept using the camera helper (bounded recognition without display from SDK frames, the E48 pattern on the camera route; [work order](live-capture.md#architecture-plan-work-order-2026-11-07), S6 to S9) and decided four of the review's open questions: the passthrough rule (Phase A and Phase B approved separately; any wearer-visible passthrough change during a probe or in the 30 s after it is a disturbance, and one disturbance stops the SDK track until the owner reopens it); the gate classification (the helper's no-pixel probe modes and the bounded camera recognition command, at most 30 s, no display, no saved image, are confirmed uses outside the live-input gate exactly as E48 mirror recognition is; every gate in `sightcircuit/gates.py` stays closed and nothing feeds the live pipeline or the HUD); the frozen capture track's Vulkan import code may be adapted into the SDK helper where it helps, the track itself staying paused and quarantined; consent under the agreement (counts, labels, boxes, inference timings and format metadata may be saved locally on the Frame and published in the evidence pages; no pixels, stills, previews or calibration data are saved or published anywhere; the red camera LED is left untouched). D2 is still unchanged: the mirror remains the production input strategy until the acceptance rows say otherwise. |
| Camera display route adopted (2026-11-16) | After the proof of concept ([E99](evidence/e099.md)) the owner adopted the [camera display work order](live-capture.md#camera-display-work-order-adopted-2026-11-16), answering its fifteen decisions. The owner took every recommended answer ("Yes, take all (Recommended)"): the left SDK camera (index 0) supersedes the SteamVR mirror as the live display's input, superseding the Decision's live mirror input and deferred dedicated camera, D2's input strategy and the 2026-11-09 sentence that D2 is unchanged; displayed camera labels are gated use, through new acceptance rows G7 to G10 and a new `LIVE_CAMERA_INPUT` gate, so mirror input stays closed under `LIVE_IMAGE_INPUT` after any lift; tile arrows from the box position if L-D1's offline check passes, else names only; the export contract raised to 90 s and 900 frames; F3 cancelled without a run and E100 to E103 released, F4 to F8 and the mask stack parked until G10, then retired; L-D2 (the E47 replay-panel pattern with bounded recognition, no camera-derived output shown) a named one-run use outside the gate; the passthrough rule applies to every lane L device step, and only a change in the passthrough image itself counts, not the tile appearing, updating or expiring, with the watch resuming after a planned headset removal; operator-attended bounded runs ending on headset removal as the agreement's presence interim, one typed start per launch; ages and expiry from the host acquire time at 1 s, the exposure offset reported beside them; no calibration used in this phase; recall as counts-only coverage with wearer-confirmed presence, C5's boxed mirror stills continuing only if mirror stills are not camera data; bounded mirror recognition kept as a diagnostic, the mirror retired only as a HUD input. Consent: camera-derived labels and arrows may be shown to the wearer in the headset during attended, bounded runs, with nothing saved beyond counts, labels, boxes, timings and format metadata ("Yes, allow display (Recommended)"). Diagnostic tier: D3's one diagnostic scope extends to one one-run record per displayed step (L-D3, L-D4, L-D5), and a re-run after a failure is a new approval with a new record ("Yes, one per step (Recommended)"). Object: no chair is available at the device ("No, use another object"); the owner chose the bottle ("Bottle"), held close because E99 missed it at distance. The decisions open no gate and authorise no device step; each step still needs its own approval. |
| Guided window for bounded camera runs (2026-11-19) | Device step L-D1 stopped on 2026-11-18 because the wearer, who is also the operator and has no keyboard on the headset, could not press Enter or hear the terminal's cue bells. The owner asked for an interface ("Can you make a program interface I can work with instead of relying on the bells keyboard and time") and chose "A window inside the headset": [`camera_guide`](guides/camera-guide.md) (#96), a window on the Frame's desktop worked with the controller's pointer. The owner accepted "Yes, tap to start": a bounded camera run may start on a pointer click of Start shown under the full export notice, recorded as `confirmation: operator_window`; the typed yes stays for the terminal commands. The window shows nothing derived from camera frames while the reader is active (instructions, progress and time only; results after the helper has ended), so a run through it stays in the class the owner classified on 2026-11-09, bounded recognition without display, outside the live-input gate; every gate stays closed. Because the removal click is made before the headset comes off, the owner accepted new numbers for row G7 ("Yes, accept them (Recommended)"): the run ends by itself as headset removed or standby within 10 seconds of the click and within 3.0 seconds of the last frame the helper received; coverage stays at 80% of in-view seconds within 1 m. The decisions open no gate; each device step still needs its own approval. |
| Centre of view and SteamVR's presence signal (2026-11-20) | L-D1's first run through the guided window ([E100](evidence/e100.md)) did not meet row G7: the bottle was detected in none of 150 frames, and the run ended on its frame bound, not on headset removal, because the camera service kept delivering frames after SteamVR had logged standby. A cloud check with a public photograph of a similar bottle (in that record, labelled as a cloud check) showed the detector as run needs the bottle to fill about a third of the wide camera image. The owner decided two things. Recognition ("Yes, centre of view (Recommended)"): the detector looks at the middle of the wearer's view, enlarged, and the second detector is tried; objects at the edge of view need not be named in this phase (work-order item L14). Presence ("Yes, use SteamVR's signal (Recommended)"): a bounded run ends on SteamVR's own headset-off signal instead of a gap in camera frames; the watcher reads presence only, no camera data (item L16). This brings forward the stop half of lane N's N1; a pause-and-resume state stays a later decision. The owner also said of the window: "The window and interface worked well in the Steam VR setting, and we should use that going forward for tests." The decisions open no gate and authorise no device step; each run still needs its own approval. |
| G7's timing restated, and two device steps approved (2026-11-20) | With the region of view (#99) and the presence watcher (#100) merged, the owner accepted new timing for row G7 ("Yes, accept it (Recommended)"): the run ends by itself within 10 seconds of the "I am taking it off now" click, as before; the camera reader's end follows SteamVR's signal by at most 1.0 second with at most 5 more frames; the watch was armed and not lost, and the click came before the signal. This replaces "within 3.0 seconds of the last frame the helper received", which measured the frame-gap stop. The 1.0 second and 5 frames are first estimates and return to the owner if the Frame shows otherwise. The owner also approved two device steps, each confirmed again in the Frame manager's session before it runs: the presence watcher alone for 60 seconds with no camera ("Yes, approve it (Recommended)"), and one 30-second scan run through the guided window with both detectors ("Yes, approve it (Recommended)"). Both are outside the live-input gate, as E100 was; no camera result is shown during a run; every gate stays closed. |
| Boxes over the scene are the phase's product (2026-11-24) | The owner asked for a draft scope change and adopted it the same day, taking every recommended answer to its seven questions ([current work](live-capture.md#box-display-scope-change-adopted-2026-11-24)). Goal ("Yes, boxes are the goal (Recommended)"): a box and a name drawn around each recognised object, over the scene, replace names and arrows in a strip at the edge; this supersedes the Decision's first paragraphs and D1. The strip answered the mirror route's feedback problem, which the SDK camera does not have if row G8 holds. The strip ("Yes, retarget to boxes (Recommended)"): steps L-D2 to L-D5 and rows G8 to G10 are retargeted to the box panel and restated by lane B's item B6; the strip stays in the code as the names-only fallback and a diagnostic, with no acceptance run of its own. First claim ("Yes, still-head first (Recommended)"): a transparent head-fixed panel on which a box sits on its object while the head is still; boxes that stay put through head turns, from the head's pose at capture time, are the next phase's first item, so WP3 to WP5 stay deferred until then. Calibration ("Yes, keep it unused (Recommended)"): the SDK's calibration data stays unused and unsaved, as decided on 2026-11-09 and 2026-11-16. Consent ("Yes, allow boxes (Recommended)"): boxes and names may be shown to the wearer over the scene in attended, bounded runs, with nothing saved beyond counts, labels, boxes, timings and format metadata; the passthrough rule's exception for the tile extends to the box panel, so only a change in the passthrough image itself counts. Alignment ("Yes, save and publish (Recommended)"): the few numbers the wearer sets to line boxes up with the view are the project's own, not the SDK's calibration, and may be saved on the Frame and published as format metadata. Acceptance numbers ("Settle them later (Recommended)"): the proposals in the work order stand as proposals until item B6, after the scan run has shown the region. The decisions open no gate and authorise no device step. |
| The scope record binds what a displayed run may show (2026-11-25) | Work-order item B5, part 1 (#111), the counterpart for the box display of the owner's acceptance of the first scope record on 2026-11-16. Until now a one-run scope record always named the edge strip and nothing compared it with what a run was about to show. The record now names the display layout by id and configuration digest, the region and rotation of the camera view, the box alignment, and whether the presence watch is required, and the one site that admits real output refuses a run that differs in any of them; a record written the old way is refused by name. A mismatch is refused with the record unspent, and a run id is spent only by a record that verified in full. The record stays what it was: one run, written on the Frame by the Frame manager when the owner has approved a step, a procedural control against mistakes and not a cryptographic one. Five independent reviewers found no way to have a layout shown that the record does not name. The owner accepted the change: "Yes, accept the edit (Recommended)". No gate opens and no device step is approved by it. |
| Notices for the box display, and the watcher required for every camera display (2026-11-25) | Three owner decisions from the independent review of work-order item B5, part 2a (#114), each asked as one question in the coordinator's session. (1) The notice shown before a run on the box panel, accepted as worded ("Yes, accept it (Recommended)"): "camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle of the view in the headset, for the bounds shown below. A box sits on its object only while the head is still; it trails when the head turns. A box is taken down about one second after the camera frame it came from unless a newer frame shows it again. The panel shows no camera image. The command saves no image; its report holds counts, labels, timings and format metadata, printed on this terminal and written to a file only if you named --report. Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks. Typing yes starts this one run; it is not an approval and creates no scope record." It is pinned sentence for sentence by `tests/test_camera_hud_command.py`; a change to it is a change the owner is asked about. (2) The export notice's clause "a display command shows labels and approximate arrows in the headset" becomes "a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them" ("Yes, change it (Recommended)"); nothing else in the notice changes. It lands with B5 part 2b; the camera contract digest moves with it and the helper is rebuilt before its next use on a checkout that has the change. (3) "Should every run that shows camera-derived boxes or names in the headset be required to have the watcher armed, with no way to write an approval record for one without it?": "Yes, always require it (Recommended)". From B5 part 2b the staging tool and the record check refuse a camera display record that does not require the presence watch, for both layouts; the synthetic step is unaffected. Until 2b merges such a run can be staged, and the protection is procedural: no displayed step is approved and none is relayed. No gate opens and no device step is approved by any of the three. |
| The watch on every camera display, and two decisions from its review (2026-11-25, merged 2026-11-26) | Work-order item B5, part 2b (#116) carries out decisions (2) and (3) of the row above: the export notice's clause is changed, and a camera display record that does not require the presence watch is refused by name wherever a record is written, staged, checked or asked for; a displayed camera run always holds the watch and has no option that turns it off. One independent reviewer found no way to show a camera-derived frame without an armed watch, after a lost watch, or after the standby signal. Two owner decisions came from that review, each asked as one question in the coordinator's session. (1) The approval record is verified and used up before the watch is armed, so a run whose watch cannot be armed (SteamVR not running, the headset asleep, the watcher changed since the check) shows nothing and has spent its one-run record; a re-run is a new approval with a new record. Asked "Accept the current order for now, with a 'headset worn and awake' check added to the guide?", the owner answered "Yes, accept for now (Recommended)". Keeping the record in that case would be a separate, separately reviewed change to the approval-record code. (2) The notice shown before the synthetic boxes run, accepted with its third sentence made clearer ("Yes, with the clearer sentence (Recommended)"): "camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the headset, for the bounds shown below, with scheduled pauses in which the panel must go blank within about a second. The largest box, which is wider than tall, should appear at the top left. No camera is opened and nothing is detected. Nothing is saved but the report of counts and timings, printed on this terminal and written to a file only if you named --report. Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks. Typing yes starts this one run; it is not an approval and creates no scope record." It is pinned sentence for sentence by `tests/test_camera_hud_command.py`. No gate opens and no device step is approved by either. |
| The box panel's acceptance numbers (2026-11-26) | Work-order item B6: the acceptance rows G8 to G10 and the device steps L-D2 to L-D5 are restated for the box panel in [current work](live-capture.md), with the numbers the owner left open on 2026-11-24 ("Settle them later (Recommended)"). Four questions in the coordinator's session, each answered with the recommended option. (1) G10, the final acceptance run with boxes (one run of up to 90 s, the bottle within 1 m): boxed and named for at least 90% of a continuous 60 s with no gap over 2 s; with the head still, at five cued positions (centre, left, right, up, down) the wearer says on, touching or off, and the pass is on at the centre and on or touching at the other four (on: the bottle's middle inside the box; touching: the box overlaps the bottle, its middle outside; off: no overlap); the box gone within about 1 s when the bottle leaves view and the panel hidden when the headset comes off; camera-to-display delay at most 400 ms at the 95th percentile; passthrough normal; no claim while the head turns. "Yes, accept them (Recommended)". (2) G9, the synthetic boxes run (no camera, about 90 s, three pauses): at least 375 updates shown; at each pause the panel blank within about 1 s and seen gone; the wearer confirms the largest box at the top left and wider than tall, the room visible between the boxes, and the centre's counter advancing after the first pause; passthrough normal during the run and for 30 s after. "Yes, accept them (Recommended)". (3) G8, the canary: the horses picture shown at the box panel's full size, opaque over the middle of the view, about 62 degrees wide, for 2 minutes with the wearer seated. "Yes, full panel size, seated (Recommended)". (4) L-D4, the first boxes run (up to 30 s, on the bottle): the bottle boxed and named; the box gone within about 2 s of each of three turn-aways; the panel hidden within 0.25 s of SteamVR's signal when the headset comes off; where the box sits relative to the bottle only noted, alignment coming after. "Yes, accept them (Recommended)". These are pass conditions for steps that each still need the owner's own approval when their time comes; no gate opens and no device step is approved by them. |
| The camera's turn, the moved region and row G7 accepted (2026-11-28) | Three owner decisions on the day of L-D1's two runs, each asked as one question in the coordinator's session. (1) After the positions run ([E105](evidence/e105.md)): "Treat the turn as settled at 90?": "Yes, 90 is settled (Recommended)". The camera's picture is turned 90 degrees clockwise before the detector sees it; the reading rule the coordinator had relayed on 2026-11-24 was wrong and is replaced by E105's. (2) The removal run approved with the looked-at region moved to that run's centre hold, the same size (`--region 0.30,0.43,0.80,0.93`), everything else as approved on 2026-11-24: "Yes, approve it (Recommended)". (3) After the removal run ([E106](evidence/e106.md)): "Accept E106 as meeting G7?", the question stating that the far hold was about arm's length and not 1 m: "Yes, G7 is met (Recommended)". Row G7 of the [acceptance table](live-capture.md#edge-hud-acceptance-gates) is met as written ("within 1 m"); detection at a true 1 m is recorded as unproven. The same day the owner confirmed a new Frame manager session before any relay went to it ("Yes, it is the Frame manager (Recommended)"). No gate opens by any of these: rows G8 to G10 are not run, and the lift is its own decision. |
| The alignment is found by matching drawn targets (2026-11-28) | Work-order item B4's design, put to the owner as two options. A, the row's first wording: the headset shows the camera's box for the bottle and the wearer moves and resizes it until it fits. B: the headset shows a plain target box, not derived from the camera, at five known places of the panel in turn; the wearer holds the bottle at arm's length inside it; a camera run without display beside it records where the bottle is in the camera's picture; the alignment's numbers are computed afterwards. The owner: "Yes go with B". Reasons given with the recommendation: one bounded step with nothing to learn, a measured result, nothing camera-derived displayed while it is still wrong, no change to the scope record's binding of the alignment's numbers, and the same step shows where the looked-at region belongs and how large it must be, which L-D1's runs left open. Stated risks: the canary step (L-D2, row G8) must pass first; the bottle must be found at all five places, so that run looks at a wider region where the bottle is smaller for the detector; and an alignment found at arm's length is somewhat off for nearer and farther objects, which holds for either design. Consequence, stated in the same answer: the displayed steps run in the order canary, synthetic boxes, alignment, first boxes, acceptance, so the first boxes (L-D4) are shown with the measured alignment and not the neutral one. L-D4's accepted pass conditions are otherwise unchanged: where the box sits is still noted there and judged in L-D5. The step is two runs side by side, each needing the owner's approval; no gate opens and no device step is approved by this decision. |
| The display path's first review, and five decisions from it (2026-11-28) | Work-order item L12: two independent reviewers went through the whole display path on main with B4's build. No way was found to show anything through the record-gated path without a matching one-run record, to save more than counts, labels, boxes, timings and format metadata, or to leave something displayed past a stop, a signal, a dead helper, a lost watcher or its deadline. The review still found the path "not ready as documented", and the owner answered five questions in the coordinator's session. (1) Every displayed step as documented needs an operator at a keyboard, which is what stopped L-D1 on 2026-11-18. "How should the displayed steps be operated?": "Build the headset window (Recommended)" (work-order item L20). (2) The canary shows an opaque picture over the middle of the view on one command flag, as decided on 2026-11-16 for a strip at the edge (decision 6, "a named one-run use outside the gate"). "Should the canary need a one-run approval record and a notice, like every other displayed step?": "Yes, record and notice (Recommended)" (L21). Decision 6 is superseded in that respect. (3) L-D4's "panel hidden within 0.25 s of SteamVR's signal when the headset comes off": the signal comes 5 to 8 s after removal ([E101](evidence/e101.md), [E106](evidence/e106.md)) and a box expires about 1 s after the camera last saw the object, so the panel is normally blank already. "How should that condition be read?": "Blank already counts (Recommended)": met if the panel was already blank at the signal; the 0.25 s applies only if something was still shown, and the report says which. (4) The notices say nothing is saved but the report, while a one-line ledger entry marks the approval record as used. "Should the notices say so?": "Yes, add the sentence (Recommended)": "The approval record is marked as used (run id, step and time; no camera data)." in each display notice. (5) The owner asked: "also can we do 10 sec instead of 30 after tests?" The passthrough watch after a run was 30 s since 2026-11-09 (the passthrough rule). Asked where 10 s should apply: "10 s, but 30 s on each first displayed run (Recommended)": 10 s from now on; the first run of each new kind of displayed step (canary, synthetic boxes, alignment targets, first boxes) keeps a 30 s watch once. The rule is otherwise unchanged: any change to the passthrough image during a lane L device step or the watch after it stops the camera track until the owner reopens it. Also from the review, needing no decision: no process holding camera frames may leave a core file (L22), which is fixed before any further camera run. No gate opens and no device step is approved by any of these. |
| First light on a shortcut path (2026-11-28, evening) | The owner asked why the proof of concept was taking so long and said they wanted it that night. The coordinator gave the reasons (the work order's full order puts the first box last; the day's review added the core-file fix, the canary's record and the headset window; the Frame's OS updates and crashes) and put one question: "Go for first boxes in the headset tonight on a shortcut path? It means: tonight's merged and reviewed code; the Frame manager types each start on your word (no Stop button; you stop by taking the headset off, or the run ends at its 30 s limit); the canary check is skipped for now; no alignment yet, so the box will be near the bottle but not exactly on it. Order: pull and rebuild, short camera probes on the new OS, synthetic boxes for 30 s (no camera), then first real boxes for 30 s. Each step still needs your word in the Frame manager's session. It does not count toward acceptance; the full steps follow afterwards." The owner: "Yes, first light tonight (Recommended)". What stays as it was: every gate closed; each run under a one-run scope record of its step (L-D3 for the synthetic boxes, L-D4 for the camera display) on the commit the display path's review and the core-file fix cover (abd0ef2); the presence watch armed on the camera display; attended, bounded runs; the passthrough rule, with the 30 s watch after each of these two first runs; the consent rule. What is set aside for that evening by this decision: the order canary, synthetic boxes, alignment, first boxes (the canary, row G8, stays unproven and is run later); the headset window of the same day's decision (the runs are started from the terminal by the Frame manager on the owner's word); L-D3's length and three stops (30 s and one stop); B4's alignment before the first boxes (a region estimated from E105 and E106 and the neutral alignment). The runs count toward no acceptance row. |
| First light: the approvals, the renewed decision and the stop (2026-11-28, evening) | The owner confirmed the evening's Frame manager session in the planner's session ("Yes, it is the Frame manager (Recommended)") and approved, each on its own question: the two camera checks on SteamOS 0.5.11 with nothing displayed ("Yes, approve both (Recommended)"); the 30 s synthetic boxes run ("Yes, approve it (Recommended)"); and, ahead and conditional on those being clean, the 30 s first boxes run through the estimated region ("Yes, approve it now (Recommended)"). Each was confirmed again in the Frame manager's session before it ran. The synthetic run ended in error at its pause ([E108](evidence/e108.md)), so the condition was not met; asked again with the fault explained ("Run the 30 s first real boxes tonight anyway, without a clean synthetic run first?"), the owner answered "Yes, run first boxes tonight (Recommended)". That run completed and SteamVR's compositor crashed as it ended ([E109](evidence/e109.md)). **The stop:** under decision 7's passthrough rule the camera track and every displayed step are stopped from that moment until the owner reopens them in the planner's session; the Frame manager and the coordinator agreed nothing further ran that night. Preparation that opens no camera and shows nothing (a pull, a rebuild, offline tests, a manifest, `--validate`) is not stopped. Also that evening the owner said the project is in high-speed mode until the usage reset: reviews and coders run in parallel and the coordinator checks more often; the standing rules on approvals, gates and consent are unchanged by it. |
| The older headset outputs retired (2026-11-29) | The second review of the display path found command lines that showed something in the headset with no one-run record: the replay overlay, the calibration marker of the mirror route, and the bridge's own test panel. Asked "Retire their headset output, as was done for the old still panel, so that camera_hud under a one-run record is the only way to show anything?", the owner answered "Yes, retire them (Recommended)". Their offline, validation and cloud uses stay. Work-order item L24. |
| D8. Tests and CI | The current CI layout stays. The load-dependent cancellation test is root-caused inside the D4 consolidation and never skipped, suppressed or quarantined. The suite gets a documented time budget. |

Coordinator's calls made under these decisions, after the council:

| Topic | Call |
| --- | --- |
| Signal policy | The primitive offers both signal modes (raise on signal, and record-and-poll) and takes the inherited-ignore policy as a parameter. The runner keeps honouring an inherited ignore; the suite entry normalises SIGINT for its children. |
| Progress streaming | Part of the primitive. `runtime/process.py` retired with B5 (#27) once the primitive streamed progress; the mirror launcher and the synthetic run supervise through the primitive. |
| Tracking tokens | They stay required, as decided on 2026-11-03, so the reporter integration precedes the diagnostic run and follows the bridge split. |
| Recall and budget | Chair recall is per-box at IoU 0.5 on the boxed set. The live budget is the inference p95 from a `mirror_recognize` run on the Frame. Both become one named constant each in code; the budget's number is the owner's: at most 200 ms, accepted on 2026-11-07 (`POC_THRESHOLD` and `LIVE_INFERENCE_P95_BUDGET_MS` in `sightcircuit/detection.py`; [reference](reference/detection.md#poc-threshold-and-live-budget)). |
| Locks | One hashed lock per requirement set, carrying both architectures' hashes, verified on the Frame when its setup next runs. |
| Active entry points | The eight named commands plus `mirror_check` and `frame_session_manifest` (ten at P2); `annotate_boxes` joined with C3b (#30, 2026-11-08), so eleven; `agent_enforcement_check` with B10 (2026-11-08), so twelve; `fallback_measure` with F3b (2026-11-08), so thirteen; `camera_recognize` with S7 (#62, 2026-11-09), so fourteen; `camera_hud` with L9 (2026-11-16), so fifteen; `camera_guide` with the guided window (#96, 2026-11-19), so sixteen. |
| Attempt budget counting | An attempt counts against the D2 budget when the observer judged the scene: a rejection at the scene precondition counts, and anything after the marker tile appears counts. A stop caused by connectivity or preparation does not count whatever its position in the run: a missing bridge build, a failed manifest verification, headset not connected, the connect watchdog, the marker ready timeout, or a vrserver session stop. Refined on 2026-11-07 after the A3 review (finding F1). |
| Race fixed | Fifty consecutive green runs of the cancellation test under CPU stress on the cloud runner, then one green ARM64 run on main. |
| Fallback measurements (F3) | Made with the calibration marker in the bridge's marker mode, extended to accept the visibility opcode (F3a), and read from the mirror with the marker decoder; no stream-mode HUD output and no gate change. The design's "high-contrast test tile" is the marker, the one tile the device is approved to show (2026-11-08). (Superseded for the device: the marker's real output and this run are retired, row "The older headset outputs retired (2026-11-29)" above.) |

## Upstream reuse plan (2026-10-31)

The [dated upstream review](history/poc-scope-2026-11-07.md#upstream-reuse-plan-2026-10-31)
preserves ranked sources, licenses, pins and adoption criteria. It adds no
integrated dependency or device compatibility claim. Pose history, projection
and smoothing remain deferred with world-locked labels; lifecycle and
measurement references remain relevant to WP10/WP12. Optional assistant,
screenshot and recovery experiments remain separate from acceptance.

## Open questions for planners

Authority, arrow tolerance, initial object and strip position are answered in
the table above. Whether the replay panel remains a fallback display and
whether world-locked labels return after acceptance remain future product
questions. They do not block this documentation work or change current scope.

## Capture supervisor fix (2026-11-04)

The approved two-race supervisor fix is merged as PR #24. It preserves
publication identity during cancellation and contains a worker started during
cancellation. This is an offline fix in the paused provider track, not a provider
restart or device result. See the [implementation reference](development.md#worker-containment-and-publication-recovery).

## Earlier sections

The complete earlier text is preserved in a [dated snapshot](history/poc-scope-2026-11-07.md).
These links retain previous section addresses; use the current sections above for guidance.

<details>
<summary>Historical section links</summary>

<a id="poc-scope-fixed-edge-hud-on-live-mirror-input"></a>
- [POC scope: fixed edge HUD on live mirror input](history/poc-scope-2026-11-07.md#poc-scope-fixed-edge-hud-on-live-mirror-input)

<a id="rules-kept-and-changed"></a>
- [Rules kept and changed](history/poc-scope-2026-11-07.md#rules-kept-and-changed)

<a id="execution-checkpoint-2026-10-31"></a>
- [Execution checkpoint (2026-10-31)](history/poc-scope-2026-11-07.md#execution-checkpoint-2026-10-31)

<a id="offline-handoff-delivery-2026-11-02"></a>
- [Offline handoff delivery (2026-11-02)](history/poc-scope-2026-11-07.md#offline-handoff-delivery-2026-11-02)

<a id="priorities-for-the-current-poc"></a>
- [Priorities for the current POC](history/poc-scope-2026-11-07.md#priorities-for-the-current-poc)

<a id="adoption-order-and-evidence"></a>
- [Adoption order and evidence](history/poc-scope-2026-11-07.md#adoption-order-and-evidence)

<a id="later-work-and-frozen-provider-references"></a>
- [Later work and frozen-provider references](history/poc-scope-2026-11-07.md#later-work-and-frozen-provider-references)

<a id="reviewed-source-revisions"></a>
- [Reviewed source revisions](history/poc-scope-2026-11-07.md#reviewed-source-revisions)

</details>
