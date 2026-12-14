# Contributing

Start with the [documentation index](docs/README.md),
[current status](docs/status.md) and [architecture](docs/architecture.md).
The [development guide](docs/development.md) owns prerequisites and setup/build instructions;
[on-device procedures](docs/on-device.md) apply to the headset.

## Development checks

Follow the [Linux prerequisites](docs/development.md#prerequisites), then run
the smoke check from the existing checkout:

```bash
bash scripts/setup.sh
.venv/bin/python scripts/smoke_check.py
```

The smoke check exercises decoding, CPU inference and offscreen rendering using
generated sample video. Before a pull request, run the
[full development checks](docs/development.md#run-the-development-checks); that
list covers the replay environment, native builds, the unittest suite, ruff,
shell syntax, the detector seed pin and the generated-document checks.
These tests run without a camera or SteamVR. Native transport tests use the
bridge's validation-only mode; they do not validate headset rendering.
Add behavioral tests with new application components and keep claims about
passing checks tied to what actually executed.

## Changes and pull requests

- Keep capture, preprocessing, inference and display components separate. A
  file/replay input should remain useful without camera hardware. Add reusable
  code to the `sightcircuit/` package (a new input is a `FrameSource`, a new
  output a `Sink`, a new model a `Detector`); keep `scripts/` for commands.
- Preserve timestamps, timebase provenance, image layout and calibration
  information when adding a camera backend.
- Distinguish official API contracts, community observations and measurements
  from your own hardware. Include source links for research updates.
- For device changes, report SteamOS/SteamVR versions, camera model, frame format,
  validation performed and unresolved timing/compatibility issues. Do not infer
  live capture from a successful handle acquisition or an available device node.
- Keep raw recordings, personal calibration, credentials, downloaded weights and
  generated outputs out of commits. The repository ignores dedicated local
  `recordings/`, `calibration/`, `models/`, `.cache/` and `artifacts/` directories.
- Keep dependency changes explicit in `requirements-dev.txt`,
  `requirements-replay.txt` and `requirements-window.txt` as appropriate.
  Preserve download verification and include fixture provenance when changing
  sample assets.

Describe the resulting behavior and relevant checks in a pull request. Separate
cloud smoke results from actual camera/headset results. Include source changes
and small reproducible fixtures where appropriate; link large external assets
with checksums instead of committing generated environments or model binaries.

## Documentation maintenance

Update the document that owns the topic in the same change as its implementation.
The [ownership table and writing rules](docs/documentation-plan.md) identify that
home. Keep procedures in task guides, contracts in references, and dated accounts
in history. [Current work and acceptance](docs/live-capture.md) is the only current
work order; [scope](docs/poc-scope.md) records accepted decisions.

Full validation evidence belongs in a [per-entry record](docs/evidence/README.md).
Include execution date, platform/runtime, revision, procedure, result, and limits;
mark unavailable fields unknown. The coordinator allocates IDs after checking
pending records, adds the entry to the evidence index, and updates reviewed
capabilities in `docs/status-data.json`. Check the current index and pending
allocations before choosing an ID; old handoffs are not authority to reuse one.

Regenerate the status page, architecture summary, and evidence catalog, then
validate them with the
[documentation checks](docs/documentation-plan.md#verification-and-continuing-maintenance).

Keep cloud checks, CI, device reports, and upstream claims distinct. Updating a
document or a review date supplies no new headset evidence. Preserve historical
paths, heading anchors, source pins, and unknown fields. When moving a procedure,
leave a forwarding section and update its command-contract tests to read the
canonical location; do not remove their assertions. The offline link checker
also protects the original anchors recorded in `docs/legacy-anchors.json`.

Verify commands against their parsers and source. Do not advertise planned tools
as runnable, or run a headset experiment merely to validate documentation. Keep
operating restrictions beside the affected command. Changes to HUD procedures
also require the existing checkpoint and observer tests described in the
[development guide](docs/development.md).

## License

Original contributions are under the repository's [MIT license](LICENSE).
Dependencies, models and sample data retain their upstream licenses; see
[THIRD_PARTY.md](THIRD_PARTY.md).
