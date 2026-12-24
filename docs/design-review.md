# Design review: architecture and implementation

This page is about a review of the code from 25 October 2026, at revision `833c556`. The review is
finished. Do not restart work from its lists: [current work](live-capture.md) says what comes next,
and [architecture](architecture.md) describes the code as it is now.

The [full review and its progress notes](history/2026-11-07-design-review.md) are kept unchanged.

<a id="summary"></a>

## Findings

The review found duplicated processing paths, much effort on a blocked capture provider, and
documentation that mixed design with test results. The titles below are the review's own words about
that revision.

| Finding | What became of it |
| --- | --- |
| <a id="1-the-documented-pipeline-is-not-in-the-code"></a>[1. The documented pipeline is not in the code](history/2026-11-07-design-review.md#1-the-documented-pipeline-is-not-in-the-code) | The code has shared frame, source, detector and output interfaces: [from a camera frame to a box](architecture.md#frame-processing) |
| <a id="2-effort-is-concentrated-on-a-blocked-path"></a>[2. Effort is concentrated on a blocked path](history/2026-11-07-design-review.md#2-effort-is-concentrated-on-a-blocked-path) | The [capture provider](reference/capture-provider.md) is paused |
| <a id="3-detector-mixes-inference-and-drawing-the-model-is-a-dead-end"></a>[3. Detector mixes inference and drawing; the model is a dead end](history/2026-11-07-design-review.md#3-detector-mixes-inference-and-drawing-the-model-is-a-dead-end) | Detection and drawing are separate, and a [second detector](reference/detection.md) was added |
| <a id="4-replay-contradicts-the-latest-frame-design"></a>[4. Replay contradicts the latest-frame design](history/2026-11-07-design-review.md#4-replay-contradicts-the-latest-frame-design) | With `--realtime`, [replay](reference/replay.md) follows the recording's own time and drops late frames |
| <a id="5-duplicated-infrastructure"></a>[5. Duplicated infrastructure](history/2026-11-07-design-review.md#5-duplicated-infrastructure) | One module each for frame storage, process supervision and output files: [pipeline](reference/pipeline.md) |
| <a id="6-packaging-and-tooling"></a>[6. Packaging and tooling](history/2026-11-07-design-review.md#6-packaging-and-tooling) | The package, Ruff and shared CI jobs exist: [development](development.md) |
| <a id="7-ci-can-pass-vacuously-and-does-not-cover-arm64"></a>[7. CI can pass vacuously and does not cover ARM64](history/2026-11-07-design-review.md#7-ci-can-pass-vacuously-and-does-not-cover-arm64) | CI has an ARM64 job, and required tests may not be skipped: [development checks](reference/development-checks.md#continuous-integration) |
| <a id="8-vr-overlay"></a>[8. VR overlay](history/2026-11-07-design-review.md#8-vr-overlay) | Labels fixed in the room are still deferred. The [overlay reference](reference/overlay.md) says what the bridge supports |
| <a id="9-documentation-weight"></a>[9. Documentation weight](history/2026-11-07-design-review.md#9-documentation-weight) | Guides, references and evidence are separate pages: [how this documentation is kept](documentation-plan.md) |

One correction was made later: MobileNet-SSD stretches its input, and YOLOX adds borders instead
(letterboxing).

<details>
<summary>Earlier sections</summary>

- <a id="smaller-issues"></a>[Smaller issues](history/2026-11-07-design-review.md#smaller-issues)
- <a id="proposed-work-order"></a>[Proposed work order](history/2026-11-07-design-review.md#proposed-work-order)
- <a id="progress"></a>[Progress](history/2026-11-07-design-review.md#progress)
- <a id="next-steps"></a>[Next steps](history/2026-11-07-design-review.md#next-steps)
- <a id="needs-the-headset"></a>[Needs the headset](history/2026-11-07-design-review.md#needs-the-headset)
- <a id="engineering-in-order"></a>[Engineering, in order](history/2026-11-07-design-review.md#engineering-in-order)
- <a id="remaining-from-items-13"></a>[Remaining from items
  1–3](history/2026-11-07-design-review.md#remaining-from-items-13)

</details>
