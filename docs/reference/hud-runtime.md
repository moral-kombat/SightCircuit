<a id="hud-masking-calibration-and-expiry"></a>

# HUD rows, maximum age and mask

This page holds three sets of rules for what the app may show. Read the one you are about to change.

| Rules | Where they apply today |
| --- | --- |
| [Row selection](#row-selection): how detections become a list of names | The camera display, when its layout is the edge strip. The box panel shares the name and threshold rules |
| [One maximum age](#one-maximum-age): how long a result may stay up | Every display |
| [The mirror route's mask](#the-mirror-routes-mask): how our own panel is kept out of a picture | Generated pictures only. That route ended on 16 November 2026 |

Nothing here opens a gate.

## Row selection

A row (`HudRow`) is a cleaned name, a score and a rough view direction. It is never a position. Every list of rows
follows the same two rules, which live in `sightcircuit/hud/contract.py`:

- **The name** (`row_label`). ASCII letters, digits, spaces, `_` and `-` stay. The name is cut to 20 characters
  (`ROW_LABEL_CHARS`), then trimmed. A detection whose name has nothing left gets no row.
- **The list** (`select_rows`). Rows are ordered by score, highest first, then by name, then by direction. Of rows with
  the same name and direction only the first stays. The list ends at the layout's limit, 3 rows on the strip
  (`HudConfig.rows`).

### Rows from the camera

`camera_rows` in `sightcircuit/hud/camera.py` selects rows for the edge strip. It uses no mask, no calibration and no
split into eyes, which a test pins. A detection gets a row when all of this is true:

- Its score is between the threshold and 1. The caller passes the threshold; the proof of concept uses 0.5
  (`POC_THRESHOLD`).
- Its box is finite, not empty and inside the frame.
- Its name keeps at least one character.

More than 128 detections in one frame are refused: `hud_detection_budget_exceeded`.

`camera_hud --camera` needs two choices for the strip and has no default for either:

| Option | Effect |
| --- | --- |
| `--directions` | Each row has an arrow, or a dot for the middle |
| `--names-only`, instead of `--directions` | No arrow and no dot. Each name appears once |
| `--orientation VALUE` | How a direction in the image is turned into the wearer's view |

**The direction** is the place of the box's centre in a grid of 3 x 3 cells over the whole frame. A centre below 0.4 or
above 0.6 of an axis leaves the middle cell. Exactly 0.4 or 0.6 is still the middle.

**The orientation** names the operation that would make the image upright: `identity`, `flip_horizontal`,
`flip_vertical`, `rotate_180`, `rotate_90_cw`, `rotate_90_ccw`, `transpose` or `transverse`. In the code `identity` is
only the default, not a finding. The left camera's image is a quarter turn from upright
([E103](../evidence/e103.md)), and no headset run has tested the arrows.

**`--orientation` is not `--rotation`.** The rotation turns the image before recognition, and the arrows do not follow
it. The [camera HUD stage](camera-hud.md#two-layouts-and-a-region-of-view-items-b5-and-l17) has the pairs that match.

The strip's header reads "View direction (approx.)", also with `--names-only`.

The [box panel](box-panel.md#camera_boxes) refuses all three options, because it draws a box where the object is. Its
selector is `camera_boxes`.

`camera_rows` displays nothing itself. The camera HUD stage draws the rows and sends them to the bridge. Its tests in
`tests/test_hud_camera_rows.py` use generated detections. No displayed run has used the strip so far.

<a id="synthetic-validation-counts-and-one-maximum-age-2026-11-01"></a>
<a id="synthetic-validation-counts-and-one-maximum-age"></a>

## One maximum age

**No result and no picture stays up for longer than one second.** `MAX_DISPLAY_AGE_NS` is the maximum and the default for
every display.

- The second starts when the source frame was observed. Neither the end of recognition nor sending a picture again
  renews it. Only a newer frame does.
- A pipeline with a HUD stage refuses a longer age: `hud_max_age_exceeds_contract`. A shorter one also applies to the
  [validation checks](#counts-of-a-synthetic-run).
- A run or a calibration that ends earlier shortens the deadline further.
- The overlay bridge enforces the same second by itself; see [expiry](overlay.md#expiry).

<a id="runtime-calibration-and-one-margin-rule-2026-11-01"></a>
<a id="runtime-calibration-and-one-margin-rule"></a>

## The mirror route's mask

**This mask works on generated pictures only.** The SteamVR mirror also shows our own panel. So the mask covers the
panel's place before the detector sees the picture. No mask for real mirror pictures was ever accepted, and no work on
one is planned ([HUD qualification](../hud-qualification.md)). The code still runs in
`live_pipeline --synthetic-check --synthetic-hud` and in tests.

**Never reuse an old mask, silently recalibrate or enlarge the visible HUD beyond the qualified mask.**

### Who may issue a calibration

A `Calibration` says where the panel is in the picture, for which source and session, and until when. Only two functions
issue one:

| Function | For | Does the mask take it? |
| --- | --- | --- |
| `runtime.synthetic.fixture_calibration()` | Generated pictures whose source id starts with `synthetic:`. `synthetic_hud_calibration()` is the ready one for `SyntheticSource` | Yes |
| `MappingCandidate.calibration()` | A [candidate record](hud-candidates.md), also one made from an observer report | No: `hud_calibration_unvalidated` |

- `Calibration(...)` and `dataclasses.replace()` raise `TypeError`. So nobody can build, extend or edit one by hand.
- Behind the refusal stands the closed gate for real mappings: `hud_hardware_mapping_not_approved`.
- A calibration lasts at most 300 seconds (`hud_calibration_lifetime_invalid`). Its crop is the full frame
  (`hud_runtime_crop_unsupported`) and its orientation is 0 (`hud_runtime_orientation_unsupported`).

### What ends a run

The mask checks the situation when it is built and before rows are drawn. During a run it also checks when a frame is
captured, before and after recognition, and before each output.

| What must be true | Otherwise |
| --- | --- |
| The calibration is in force: `observed_ns <= now < expires_ns` | `hud_calibration_expired_or_clock_changed` |
| The source, the eye layout and the HUD configuration are the calibration's | `hud_source_changed`, `hud_capture_layout_changed`, `hud_config_changed` |
| So is the picture format, with all its metadata | `hud_capture_format_changed` |
| Each [session token](hud-session.md#the-five-tokens) that the source or a frame gives is equal, and of the same type | `hud_<token>_changed` |
| Once a frame has arrived, every token is known | `hud_<token>_undeclared` |
| The crop, the orientation and the HUD digest are equal, if the source or a frame gives them | `hud_crop_xyxy_changed`, `hud_orientation_degrees_changed`, `hud_config_sha256_changed` |

A change after the first frame can have another name, because the run compares each frame with the first one before it
asks the mask: `source_or_session_changed` or `native_capture_format_changed`.

**The first failure is final.** Recognition and display stop, and the outputs are cleared as the run ends. A new
calibration never extends an earlier result.

- A crop, orientation or digest that nobody gives means the full, upright frame and the fixed HUD.
- A version 1 record holds no format metadata, so it never matches a real mirror frame
  ([record versions](hud-candidates.md#record-versions)).
- A run's report has `calibration_provenance` and `calibration_expires_ns`.

`HudMask.select` is this route's own row selector. It drops a box that touches a masked region or crosses an eye. It
takes the direction inside the box's own eye, where `camera_rows` takes it over the whole frame.

### One margin rule

The mask is larger than the panel by a margin. `margin_valid` in `sightcircuit/hud/contract.py` is the one rule: a whole
number of pixels from `max(8, ceil(sum of measured error terms) + 2)` to 128.

| Used by | Allowed margin |
| --- | --- |
| The mask (`HudMask`), the marker observer (`ObserverConfig`) and the report conversion (`candidate.py`), which have no measured error terms | 8 to 128 pixels |
| The candidate record (`MappingCandidate.from_mapping`) | The rule with the record's own measured terms |

- An unknown error term adds nothing here. It stays a named unknown, and qualification rejects it.
- The guard of 2, the floor of 8 and the ceiling of 128 are chosen values, not measurements.
- A masked region must lie inside its eye and cover at most a quarter of it.
- The bridge draws no mask, so it has no copy of this rule.

The synthetic fixture has a margin of 8 pixels. In its 96 x 64 frame the panel's place is `(67, 42, 88, 56)` and the
masked region is `(59, 34, 96, 64)`.

After a change to the calibration or the margin, run from the checkout:

```bash
.venv-replay/bin/python -m unittest tests.test_hud_calibration tests.test_hud_mask \
  tests.test_hud_qualification tests.test_hud_candidate tests.test_capture_context
```

<a id="neutral-mask-fill-2026-11-03"></a>

### Neutral mask fill

`HudMask.prepare_counted` prepares each picture in this order:

1. It copies the frame at its native size.
2. It sets the panel's place plus the margin to zero.
3. It counts panel pixels that are still not zero. Any such pixel ends the run before recognition:
   `hud_mask_zeroing_failed`.
4. It fills each region with one neutral colour: the rounded mean of a ring of 8 pixels around it. The ring stays inside
   the same eye and outside every masked region.
5. Only then does it resize the picture.

**Changing any pixel of the panel must leave the detector's input unchanged.** The fill does not weaken the rule that a
detection touching the masked region fails a validation run.

The fill is there because MobileNet-SSD took a black region for a TV on 93 of 127 uniform grey pictures. With the fill it
did so on none. These are cloud results ([E76](../evidence/e076.md), [E78](../evidence/e078.md)). They support this choice
of fill, and say nothing about scenes seen through the headset.

`scripts/evaluate_mask_fill.py` compares fills; [HUD development](hud-development.md#hud-mask-fill-evaluation) has the
commands. The live path never imports its library.

### Counts of a synthetic run

These counts describe generated pictures, never a headset.

| In `pipeline.hud_checks` | In `g5_software` | Counts |
| --- | --- | --- |
| `frames_checked` | `frames_checked` | Frames checked |
| `unmasked_footprint_px` | Not there | Panel pixels left after they were set to zero |
| `mask_zeroing_failures` | `native_mask_zeroing_failures` | Frames with such pixels |
| `mask_overlap_rejections` | `hud_footprint_detections` | Boxes that touched the mask |
| `eye_crossing_rejections` | Not there | Boxes that crossed an eye |
| Not there | `mask_and_eye_boundary_rejections` | Both kinds of box together |
| Not there | `context_invalidations` | Changes of the source, session, format or calibration that ended the run |
| Not there | `frame_result_identity_failures` | Results that did not belong to their frame, or came out of order |

Without a HUD stage, `hud_checks` is null.

**One box has two consequences:**

- Outside a validation run, a box that touches the mask or crosses an eye is only dropped.
- In a validation run, any such box fails the whole run, even if its result came too late to be shown.

A box that does both counts as an overlap. In a validation run, `ValidationSink` sits before the sink that shows
anything. It checks the context, the identity and order of results, the times and the deadline. So a wrong result ends
the run before it is shown.

A failed validation ends with status `validation_failed` and exit code 1. A run that failed for another reason keeps its
own status: an error, `cleanup_failed`, or a cancellation with exit code 130.

| `g5_software.status` | Meaning |
| --- | --- |
| `checked_unqualified` | The run completed and nothing failed |
| `failed` | A check failed; `failure_reason` names it |
| `incomplete` | The run did not complete |
| `not_run` | Validation never started. The counts are null |

The block always says `evidence_kind: synthetic_fixture` and `physical_expiry_verified: false`.
