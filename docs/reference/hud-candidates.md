# HUD mapping candidate records

**Mirror route, ended on 16 November 2026. No candidate record from the headset exists, and none is
planned.**

A candidate record is a JSON file. It says where the panel appeared in a picture of the SteamVR mirror, and
under which conditions. **A valid record is still unqualified: it allows nothing on the headset.**
[HUD qualification](../hud-qualification.md) explains what a record can never prove.

Two things still use the format: the tests, and `live_pipeline --synthetic-hud`, which makes up a record
and checks every result against it. The camera display has no mapping and reads no record. The code is
`sightcircuit/hud/qualification.py` and `sightcircuit/hud/candidate.py`. It stays until the mirror route's
code is [retired](../live-capture.md#held-and-later).

## Offline candidate records

| Field | What it holds |
| --- | --- |
| `schema_version`, `mapping_id` | Version 1 or 2, and the record's name |
| `status`, `mapping_qualified` | Exactly `observed_unqualified` and `false`. Any other claim is refused: `hud_mapping_cannot_claim_qualification` |
| `context` | `source_id`, the five [session tokens](hud-session.md#the-five-tokens) and the fields of the next three rows |
| `context.native_format` | Width, height, fourcc, stride, buffer bytes and minimum buffer bytes, as acquired, with padding. [Version 2](#record-versions) adds `metadata` |
| `context.crop_xyxy`, `context.orientation_degrees`, `context.capture_layout` | Crop, rotation, and how the eyes lie in the picture (`mono`, `stereo_sbs`, `stereo_tb`). Declared; the picture's size does not prove them |
| `context.hud_config_sha256` | Digest of all fixed panel settings, such as place, size and opacity |
| `observed_ns`, `expires_ns` | When the record begins and ends, at most 300 seconds apart, on the clock it names |
| `operating_limits` | `yaw_degrees`, `pitch_degrees`, `roll_degrees` (0 to 180), `angular_speed_degrees_s` (0 to 360) and `display_mode` (`passthrough_only` or `dashboard_only`) |
| `copies` | One to four, with at least one in each eye of the layout (`hud_missing_declared_eye`). Each has `copy_id`, `declared_eye`, `rect_native`, `margin_px` and three errors: `maximum_drift_px`, `localization_error_px`, `filter_support_px` |
| `evidence` | One to twelve entries, each with `role`, `artifact_id`, `sha256` and `kind` |
| `unknowns` | Optional: each unknown term with its reason |

**An unknown value is null, and `unknowns` names it with its reason. It is never 0.** A null without an
entry is refused. So is an entry whose field has a value.

- These terms may be unknown: `eye_composition`, `unseen_or_occluded_copies`, `capture_freshness`,
  `motion_displacement_bound`, `maximum_drift_px`, `localization_error_px`, `filter_support_px`,
  `operating_limits`. An unknown error is null in every copy. Unknown limits are all five null.
- The roles of evidence are `observer`, `composition`, `copy_coverage`, `motion_margin` and
  `physical_expiry`. The kinds are `synthetic_fixture`, `device_report`, `runtime_query` and
  `wearer_report`. A digest says which file is meant. It does not say that the file is right.
- The margin follows the [one margin rule](hud-runtime.md#one-margin-rule). An unknown error adds nothing to
  it. The report then lists the term under `unknown_error_terms`, and the margin counts as unproven.
- The masked area may cover at most a quarter of an eye (`hud_blind_region_budget_exceeded`).
- A record is at most 128 KiB (`hud_input_record_budget_exceeded`) and nests at most 32 levels deep
  (`hud_input_json_nesting_exceeded`).

In the library, `MappingCandidate.from_mapping()` checks a record. `check_context(current, now_ns)` refuses
it when the situation has changed (`hud_mapping_context_changed`) or its time is over
(`hud_mapping_expired_or_clock_changed`).

`MappingCandidate.calibration()` turns a record into the form that masks use. The result is never valid, so
`HudMask` refuses it. Three cases cannot be expressed at all: a crop (`hud_runtime_crop_unsupported`), a
rotation (`hud_runtime_orientation_unsupported`) and two copies in one eye
(`hud_runtime_multiple_copies_per_eye_unsupported`).

### Record versions

Both versions are read. New records are version 2. Any other number is refused with a name that does not say
so: `hud_mapping_cannot_claim_qualification`.

- **Version 1** has the six format fields only. The mirror reports more values than that, so a version 1
  record never matches a real mirror picture.
- **Version 2** keeps those values in `metadata`. For the mirror they are `field`, `colorspace_code`,
  `format_flags`, `ycbcr_encoding_code`, `quantization_code` and `transfer_function_code`. It is empty when
  the source reports none. It holds at most 16 entries, with names of up to 64 characters. A value is a
  whole number, or text of up to 96 characters.
- In a record these values stand inside `metadata` only. Beside the six fields they are refused, and so is
  `metadata` in a version 1 record: `hud_native_format_fields_invalid`.
- A current context may give the format in three ways: as the source reports it, as six fields, or as
  version 2. Every value must then agree.

The report of a check names the version as `record_schema_version`.

## Check a record

```bash
python3 scripts/hud_validation_report.py --check-candidate /tmp/candidate.json \
  --current-context /tmp/current-context.json --now-ns 123456789
```

The command opens no device and starts nothing. The paths are examples. The time must come from the clock
that the record names.

| Exit code, status | Meaning |
| --- | --- |
| `2`, `candidate_valid_unqualified` | **The good result.** The record is valid, and unqualified as always |
| `1`, `rejected` | Refused. `reason` says why |

There is no exit 0. A wrong option also ends with exit 2, but prints no report. The current context needs
all eleven fields of `context`, the session tokens among them. Both files must be ordinary files
(`hud_regular_record_file_required`).

Synthetic runs check each result against such a record with `ValidationLedger`: its identity, its times, and
that no box touches the mask or crosses an eye. It keeps counts only, and sees neither a real hide nor a head
movement. [HUD runtime](hud-runtime.md#counts-of-a-synthetic-run) has the details.

<a id="observer-report-to-candidate-2026-11-01"></a>

## Observer report to candidate

This turns a saved report of the marker observer into a record. **No report of a real run can be turned into
one:** its tracking tokens would be unknown, and the observer's headset runs are
[retired](../guides/hud-checkpoint.md). The tests do it with synthetic reports.

```bash
python3 scripts/hud_validation_report.py --from-observer /tmp/observer-report.json \
  --declared-context /tmp/declared-context.json --lifetime-seconds 60 \
  --candidate-output /tmp/candidate.json
python3 scripts/hud_validation_report.py --check-candidate /tmp/candidate.json \
  --current-context /tmp/current-context.json --now-ns 123456789
```

**What goes in:**

- **A clean report:** `observed_unqualified` with exit 2, closed cleanly, at least three samples without a
  gap, and session tokens recorded. Anything else is refused with a named reason and exit 1, and no file is
  written.
- **The declared context:** a file with exactly six fields, `source_id`, `native_format`, `crop_xyxy`,
  `orientation_degrees`, `capture_layout` and `hud_config_sha256`. Its format must equal the observed one,
  `metadata` included (`hud_observer_format_context_mismatch`). The digest must be the current one
  (`hud_config_changed`).
- **No session token in that file.** Tokens come from the report only, and
  [session identity](hud-session.md#observed-session-tokens-for-the-candidate) lists their refusals.
- **The lifetime:** 1 to 300 seconds (`hud_candidate_lifetime_invalid`). It must end after the last sample
  (`hud_candidate_lifetime_shorter_than_observation`).

`--candidate-output` is optional. It makes a new file and never replaces one.

**What comes out:** a version 2 record, at best `candidate_valid_unqualified` with exit 2.

- Its time begins at the last sample. It ends the chosen number of seconds after the **first** sample. Both
  are read times, not exposure times.
- The observer's area includes the margin; `rect_native` does not. Both must agree with the samples.
- `declared_eye` says in which eye's part of the picture the copy lies. That is a position, not proof of the
  eye. A copy that is not inside exactly one part is refused (`hud_observer_copy_outside_declared_eye`).
- There is one evidence entry, with the role `observer`. Its kind is `synthetic_fixture` for a validation or
  synthetic run, otherwise `device_report`. The other four roles stay missing.

Seven terms stay unknown in every such record:

| Unknown term | Why |
| --- | --- |
| `eye_composition` | The observer cannot tell which eye it sees |
| `unseen_or_occluded_copies` | A few samples cannot rule out a hidden, clipped or unrecognised copy |
| `capture_freshness` | A changed picture before the marker does not prove a live mirror or camera |
| `motion_displacement_bound` | Movement sampled five times a second does not limit the movement in between |
| `localization_error_px` | The error of the corner positions was not measured |
| `filter_support_px` | The blur of the compositor and the picture filter was not measured |
| `operating_limits` | Head position, turning speed and display mode were neither measured nor watched |

With any unknown error, a mapping could not have qualified under the
[G4 method](../hud-qualification.md#proposed-g4-method).
