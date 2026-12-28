<a id="why-this-design-exists"></a>

# HUD fallback input: time-multiplexed exclusion

**A design for the mirror route. It was replaced before it was finished, and no work on it is planned.**
One part is still in use: the bridge's [timed show and hide lines](#bridge-events).

The SteamVR mirror shows our own panel, so a detector that reads it would see its own display. The first
plan was a mask, and a mask needs a [proven mapping](../hud-qualification.md). This was the second plan:
hide the panel, read the mirror, show the panel again. It needs no mapping.

The owner chose it on 8 November 2026, when the last attempt to find the marker had failed
([E90](../evidence/e090.md)). On 16 November the Arcturus camera became the live input, and the mirror
route ended. The camera's pictures should not contain the panel, so nothing has to be hidden.

<a id="work-breakdown"></a>
<a id="the-new-contract"></a>

## What was built

| Part | State |
| --- | --- |
| The bridge's timed show and hide lines | Built. Every displayed run uses them |
| The [Python side](overlay.md#visibility-cycle-api-fallback-item-f2-2026-11-08) that sends a hide or a show and waits for the answer | Built. Only `fallback_measure --validate` and tests use it |
| The [marker mode](overlay.md#marker-mode-input-fallback-item-f3a-2026-11-08) that takes the same requests | Built. Only the validation marker is left, and it shows nothing |
| `fallback_measure`, the tool for the four times below | `--validate` works. The device run is [refused](../guides/fallback-measurement.md) |
| The rule that picks the frame, and the stage that hides, reads and shows | Never built |

## Bridge events

**This part belongs to every displayed run of today.** Each request to hide or show the panel has a number,
`cycle`. The bridge answers it with timed lines: requested, returned, and either SteamVR's own event or a
line that says the event is missing. [Visibility requests](overlay.md#visibility-requests-and-the-keepalive)
has every line, its fields and the time limit.

Two things to know when you read these lines:

- **In these lines, an event is matched by its type only.** SteamVR does not say which request it answers.
  Two requests within one 20 ms poll can therefore be mixed up. So can a hide by SteamVR itself while a
  hide request waits. The hides at a picture's deadline and at the end of a run are matched
  [in their order](overlay.md#when-a-hide-counts-as-done).
- **All times are nanoseconds of the host's `CLOCK_MONOTONIC`.** They can be compared with another
  program's times only if both run in the same time namespace ([`timebase_id`](hud-session.md#timebase_id)).

<a id="one-cycle"></a>
<a id="admission-window"></a>
<a id="show-after-the-window-expiry-on-the-existing-clock"></a>

## How it would have worked

One cycle:

1. Hide the panel and wait for SteamVR's event that it is hidden. Without the event, the cycle has no
   result.
2. Wait a measured time B, until the panel is gone from the mirror too.
3. Take one frame from the short window W that follows.
4. Recognise the objects in it.
5. Show the panel again, only after the window has closed. The picture still goes down at most one second
   after its frame was read.

**Which frame may be used.** It must be read inside the window, and it must differ from the last frame read
before the hide. A repeated frame is passed over. If no frame in the window will do, the cycle has no
result.

**Why B had to be measured.** A frame that differs shows only that something changed. It does not show that
the panel is gone, and it does not prove a live camera behind the mirror. In the one recorded series, the
small grey sample taken from each read had changed at all 99 comparisons ([E12](../evidence/e012.md)).

## Device evidence needed

The design needed four times from the headset. The run that would have measured them is cancelled and
refused, and nothing produces them now.

| Section of the tool's report | What it would have decided |
| --- | --- |
| `hide_to_absence` | The time B, and whether the mirror shows the panel at all |
| `hidden_event_delivery` | Whether SteamVR's event can confirm a hide, and how long to wait for it |
| `loopback_repeats` | Whether a window can pass without a new frame |
| `show_to_visible` | How long the panel is really up in a cycle |

The [measurement page](../guides/fallback-measurement.md) has the offline check, and what later runs showed
about the second time.

<a id="costs"></a>
<a id="risks"></a>

## Costs and risks

The panel would have been dark for much of the time, with one or two results a second. The figures below
assume 25 ms to hide, 100 ms for B, 200 ms for the window, 100 ms to recognise and 25 ms to show. That is
450 ms of darkness in every cycle. None of these times was measured.

| Results a second | Panel up in each cycle | Age of a result when it goes down |
| --- | --- | --- |
| 5 or 3 | Does not fit | Does not apply |
| 2 | 50 of 500 ms | 375 ms |
| 1 | 550 of 1,000 ms | 875 ms |

For other times, call the hide `h`, recognition `I`, the show `s` and the cycle `P`:

- the panel is up for `P - (h + B + W + I + s)`
- a result is `W + I + s` old when it appears, and `P - (h + B)` when it goes down

The risks:

- **If B is too short, the panel gets into the picture and nothing notices.** The measured time is the only
  guard.
- If SteamVR's events do not arrive, there are no results at all.
- If the mirror repeats frames, windows stay empty.
- The panel blinks once or twice a second near the edge of the view.
- The acceptance rows would have needed a new version first, because rows G3 and G4 are about a mapping.

<a id="what-would-become-dead"></a>
<a id="what-is-reused"></a>
<a id="what-is-bypassed"></a>

## What is retired with it

When the mirror route's code goes, these go: the mask and its counters, the candidate records, the marker
and its observer, the scene check, the prediction, the mask-fill evaluation, `fallback_measure`, and their
tests. Two parts may stay as diagnostics: `--analyze-still` and the marker mode.

These stay: the shared settings and packet layouts, the picture renderer, the generated header, the overlay
client and the bridge, and the pipeline. So do the [session tokens](hud-session.md), the code that
supervises a run, the checkpoint manifest, and the mirror source for recognition that shows nothing.

Nothing is deleted before row G10 is accepted, the gates are opened and the owner says so
([the order](../live-capture.md#held-and-later)). The list is then made again from the code.

The [whole design as it was written](../history/hud-fallback-2026-12-24.md), with every field and rule, is
in the history.
