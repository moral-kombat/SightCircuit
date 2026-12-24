# SightCircuit session guide

Object recognition for Steam Frame. Start with [docs/README.md](docs/README.md),
[docs/status.md](docs/status.md) (what works, with evidence) and
[current work](docs/live-capture.md#current-work-order).

- **On the headset**, follow [docs/on-device.md](docs/on-device.md). Camera runs and displayed steps
  need the owner's click in the Frame manager's session. A cloud session never starts one.
- **Keep apart** what was checked in the cloud, what CI ran and what was reported from the headset.
- **Results** go into `docs/evidence/`. Then regenerate the status page; never edit generated text by
  hand.
- **Never activate capture layers or restart SteamVR from a cloud session.** That track is paused.

## Layout

- `sightcircuit/`: the library. See [the pipeline](docs/reference/pipeline.md#python-package-and-pipeline).
- `scripts/`: commands only, run from the checkout without installation. An active command has its body
  in `sightcircuit/commands/`, a thin `scripts/<name>.py` and a `sightcircuit-<name>` entry point. Shared
  code goes into `sightcircuit/`. No active script imports another (`tests/test_scripts_boundary.py`).
- The [paused capture-provider scripts](docs/reference/capture-provider.md#paused-capture-provider-track)
  stay where they are. Leave them alone.
- `tools/`, `patches/`: native code for the overlay bridge, the camera helper, the presence watcher and
  the paused provider.
- `evaluation/seed.json`: the public test pictures. Private pictures from the headset go into the
  ignored `evaluation/local/`.

## Cloud environment setup

Use Python 3.12 or 3.14, the [tested versions](docs/development.md#prerequisites).
If `python3` is another version, name the interpreter:

```bash
sudo apt-get install -y --no-install-recommends libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
SIGHTCIRCUIT_PYTHON=python3.12 bash scripts/setup_window.sh   # .venv-replay: replay, Qt, OpenCV, ONNX Runtime
bash scripts/setup.sh                                        # .venv: smoke check (needs uv)
bash scripts/build_overlay_bridge.sh && bash scripts/build_shm_reader.sh
bash scripts/build_capture_supervisor.sh && bash scripts/build_capture_gpu_check.sh
bash scripts/build_camera_helper.sh --fake   # the camera helper with a fake camera; after the line above
bash scripts/build_presence_watcher.sh       # the presence stop's watcher; tested against a fake OpenVR runtime
```

Qt needs the apt libraries even offscreen. Pictures and models download from
`raw.githubusercontent.com` and GitHub releases with pinned SHA-256 checksums. Capture-fixture tests
skip unless `scripts/build_capture_reference.sh --<mode>-fixes` has been run; CI builds all of them.

## Checks before pushing

[Development](docs/development.md#run-the-development-checks) owns this list.

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch --expect evaluation/seed-expected.json   # first: fetches pictures the tests need
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest discover -s tests                        # about half an hour
uvx ruff@0.14.2 check .
git ls-files -z '*.sh' | xargs -0 -n1 bash -c 'bash -n "$1" || { echo "bash -n failed: $1" >&2; exit 255; }' check-shell-syntax
python3 scripts/hud_contract_header.py --check
python3 scripts/camera_contract_header.py --check
.venv/bin/python scripts/smoke_check.py
python3 scripts/check_docs.py
python3 scripts/generate_status.py --check
git diff --check
```

CI runs `check-jobs.yml` on x86_64 (`checks.yml`) for pull requests and pushes to main, and on ARM64
(`arm64.yml`) for pushes to main and on demand. Its optional pacing run measures the CI machine, not
the headset. A change only to pages on the list in `docs.yml` runs that workflow alone. Any other page
runs the full suite.

## Documentation navigation

- [Current work](docs/live-capture.md) alone says what comes next and which gates are open.
  [Scope](docs/poc-scope.md) holds accepted decisions.
- The [task guides](docs/README.md#use-steam-frame) hold the procedures for the headset.
- A pull request updates its own item in the work order as it will read once merged. What is learned
  after the merge goes into the [completion notes](docs/history/work-order-completions.md).
- Old reviews and handoffs explain earlier decisions. They assign no work and no evidence numbers. The
  coordinator gives out evidence numbers.
- Read [who owns what](docs/documentation-plan.md) before you move or add text. Write what is true now;
  replace a sentence instead of adding one.
