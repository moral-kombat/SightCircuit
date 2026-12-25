# HUD observation and prediction tools

**Mirror route, ended on 16 November 2026. The marker observer's headset runs are retired and refused
(`hud_marker_observation_retired`).**

The observer looked for a marker in the SteamVR mirror, to find out where our display of that time, the edge
strip, appears there. The prediction calculates that place instead. Neither can
[qualify a mapping](../hud-qualification.md) by itself.

Read this page before you change or remove `observation.py`, `scene.py`, `marker.py` or `geometry.py` in
`sightcircuit/hud/`, or when an old report names a reason or a limit. One section is about two numbers that
every displayed run still uses: [the connect budget](#the-bridges-connect-budget).

| Part | State |
| --- | --- |
| `hud_marker_observer.py --analyze-still` | Works on one saved picture. Opens no device |
| `hud_view_prediction.py` | Works on a saved record. Opens no device |
| `observe()` in `sightcircuit/commands/hud_marker_observer.py` | Runs only in tests, on made-up pictures with the validation marker |
| `hud_marker_observer.py` with a [device option](../guides/hud-checkpoint.md) | Refused with exit 2 |
| `hud_marker_observer.py` without an option | Reports `not_run`, exit 3 |

The trials of November 2026 are on record. [E83](../evidence/e083.md) stopped at the scene check, before any
marker was shown. [E89](../evidence/e089.md) showed the marker but could not read its tags.
[E90](../evidence/e090.md) read it once, and then it moved too far.

<a id="pre-attempt-review-of-the-stops-before-a-marker-2026-11-07"></a>
<a id="1-the-bridges-connect-budget-and-the-clients-ready-wait"></a>

## The bridge's connect budget

**Every displayed run uses these two numbers.** The bridge has 6 seconds to connect to SteamVR
(`BRIDGE_CONNECT_BUDGET_SECONDS`). Its clients wait 8 seconds for its `ready` line
(`BRIDGE_READY_WAIT_SECONDS`). The 2 seconds between them (`BRIDGE_READY_MARGIN_SECONDS`) are for starting
the process, loading the SDK and delivering the bridge's last line.

- **The wait must stay longer than the budget.** Otherwise the client ends the bridge by force. The report
  then says `cleanup_ok: false` and loses the bridge's own reason.
- When the budget runs out, the bridge says `watchdog_expired:connect` and exits with 124. If it says
  nothing for 8 seconds, the client gives up. The reason is then `marker_ready_timeout`, or in the stream
  clients "Overlay bridge did not initialize within 8 seconds".
- The 6 seconds were chosen in the cloud. No displayed run on record has reached them. In the run whose log
  has the times, connecting took about 46 ms ([E112](../evidence/e112.md)).
- Both numbers are in `sightcircuit/hud/contract.py`. The
  [development page](hud-development.md#change-a-value-that-python-and-the-bridge-share) says how to change
  one.

The [bridge reference](overlay.md#connecting-output-and-the-watchdog) has the steps of the connection and
its errors.

<a id="geometric-prediction-cross-check-2026-11-04"></a>
<a id="geometric-prediction-cross-check"></a>

## Geometric prediction

The prediction calculates where the edge strip should appear in the mirror. **It can never qualify a
mapping.** Its output always says `kind: geometric_prediction`, `prediction_only: true` and
`qualifies_mapping: false`. A candidate record that names it as evidence is refused:
`hud_evidence_provenance_invalid`.

It starts from a view record, which the bridge reads from a running SteamVR:

```bash
artifacts/overlay-bridge/sightcircuit-overlay-bridge --headset-view-record --allow-runtime-query
```

**This command contacts SteamVR, so on the headset it needs the owner's approval.** No record shows that it
was ever run there, and nothing asks for it now. It joins as a background client only. It reads the view's
mode, size, crop, aspect ratio and blend range, and both eyes' transforms and projections. It changes
nothing. Without SteamVR it says `vrserver_not_running`.

The prediction itself reads only the saved record:

```bash
python3 scripts/hud_view_prediction.py VIEW_RECORD.json
```

- The file is the bridge's whole report or only its `view_record`: one ordinary file of at most 64 KiB.
- Exit 0 means that there is a prediction, whatever its status. Exit 1 means an unusable record
  (`record_unusable`), and exit 2 wrong usage.
- The status is `inside`, `partly_off_frame`, `off_frame`, `behind_eye`, `degenerate`,
  `unsupported_view_mode` or `unsupported_cropped_view`.
- It assumes that the mirror shows one eye's view at its own size, uncropped. Whether `/dev/video99` does is
  unknown, and the output says so.
- The strip is cut to a window a quarter of the frame larger on each side. A point outside it means a broken
  record or a fault in the code. It is refused (`hud_projection_outside_window`), never moved to the edge.

The clipping comes from another project ([third-party notices](../../THIRD_PARTY.md#hud-geometric-prediction)).

<a id="marker-stop-path"></a>
<a id="2-the-marker-warmup-window"></a>
<a id="3---record-session-tokens"></a>
<a id="4-every-stop-before-a-marker-and-what-counts"></a>

## A marker run and its reasons

This is what `observe()` does, in tests only:

1. It checks that the bridge is built. If it was given a session, it reads the
   [session tokens](hud-session.md#the-five-tokens).
2. It needs two different pictures without a marker, within 2 seconds. That is the baseline.
3. It starts the marker. For 2 seconds it tolerates pictures without any marker (`MARKER_WARMUP_SECONDS`)
   and counts them in the report (`warmup_frames_without_marker`). It never tolerates a single tag or an
   incomplete marker.
4. It collects at least three samples and ends `observed_unqualified`, exit 2.

A longer tolerance would never accept more. It would only delay the rejection.

| Limit | Value |
| --- | --- |
| Reads | At most 5 a second, numbered without a gap |
| Length | 1 to 20 seconds, at most 100 samples |
| Copies of the marker in one picture | 4 |
| Movement of a corner from the first sample | 8 px |
| Margin around the copies | 16 px |
| How late the analysis of the last read may end | 1 second after the end of the run (`PROCESSING_GRACE_SECONDS`) |

Within these limits, a slow analysis only means fewer reads.

**How the marker ends.** Its own timer ends it; the end of the input does not. So it is never up longer
than it was started for. When a run is rejected, the marker stays up until then: the client closes the input
and waits for the timer, and at most 2 seconds more.

Ctrl-C, SIGTERM, a missing `ready` line or an overrun ends the marker by force: SIGTERM, then SIGKILL, and
`cleanup_ok: false`. In the report, `stop_requested` says that the client asked the bridge to end, and
`escalated` that it used force. If the guardian process is killed, the supervisor ends the rest and still
reports `cleanup_ok: false`.

**A rejected run is not a failed cleanup.** Exit 1 with `cleanup_ok: true` is its normal end. The reasons:

| When | Reasons |
| --- | --- |
| Before anything opens | `hud_marker_observation_retired`, `observer_duration_out_of_bounds`, `observer_config_invalid`, `observer_mirror_opt_in_required`, `observer_fixture_backend_required`, `native_marker_bridge_not_built`, `observer_session_tokens_declaration_failed`, `observer_session_tokens_declaration_too_slow` |
| The reads | `observer_sequence_gap`, `observer_format_changed`, `observer_sequence_or_time_changed`, `observer_config_changed`, `observer_image_invalid`, `observer_short_frame`, `hud_capture_format_invalid`, `hud_capture_metadata_invalid`, `observer_session_tokens_read_failed`, or the source's own error |
| The scene | `observer_bright_saturation`, `observer_speck_density`, `observer_contour_budget`, `observer_quad_budget`, `observer_outline_budget`, `observer_contour_census_mismatch`, `observer_pixel_budget` |
| The baseline | `baseline_distinct_clear_frames_not_established`, `baseline_processing_exceeded_observation_deadline` |
| The bridge | `marker_ready_timeout`, or the bridge's own error: from [connecting](overlay.md#connecting-output-and-the-watchdog) or from the [marker mode](overlay.md#marker-mode-input-fallback-item-f3a-2026-11-08) |
| The marker | `no_complete_marker`, `orphan_marker_tag_or_incomplete_copy`, `ambiguous_marker_orientation`, `ambiguous_overlapping_marker_copies`, `observer_copy_budget`, `marker_copy_count_changed`, `expected_copy_count_mismatch`, `unstable_marker_movement_or_assignment`, `marker_margin_escapes_capture`, `observer_sample_budget`, `insufficient_complete_marker_samples`, `marker_processing_exceeded_observation_deadline` |
| The report | `observer_session_tokens_report_invalid`, `native_marker_config_mismatch`, `inconsistent_marker_deadline_or_mode`, `invalid_marker_worker_report`, `invalid_marker_visibility_evidence`, `validation_cannot_claim_runtime_visibility`, `calibration_visibility_policy_not_confirmed` |

A report over 128 KiB loses its samples and ends `report_budget_exceeded`, exit 1.

<a id="observer-scene-precondition-2026-11-04"></a>

## Observer scene precondition

Before it looks for a marker, the observer checks that the picture is simple enough. The check is in
`sightcircuit/hud/scene.py`. A run that it stops reports the numbers once, as `scene_statistics` with
`scene_statistics_source`. They are counts, never pixels. `precondition.rejection` names the limit that
stopped the run. If the counting itself fails, the match diagnostics hold `scene_statistics_error`.

`hud_marker_observer.py --analyze-still PICTURE` runs the same check on one saved picture. The
[checkpoint page](../guides/hud-checkpoint.md#measure-the-observers-scene-precondition-on-saved-stills) has
the commands. It opens no mirror, camera or bridge.

- Exit 0 means analysed (`analyzed`), even if the scene would be refused. Exit 1 means that the file was
  refused (`refused`).
- It takes one PNG or JPEG of at most 64 MiB and 8,388,608 pixels. The size of the picture is checked before
  it is decoded.
- `provenance_verified` is always `false`. `fidelity` is `lossless_png_origin_unverified` for a PNG and
  `lossy_approximation_of_a_native_mirror_read` for a JPEG.

A file is refused with one of these names:

- the path: `observer_still_device_path_refused` (under `/dev`, `/proc` or `/sys`),
  `observer_still_symlink_refused`, `observer_still_not_regular_file`, `observer_still_unreadable`,
  `observer_still_changed_while_opening`
- the content: `observer_still_too_large`, `observer_still_format_unsupported`,
  `observer_still_undecodable`, `observer_pixel_budget`
- anything else: `observer_still_analysis_error:<type>`

On the headset this was done once, for a picture of a chair. It passed every limit
([E88](../evidence/e088.md)).

### The O3 rule (2026-11-06)

The check runs in this order, and the first limit exceeded names the rejection:

1. `observer_bright_saturation`: more than half of the pixels have a grey value of 180 or more.
2. `observer_speck_density`: more than 1,700 specks per megapixel. A speck is a connected bright area that
   fits into 5 x 5 pixels.
3. `observer_contour_budget`: more than 4,096 bright contours. They are counted before any is traced. If
   tracing then finds another number, the reason is `observer_contour_census_mismatch`.
4. `observer_quad_budget`: more than 256 four-sided shapes.
5. `observer_outline_budget`: more than 16 four-sided shapes that could be a marker's outline. That means a
   shortest edge of at least 32 px and a longest of at least 80 px.

| Limit | Value | Why |
| --- | --- | --- |
| `MAX_BRIGHT_FRACTION` | 1/2 | Above it, a marker at a random place is more likely than not to touch something bright |
| `SPECK_EXTENT_PX` | 5 | Anything this small stays below the smallest area that counts as a four-sided shape |
| `MAX_SPECKS_PER_MEGAPIXEL` | 1,700 | At this density, specks spoil a marker of 0.75 times its size about half the time |
| `MAX_CONTOURS` | 4,096 | Limits the computing time, in the cloud about 10 microseconds a contour |
| `MAX_QUADS` | 256 | Limits the computing time. One marker gives 6, or 17 at exactly three times its size |
| `MAX_OUTLINES` | 16 | One marker gives 2, so four copies give 8. That is doubled |
| `STATISTICS_MAX_CONTOURS` | 16,384 | Not a rejection. Above it the statistics skip the tracing and say `skipped_over_statistics_limit` |

The statistics have schema version 2. Each version has its own fixed limits (`SCHEMA_BUDGETS`). So an old
report of version 1 still validates, and a report with other limits does not.

**Passing does not mean that a marker will be found.** The limits do not see a bright shape that touches the
marker. At the marker's own size or larger, that ends as an orphan rejection. Below about 0.8 of its size, a
copy can be missed without a word.

The nine saved pictures from the headset pass, as far as their counts are known. Of six public outdoor
photos, three fail on specks and one on brightness. The test pictures of noise fail. The test pictures with a
marker are made up too: they leave out the mirror's filtering, tone mapping and compression.

<a id="stage-two-decode-at-the-mirrors-scale-a5-2026-11-07"></a>

## Stage-two decode at the mirror's scale

The marker is 320 x 128 px, as large as the edge strip's picture. Every size below is a fraction of that. In
the mirror the marker appeared at 0.86 to 0.885 ([E89](../evidence/e089.md), [E90](../evidence/e090.md)).

The first decoder compared the small tags with a sharp template, pixel by pixel. Any change of size blurs
the tags, so it failed although the whole pattern matched. The decoder now asks for all of these:

| Name in `failed_checks` | What must hold |
| --- | --- |
| `whole_pattern_error` | The marker differs from the template, transformed in the same way, by at most 13 grey levels on average (`WHOLE_PATTERN_MAX_MAE`) |
| `outline_brightness` | On each side, the brightest row of the border averages at least 200 (`OUTLINE_MIN_MEAN`) |
| `tag_pattern_error` | Each tag has a contrast of at least 60 (`TAG_MIN_CONTRAST`) and a bright level of at least 200 (`TAG_MIN_BRIGHT`) |
| `code_bit_error` | Every bit is right, with a margin of at least 0.4 (`BIT_MIN_MARGIN`) |
| `marker_too_small` | The marker has at least 0.5 of its size (`MIN_MARKER_SCALE`). At exactly 0.5 it can go either way |

Tags without a complete marker reject the read as `orphan_marker_tag_or_incomplete_copy`, if their margin is
at least 0.25 (`FRAGMENT_MIN_MARGIN`). A dark rectangle in the room can cause that by chance. It then rejects
a good read; it never accepts a bad one.

- **On the headset** the decoder read the marker once, at 0.885 of its size, with every check passing
  ([E90](../evidence/e090.md)).
- **In made-up pictures** it accepts a complete marker from 0.6 to 1.2 of its size with little blur
  (Gaussian, sigma 0.5 px), and from 0.75 to 1.2 with more (sigma 0.8 px). It missed at most one of twelve.
  One wrong bit was rejected every time.
- An incomplete marker is always caught from 0.86 of its size up, with little blur. With more blur it can end
  as `no_complete_marker`. It was never accepted.

A report's diagnostics hold the measured values:

- for the best candidates: `whole_pattern_mae`, `outline_min_mean`, `marker_scale`, `minimum_tag_contrast`,
  `minimum_tag_bright`, `minimum_bit_margin`, `decoded_corner_ids` and `failed_checks`
- for the whole read: `minimum_fragment_margin` and `positional_fragment_count`
- for information only: `maximum_tag_mae` and `maximum_bit_mae`

The tests are `tests/test_observer_scene.py`, `tests/test_observer_scene_seed.py`,
`tests/test_hud_marker_observer.py`, `tests/test_hud_contract.py` and `tests/test_hud_prediction.py`. How each
limit was derived, with the tables of the made-up pictures, is in the
[history](../history/hud-observation-2026-12-24.md).

<details>
<summary>Earlier sections</summary>

- <a id="5-environment-differences-against-the-e83-attempts"></a>[Environment differences against the E83 attempts](../evidence/e089.md)

</details>
