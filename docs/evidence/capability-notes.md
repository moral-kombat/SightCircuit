# Capability details

These notes give the detail behind the short rows on the [status page](../status.md). They
summarise the numbered records and are not test results themselves. If a note and a record
differ, the record counts. Dates without a year are in 2026. What happens next is in
[current work](../live-capture.md#current-work-order).

## Displayed runs so far

Thirty-one runs have shown our box panel in the headset. All are device reports; none was checked
from the cloud. None is accepted for an acceptance row.

| Date | Shown | How it ended | SteamVR's compositor |
| --- | --- | --- | --- |
| 28 November ([E108](e108.md)) | Synthetic boxes, 14.5 seconds of a planned 30 | An error at the pause: the bridge asked at once whether the panel was hidden, and SteamVR still said visible | Kept running |
| 28 November ([E109](e109.md)) | Camera boxes, 30 seconds, the first ever. The box overlapped the bottle, too high | At its own limit | Crashed as the bridge disconnected; the session restarted |
| 3 December ([E110](e110.md)) | Synthetic boxes, 30 seconds, on a bridge with a slower ending | At its own limit | Kept running |
| 6 December ([E112](e112.md)) | Synthetic boxes, 110 seconds with eight pauses | At its own limit | Kept running |
| 12 December ([E116](e116.md)) | Synthetic boxes, 90 seconds (step L-D3) | At its own limit | Kept running |
| 12 December ([E116](e116.md)) | Synthetic boxes, 36 seconds | The wearer's Stop | Kept running |
| 20 December ([E117](e117.md)) | Synthetic boxes, 90 seconds (step L-D3 again) | At its own limit. The tracking service was killed in the watch after it, so the run does not count | Kept running |
| 22 December ([E118](e118.md)) | Camera boxes, four runs: 84, 84, 16 and 84 seconds | Three at their own limit, the third by the wearer's Stop | Kept running through all four |
| 24 December ([E119](e119.md)) | Camera boxes in the app, six runs: 33, 100, 293, 58, 100 and 100 seconds | The first by taking the headset off, the third and fourth by the wearer's Stop, the others at their own limit | Kept running through all six |
| 24 December ([E120](e120.md)) | Camera boxes in the app, now gliding, 100 seconds | At its own limit | Kept running |
| 25 December ([E121](e121.md)) | Camera boxes in the app, now cyan and white, two runs: 100 and 474 seconds | The first at its own limit, the second because SteamVR was gone | Killed during the second, from what is not known; the view went blank |
| 26 December ([E122](e122.md)) | Camera boxes in the app, twice 100 seconds. In the first, with shared pictures, old boxes stayed in view | At their own limit | Kept running through both |
| 28 December ([E123](e123.md)) | Camera boxes in the app, three runs: 100, 70 and 100 seconds. In the first two, with shared pictures, old boxes stuck in view; in the third, with copies, the boxes flickered | The second by the wearer's Stop, the others at their own limit | Kept running through all three |
| 1 January 2027 ([E124](e124.md)) | Camera boxes in the app opened from its icon, six runs: 100, 72, 100, 38, 20 and 28 seconds. In the first two, with Vulkan pictures, old boxes stuck in view; in the others, with copies, the labels flickered a little | The second by the wearer's Stop, the fourth and fifth by the app at a display error, the sixth by the Frame manager, the others at their own limit | Kept running through all six |

The camera was on in twenty-five of the thirty-one. The longest run lasted 7 min 54 s.

## Bounded mirror recognition

- In [E48](e048.md) the program read 100 frames from the SteamVR mirror and processed 51, about 5
  a second, with a mean inference time of 40 ms. The user confirmed that labels and boxes in the
  preview matched, and that passthrough and tracking were normal.
- In [E81](e081.md), on 3 November, the rewritten program ran again. `person`, `sofa` and
  `tvmonitor` matched what the owner saw. A first attempt without the wearer's confirmation is
  kept in the record as invalid.
- Accuracy over many scenes and continuous display were not tested.

## Native head-relative VR replay panel

- In [E47](e047.md) 576 pictures were submitted to a panel in the headset, which closed cleanly.
  The user saw the panel and its labels, with normal passthrough.
- In [E81](e081.md) all 400 frames of a real-time run were submitted, and the panel kept changing
  to the end. Others report that such panels freeze after about 200 updates. One run on one
  headset does not settle that. The box panel has since taken 10,050 updates in one run, and none
  was refused ([E121](e121.md)). That does not settle it either.
- The replay's headset output was retired on 29 November. The bridge itself lives on in the box
  panel. Its later way of connecting ([E84](e084.md)) has worked in every displayed run above.

## Real-time recorded replay

- Before it was made faster, replay reached 0.97 processed frames a second on the headset
  ([E53](e053.md)).
- After a change to skip to key frames and always take the newest frame, replay kept 0.94 of real
  time on a synthetic clip in the cloud, where the old version was as slow as before
  ([E62](e062.md)). That is not a headset measurement.
- On the headset, on 3 November, it processed 8.4 frames a second with that evening's recording
  and build ([E81](e081.md)). No latency percentiles were taken. One result is not a guarantee.

## Candidate detector and evaluation harness

- [E73](e073.md) corrected how MobileNet-SSD's colour channels were centred, and how the evaluator
  scales the boxes drawn on a test picture before it compares them with the found ones.
  [E76](e076.md) added the comparison tools and the seed check that CI runs. Neither chose a
  detector.
- [E80](e080.md): on the original grey still of [E61](e061.md), both detectors again missed the TV
  at the 0.5 threshold. YOLOX's best score for it was 0.427. The miss is reproduced, not
  explained.
- [E81](e081.md): on five stills without boxes, both detectors missed the bottle and the sofa,
  found the chair, reported no bottle once it was gone, and did not call the rug a sofa.
- [E93](e093.md): on six stills of a chair, taken from the SteamVR mirror, MobileNet-SSD found it
  in 4 and YOLOX-Nano in 3.
- These sets are too small to choose a default. The comparison is on hold. For the app the owner
  chose YOLOX-Nano, after a run of 100 seconds with it on the headset ([E120](e120.md)).
- On 24 December four recognizers were compared in the cloud on
  [public photographs of rooms](../reference/detection.md#recognizers-compared-in-rooms-cloud-2026-12-24).
  That says nothing about the headset's camera pictures.

## Fixed edge HUD, marker and offline live pipeline

This was the mirror route: a strip at the edge of the view, fed from the SteamVR mirror. Its
headset work has ended.

- The mask, the one-second expiry and the qualification format pass offline
  ([E72](e072.md), [E74](e074.md), [E76](e076.md), [E78](e078.md)).
- One marker run ended with a green view. The report explains why the software stopped
  ([E75](e075.md)), not why the view turned green. The owner accepted a rehearsed recovery on
  3 November, which closed row G2 ([E79](e079.md)). The rehearsal had no green view, so it shows
  that the procedure is safe, not that it cures the fault.
- The three last attempts to find the marker in the mirror were rejected: the first stopped before the
  marker was shown ([E83](e083.md)), the second could not decode it ([E89](e089.md)), and the third
  decoded it once and then saw it move too far while the wearer turned ([E90](e090.md)).

## Guarded on-device agent runner

- The guard, the runner and the installer were first tested in the cloud ([E77](e077.md)).
- On 3 November the installer's checks passed on the headset ([E82](e082.md)).
- On 8 November all seven forbidden calls that were made were refused: four by the guard, two by the
  task runner, and a picture read by the settings before the guard was asked ([E92](e092.md)). Two of
  the nine planned cases could not be tried, because that version of Claude Code has no Glob tool in
  the mode used. Reading outside the checkout, reading private files and network calls were checked
  offline only.
- On 22 December the owner's guarded agent ran twelve tasks. Eight passed, three ended with exit 1,
  and the unit tests ran into their time limit ([E118](e118.md)).

## Paused capture-provider track

<a id="capture-watchdog-providerlayer-lifecycle-and-exact-recovery"></a>

**Workers and recovery.** 28 tests with generated data passed on the headset ([E35](e035.md)). They
do not show that a real driver or layer works, or that a real headset is restored. Two races in the
supervisor's cancellation were fixed on 4 November and tested in the cloud only ([E84](e084.md)).

<a id="metadata-only-provider-and-producer-synchronization-review"></a>

**Metadata only.** The third version of the provider was built on the headset and its 24 tests with
generated data passed, without activating a layer ([E36](e036.md), [E37](e037.md)). The layer keeps
and exports no image file descriptors.

<a id="bounded-metadata-layer-trial-and-post-exit-recovery"></a>

**Trials with SteamVR.** Stopping SteamVR on its own was tried once and failed: it took the graphical
session down with it, which then restarted by itself. The check before such a run now refuses it
([E63](e063.md)). A platform session test then passed ([E64](e064.md)). Two trials
loaded the provider and restored the normal start. They found eight stable candidate records, but
the full list never settled ([E65](e065.md)). [E46](e046.md) has the state before.

Access to live images stays blocked, and the track is paused.
