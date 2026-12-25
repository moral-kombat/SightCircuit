# Offline lifecycle review, 2026-10-31

This page is about one failed run of the mirror's marker check, called "V4", and the fixes that
followed. The [full investigation](history/2026-11-07-lifecycle-review.md) is kept unchanged. The
records are [E75](evidence/e075.md) (what was recovered from the run), [E72](evidence/e072.md) (the
four corrections below), [E76](evidence/e076.md) (the marker stop and the lost guardian) and
[E79](evidence/e079.md) (the recovery rehearsal).

<a id="recovered-v4-software-termination-chain"></a>

## Why the run stopped

The observer rejected a marker sample and asked the overlay bridge to stop. The bridge stopped cleanly.
The report still says "forced termination", because the program had already asked for it. The outer
supervisor did not time out.

This explains why the software stopped. It does not explain the green view the wearer saw, nor why the
marker did not match.

<a id="independently-demonstrated-defects"></a>

## What was fixed

Offline work corrected four things: the size limits for native images, the position of the pixels in an
expiring picture, how long a result may live, and how the session helper reports a failure. None of them
was shown to be the cause of the failure on the headset.

## Marker stop and guardian loss, 2026-11-01

After a rejected sample, the marker client waits for the bridge's own timer. A cancellation or a
timeout still forces the end, and the report says so. If the guardian process is lost, its
supervisor stops the worker's process group. These are software results with limits: see the
[analysis and its tests](history/2026-11-07-lifecycle-review.md#marker-stop-and-guardian-loss-2026-11-01).

The marker's display on the headset has since been retired. Its offline modes stay.

<a id="evidence-needed-to-advance-g2"></a>

## What closed the lifecycle row (G2)

On 3 November 2026 the owner rehearsed the recovery procedure: switch to the grey tracking view, then
back to colour. The view and the tracking stayed normal and no green view appeared
([E79](evidence/e079.md)). That closed row G2 of the
[acceptance rows](live-capture.md#edge-hud-acceptance-gates).

The cause of the green view is still unknown. The rehearsal does not prove that the procedure cures it,
and a clean end of the software does not prove that the view came back.

<a id="pinned-upstream-review"></a>

## The upstream program that was read

The review read `frame-perf-overlay` at `066a5c87b4cc57a54ce60fbaea69e9fa39ae3a94` for how it cleans up and
measures. No code was copied: [third-party notices](../THIRD_PARTY.md#research-references).
