# Video stream reference review and strategy

This page is about a source review from 16 October 2026. It asked where SightCircuit could get live
pictures from: the existing SteamVR mirror, or an experimental Arcturus capture layer.

**Its answer** was to test the mirror first. That worked: objects were recognised in the mirror's
picture on the headset ([E48](evidence/e048.md)).

**Since then:** the capture layer is paused, and reading its pictures stays blocked. The program now uses
a third way, which the review did not look at: the left camera through the Arcturus camera SDK
([E99](evidence/e099.md)). The [camera reference](steam-frame-camera.md) describes all the sources, and
[current work](live-capture.md) says what comes next.

The [full review](history/2026-11-07-capture-reference-review.md) has the original analysis and links
to the exact source revisions.

## Findings that affect our implementation

The review found four limits of the capture layer. They still stand:

- it is not certain which camera a picture comes from;
- the program that writes the pictures does not signal when one is complete;
- how long a buffer stays valid, and how it is laid out, is not guaranteed;
- the speed of capture and recognition together was never measured.

SightCircuit's own trial of the layer read only metadata and blocked every picture
([E65](evidence/e065.md)). Do not run the public camera probe again unchanged: it interrupted the
view through the headset ([E3](evidence/e003.md)).

<details>
<summary>Earlier sections</summary>

- <a id="recommendation"></a>[Recommendation](history/2026-11-07-capture-reference-review.md#recommendation)
- <a id="what-the-references-actually-provide"></a>[What the references actually provide](history/2026-11-07-capture-reference-review.md#what-the-references-actually-provide)
- <a id="how-dedicated-arcturus-capture-works"></a>[How dedicated Arcturus capture works](history/2026-11-07-capture-reference-review.md#how-dedicated-arcturus-capture-works)
- <a id="implementation-order-and-acceptance-checks"></a>[Implementation order and acceptance checks](history/2026-11-07-capture-reference-review.md#implementation-order-and-acceptance-checks)

</details>
