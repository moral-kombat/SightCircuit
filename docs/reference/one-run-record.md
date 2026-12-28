# The one-run record

To write or use a record, follow the [guide](../guides/camera-hud.md#the-frame-managers-staging-and-the-record). This
page explains what is in it and how it is checked. The run it lets through is explained on the [camera HUD
page](camera-hud.md).

A one-run record is a small JSON file that ties one displayed run to one approval by the owner. The code calls it a scope
record. `camera_hud` is the only command that uses one.

**A record is not an approval, and it opens no gate.** The owner's click in the Frame manager's session is the
authority, or, in [the app from its icon](../guides/camera-hud.md#the-app-from-its-icon), their press on Start. Every
gate claim in the report stays false during a run under a record.

**It guards against mistakes, not against intent.** Nothing is signed. Anyone who can run commands or edit files on the
headset can write a record, forge one or delete the ledger.

## The fields

| Field | Value |
| --- | --- |
| `report_kind`, `schema_version` | `one_run_scope_record`, 2. Another version is refused |
| `step` | `L-D2`, `L-D3`, `L-D4`, `L-D5`, `B4` or `LIVE` |
| `source` | Follows from the step: `synthetic` or `arcturus_camera_left` |
| `runner` | `camera_hud`, the only one allowed. The caller states its own name, so this does not identify the program |
| `hud_config_id`, `hud_config_sha256` | The layout, and the digest of its fields as this checkout computes it |
| `region` | Camera steps: four fractions of the camera frame, each side at least 0.05. The whole frame is `[0.0, 0.0, 1.0, 1.0]`. Otherwise null |
| `rotation` | Camera steps: 0, 90, 180 or 270. Otherwise null |
| `alignment` | Camera steps on the panel: `scale_x`, `scale_y` (0.25 to 4), `offset_x`, `offset_y` (-1 to 1), `turn` (0, 90, 180, 270). Otherwise null |
| `presence_watch` | true for every camera step, false for a synthetic one |
| `revision` | The checkout's full commit |
| `manifest_sha256` | The digest of the [checkpoint manifest](hud-development.md#checkpoint-artifact-manifest). It must have schema 4 and the group `camera_hud` |
| `run_id` | 32 random hexadecimal characters, used once |
| `created_utc`, `deadline_utc` | At most 240 minutes apart. The whole run must end before the deadline |
| `max_seconds` | The longest run it allows, at most the step's limit |
| `approval` | An identifier of the owner's approval, at most 64 characters, never free text. In a record that the app wrote it is `app-start-STAMP` |
| `statement` | A fixed sentence: the record opens no gate and is not an approval |

A record over 4,096 bytes, with a key twice or with any other field is refused (`scope_record_invalid`).

## The steps

| Step | Mode of `camera_hud` | Layout | Record allows | `--seconds` at most |
| --- | --- | --- | --- | --- |
| `L-D3` | `--synthetic-rows` | Strip | 120 s | 110 |
| `L-D3` | `--synthetic-boxes` | Panel | 120 s | 110 |
| `L-D2` | `--synthetic-picture` | Panel | 180 s | 170 |
| `B4` | `--synthetic-targets` | Panel | 120 s | 110 |
| `L-D4` | `--camera` | Strip or panel | 40 s | 40 |
| `L-D5` | `--camera` | Strip or panel | 100 s | 100 |
| `LIVE` | `--camera` | Strip or panel | 1,800 s | 1,800 |

- The commands of `LIVE` are in the [guide](../guides/camera-hud.md#run-it), those of the other steps on the
  [steps page](../guides/camera-hud-steps.md#what-each-step-does).
- A synthetic step asks its record for `--seconds` plus 10 s, for the start of the bridge.
- Every camera run needs a camera helper with exactly this checkout's contract, now camera export version 4. An
  [earlier one](camera-helper-build.md#earlier-contracts) is refused.
- **`--seconds` is never cut to fit.** A run that asks for more than its record's `max_seconds` is refused
  (`scope_duration_over_record`), and the record stays unspent.

## How a record is written

`scripts/stage_scope_record.py` writes it. The only other writer is `runtime/app_start.py`, for step `LIVE` alone, at a
[press on Start in the app from its icon](camera-hud-command.md#the-app-from-its-icon). The Frame manager runs the
script **on the headset, after an approval, and never from a cloud session.** The script has no `sightcircuit-…` name of
its own. The commands stand with [step `LIVE`](../guides/camera-hud.md#run-it) and with [each other
step](../guides/camera-hud-steps.md).

It takes the commit and the digests of manifest and layout from the checkout. The manifest must verify at that moment, so
a changed tree or another build is refused.

| Option | Meaning |
| --- | --- |
| `--step`, `--approval`, `--checkpoint-manifest`, `--layout` | Required. None has a default |
| `--valid-minutes` | Required, 1 to 240 |
| `--out` | Required: a new `.json` file, outside the checkout or in a folder git ignores |
| `--max-seconds` | At most the step's limit, which is the default |
| `--region`, `--rotation` | Camera steps only. Without them the record says the whole frame, unturned |
| `--alignment SX,SY,OX,OY,TURN` | Required for a camera step on the panel, refused elsewhere. Neutral is `1,1,0,0,0` |
| `--presence-watch required` | Required for a camera step, refused for a synthetic one |

When it refuses, it writes nothing, prints `Scope record not written: <name>` and exits 1:

- `scope_validity_not_longer_than_run`: `--valid-minutes` must be longer than the run may be. A full `LIVE` record needs
  more than 30 minutes.
- `scope_step_layout_mismatch`: B4 and L-D2 are never drawn on the strip.
- `scope_presence_watch_required`: `--presence-watch none` was given. `scope_presence_watch_invalid`: the option is
  missing.
- `scope_validity_invalid`, `scope_duration_over_bound`, `scope_approval_invalid`, `scope_record_path_invalid`,
  `scope_record_would_dirty_tree`, and the names of checks 1 and 6 below.

## How it is checked

A run holds a `RunScope`, here called the scope: the paths of the record and the manifest, and what the run is about
to do. `RunScope.permit(use, holder)` answers only `True` or `False`. The use is output to the headset or camera
frames to the display. The holder is the object that asks.

The first call makes seven checks in this order and stops at the first refusal. **Checks 1 to 6 spend nothing. Check 7
spends the record for good.**

| Check | What must hold | Refusals |
| --- | --- | --- |
| 1 | The request is well formed, and its parts belong together | `scope_runner_not_permitted`, `scope_source_not_permitted`, `scope_step_unknown`, `scope_step_source_mismatch`, `scope_duration_invalid`, `scope_geometry_mismatch`, `scope_region_invalid`, `scope_region_not_for_source`, `scope_alignment_invalid`, `scope_alignment_not_for_layout`, `scope_presence_watch_invalid`, `scope_presence_watch_required`, `scope_presence_watch_not_for_source` |
| 2 | The record is there and well formed | `scope_record_missing`, `scope_record_schema_unsupported`, `scope_record_invalid`, `scope_duration_over_bound`, and the names of check 1 for its own fields |
| 3 | The request equals the record, and its seconds are within it | `scope_step_mismatch`, `scope_source_mismatch`, `scope_layout_mismatch`, `scope_region_mismatch`, `scope_rotation_mismatch`, `scope_alignment_mismatch`, `scope_presence_watch_mismatch`, `scope_duration_over_record` |
| 4 | The record is current: created at most 60 s in the future, and the run ends before the deadline | `scope_record_from_the_future`, `scope_record_expired`, `scope_deadline_too_far`, `scope_run_would_pass_deadline` |
| 5 | The checkout has the record's commit | `scope_revision_mismatch` |
| 6 | The manifest is the record's, has the group and the layout, and verifies now | `scope_manifest_digest_mismatch`, `scope_manifest_schema_unsupported`, `scope_manifest_lacks_camera_group`, `scope_manifest_layout_mismatch`, `scope_manifest_not_verified` |
| 7 | The run id is unused. It is marked used now | `scope_run_id_used`, `scope_ledger_unavailable` |

An exception in any check is `scope_verification_failed`. A scope that was given back answers `scope_revoked`.

**In a report, read `command.refusal` first.** It names the cause: a name from this table, `site_preconditions_failed`, or
`scope_record_required` when there was no record. `reason` names only the site that refused:
`fixed_hud_output_not_approved`, `fixed_hud_layout_not_approved` or `camera_display_input_not_approved`. The guide says
[what to do](../guides/camera-hud.md#what-a-refusal-means).

`RunScope.check()` says what `permit` would refuse now. It spends, writes and grants nothing.

## Is the record spent?

The report says so: `scope_record.consumed`.

| What happened | Record |
| --- | --- |
| The headset window refused before it opened | Unspent |
| A permission site's own conditions failed, or `prime` did | Unspent |
| One of checks 1 to 6 refused | Unspent |
| Check 7 passed, whatever came after it. A presence watch that could not be armed is one case | Spent |
| At a terminal: the helper was built from another contract, or the presence watcher cannot run long enough | Spent |
| The ledger entry was made but could not be written (`scope_ledger_unavailable`) | Spent |

**To repeat a run whose record is spent takes a new record,** and a new approval unless the session's click already
allows the repeat. Trying again with an unspent one still [needs the owner's
word](../guides/camera-hud.md#try-again-with-an-unspent-record).

A granted use belongs to the first object that asked, and to no other. When it asks again, nothing more is spent. The
scope then checks that it was not given back, that the program still has the manifest's digest, and that the remaining
seconds end before the deadline. If they do not, the refusal is `scope_run_would_pass_deadline`, with the record
spent.

A run that is refused, or fails before its bridge has started, gives its scope back (`ObservedFrameClient.withdraw`). Once
the bridge has started, `withdraw` does nothing.

## The two permission sites

The code asks for permission at two places. Each has conditions of its own. All of them are checked before the record is
spent, because the stage adds the camera site's to `client.prerequisites`, which the output site asks.

- **Output to the headset** (`fixed_hud_output_permitted`, gate `LIVE_HUD_OUTPUT`):
  - an `ObservedFrameClient` for real output, with a `RunScope`, the scope's layout and a time limit within its seconds;
  - the checkout's own bridge, `artifacts/overlay-bridge/sightcircuit-overlay-bridge`.
- **Camera frames to the display** (`camera_display_input_permitted`, gate `LIVE_CAMERA_INPUT`):
  - a `CameraHelperSource` on the left camera, with the checkout's own
    `artifacts/camera-helper/sightcircuit-camera-helper`;
  - the pinned presence watcher, a stage with `seconds`, and helper limits within the scope's seconds;
  - the same layout, region, rotation, alignment and presence watch in scope and stage.

A copy of a program is refused. A link to the checkout's own file is accepted. The checks themselves start only read-only
`git` queries, and `pacman -Q` where the package database cannot be read.

## The ledger

Each spent record has a file `artifacts/scope-ledger/<run_id>.json` with `run_id`, `step`, `consumed_utc` and
`process_id`. Git ignores this folder, and in a fresh clone it is empty. If an entry is deleted, its record can be used
again until the deadline.
