<a id="proposed-hud-mapping-qualification-and-device-validation"></a>

# HUD mapping qualification

**Set aside. The method on this page was never carried out, and no headset work on it is planned.**

It belongs to the mirror route, which ended on 16 November 2026. That route looked for objects in the
SteamVR mirror, and the mirror also shows our own panel. A mask had to cover the panel, or the detector
would have read its own display. **Qualification** was the separate review that decides whether such a
mask covers everything the panel shows, under known conditions.

The live input is now the Arcturus camera. Its pictures should not contain the panel, so the camera
display needs no mask and no mapping. [Acceptance row G8](live-capture.md#what-the-open-rows-ask) is the
test of that.

Of the route's [acceptance rows](live-capture.md#edge-hud-acceptance-gates), G3 (the panel is found and
measured in the mirror) was never accepted, and G4 to G6 were never run. All four are superseded. That
means neither passed nor failed.

**Two gates in the code still name these rows**, and both are closed: hardware mapping needs G4, and live
image input needs G4, G5 and G6. Nothing on this page opens a gate.

The library code for masks, mapping records and session tokens is still there, with its tests. It runs on
synthetic data only. The [reference pages](#reference-sections) hold its contracts.

## Evidence that qualification must add

The marker observer could report the copies of a marker that it found in the mirror. It could not say
which eye the mirror showed, whether the picture was fresh, or whether another copy was hidden. So even a
clean observation would have stayed `observed_unqualified`. A valid record proves nothing by itself
either.

Qualification needed two independent proofs:

1. **How SteamVR composes the mirror**, from its documentation: which eye, which crop and rotation, every
   place the panel can appear, and when a copy can appear, move, disappear or be covered.
2. **An approved, bounded trial on the headset** that confirms this under the allowed conditions.

Observations alone cannot show that an unseen copy is impossible.

**Never guess the eye.** The size of the picture does not tell it. Neither does covering one eye, or a
wearer who says "one tile". A marker shown to one eye only could have told, if SteamVR offers and
documents that for the mirror. Without a direct proof, the work would have stopped at row G3.

## Proposed G4 method

The six steps, in short. The [full text](history/hud-qualification-2026-11-07.md#proposed-g4-method) is
kept in history.

1. Pin the checkout, the bridge and the versions. Check that the run can be stopped and that passthrough
   is normal.
2. Establish how the mirror is composed, for every display state that is allowed.
3. Observe the marker in each of those states.
4. Derive the mask from every copy seen, plus a margin.
5. Test that any change of the situation stops the run.
6. Have the evidence reviewed.

These rules would hold again for anyone who comes back to the mirror:

- An unexplained, clipped, overlapping or missing copy rejects the trial. A position is never guessed.
- The marker has exactly the panel's size, place and opacity.
- The margin comes from measured errors: the position, the image filter and the movement between two
  reads. One unknown error rejects the mask. So does a mask that grows too large or leaves the picture.
- Five reads a second cannot bound a fast head movement. In [E90](evidence/e090.md) the marker moved about
  45 pixels in 0.2 seconds while the wearer turned.
- Any change of the source, session, format, tracking origin, panel configuration or limits ends the
  mapping. So does a restart of SteamVR. A mapping has an end time, and nothing extends it.
- Qualification is a reviewed decision for one pinned session. It is never a flag that a file or an option
  can set.

## Separately scoped device validation

Testing the mask and the expiry needed something on show, and showing something needed those tests first.
The plan was a separate diagnostic path, off by default and approved for one run at a time. **It was never
built for the mirror.** The camera display uses a [one-run record](reference/one-run-record.md)
instead, which has no mapping and no mask.

These rules of the plan hold for every displayed run today:

- **A `HideOverlay` or `DestroyOverlay` call that returned, a process that ended, or a panel missing from
  the mirror does not prove what the wearer sees.** So the wearer is asked.
- A picture's deadline counts from the moment its source was observed, at most 1,000 ms. Repeats and
  settings never extend it.
- A failed run stays on record and is looked into before a changed run is proposed.

The plan also said that switching the source, restarting a service or using a workaround is never part of
a pass. Its limits were 20 seconds and 5 pictures a second. The rules of today's runs are in
[current work](live-capture.md#the-running-program-2026-12-22).

## Reports and G6 acceptance

The [device report form](templates/hud-device-validation-report.json) belongs to rows G3 to G6. It was
never filled in. An empty field means unknown, and filling it in approves nothing.

Reports of `live_pipeline --synthetic-hud` still use its names: the counts of its `g5_software` block, and
the time statistics that its `g6_acceptance.latency` block lists.

Row G6 asked for at least 60 seconds with head turns and one kind of object. The panel itself was never to
be detected, and a result had to go when its object left the view. Row G10 of the camera display replaced
it, with a [form of its own](templates/camera-hud-device-report.json).

<a id="next-device-checkpoint"></a>

## The last trials

No more trials are planned on this route. The last ones were [E83](evidence/e083.md), [E89](evidence/e089.md)
and [E90](evidence/e090.md). Only two more were allowed after E83, and E89 and E90 were those two. The
[retired checkpoint page](guides/hud-checkpoint.md) says what happened.

The camera display has its own [guide](guides/camera-hud.md). What a checkpoint manifest pins is on the
[development page](reference/hud-development.md#checkpoint-artifact-manifest).

One finding matters to anyone who looks for a marker in a picture: a bright shape that touches the marker
usually defeats the decoding. The background around it should stay dark
([details](reference/hud-observation.md#the-o3-rule-2026-11-06)).

## Reference sections

These sections moved to their own pages. Their old addresses still work:

<a id="offline-candidate-records"></a>
- [Offline candidate records](reference/hud-candidates.md#offline-candidate-records)

<a id="observer-report-to-candidate-2026-11-01"></a>
- [Observer report to candidate](reference/hud-candidates.md#observer-report-to-candidate-2026-11-01)

<a id="runtime-calibration-and-one-margin-rule-2026-11-01"></a>
- [Runtime calibration and one margin rule](reference/hud-runtime.md#runtime-calibration-and-one-margin-rule-2026-11-01)

<a id="synthetic-validation-counts-and-one-maximum-age-2026-11-01"></a>
- [Synthetic validation counts and one maximum age](reference/hud-runtime.md#synthetic-validation-counts-and-one-maximum-age-2026-11-01)

<a id="neutral-mask-fill-2026-11-03"></a>
- [Neutral mask fill](reference/hud-runtime.md#neutral-mask-fill-2026-11-03)

<a id="session-tokens-for-the-mirror-source-2026-11-03"></a>
- [Session tokens for the mirror source](reference/hud-session.md#session-tokens-for-the-mirror-source-2026-11-03)

<a id="observed-session-tokens-for-the-candidate-2026-11-03"></a>
- [Observed session tokens for the candidate](reference/hud-session.md#observed-session-tokens-for-the-candidate-2026-11-03)

<a id="geometric-prediction-cross-check-2026-11-04"></a>
- [Geometric prediction cross-check](reference/hud-observation.md#geometric-prediction-cross-check-2026-11-04)

<a id="marker-stop-path"></a>
- [Marker stop path](reference/hud-observation.md#marker-stop-path)

<a id="observer-scene-precondition-2026-11-04"></a>
- [Observer scene precondition](reference/hud-observation.md#observer-scene-precondition-2026-11-04)

<a id="one-margin-rule"></a>
- [One margin rule](reference/hud-runtime.md#one-margin-rule)
