# Development setup

Set up a Linux checkout, run the smoke check, then run the checks before you push. You need no
headset for any of it. For work on the headset, see [device access](on-device.md).

## Prerequisites

- **Linux with a recent glibc**, for the pinned Qt: 2.34 or newer on x86_64 (Ubuntu 22.04 and later),
  2.39 or newer on ARM64 (Ubuntu 24.04 and later). `ldd --version` shows yours. CI runs the test suite on
  both, and the smoke check on x86_64 only.
- **Python 3.12 or 3.14.** These are the tested versions. The scripts refuse any other, 3.13
  included. On Debian and Ubuntu the `venv` module is a package of its own: `sudo apt-get install -y
  python3-venv`, or `python3.12-venv` for a second interpreter.
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)**, for `.venv`, the environment of the
  smoke check.
- **A C++17 compiler** (`g++`), for the native programs.
- **The libraries Qt needs**, even when it draws offscreen. On Debian or Ubuntu:

  ```bash
  sudo apt-get install -y --no-install-recommends libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
  ```

  To see a window on your own desktop you may need
  [a few more](guides/replay.md#if-the-window-does-not-open).

The `apt-get` commands are for a development machine. Never loosen SteamOS's system protections to use
them on the headset.

The first setup downloads pinned packages and files from PyPI, GitHub releases and
`raw.githubusercontent.com`. No API key is needed. The download of a model or a picture is tried four
times if it times out or meets a temporary server error. A file with a wrong checksum is refused: look
into it, and never change the expected value to make it pass.

## Install and run

```bash
bash scripts/setup.sh
.venv/bin/python scripts/smoke_check.py
```

A pass prints `"status": "passed"` and writes `artifacts/smoke/readiness.json`. It means that a
generated video was read, both detectors ran on the CPU, and the result was drawn offscreen. It opens
no camera and does not start SteamVR.

## Choose an environment

| Folder | Made by | For |
| --- | --- | --- |
| `.venv` | `bash scripts/setup.sh` | The smoke check |
| `.venv-replay` | `bash scripts/setup_window.sh` | Replay with labels, the detectors and the full test suite |
| `.venv-replay` | `bash scripts/setup_replay.sh` | Reading video only |

- `setup_window.sh` runs `setup_replay.sh` first, so you need only one of the two.
- `SIGHTCIRCUIT_PYTHON=python3.12` (or a path) picks the interpreter. Without it, the replay scripts
  use `python3` and `setup.sh` uses 3.12.
- If `.venv-replay` is broken or was built with another Python version, setup stops and keeps it.
  Move it out of the checkout and run setup again. Do the same if setup says "No module named pip":
  the first try had no `venv` module. For `.venv`, remove it and run setup again.
- Never copy an environment to another machine or to the headset.

## Run the development checks

This is the one list of builds and checks. `CLAUDE.md` and `AGENTS.md` repeat it for agent sessions and
hold the same text. Change all three together: no check compares them.

Build once, and again after a change in `requirements-*` or `tools/`. Keep this order:

```bash
SIGHTCIRCUIT_PYTHON=python3.12 bash scripts/setup_window.sh   # .venv-replay: video, Qt, OpenCV, ONNX Runtime
bash scripts/setup.sh                                         # .venv: the smoke check (needs uv)
bash scripts/build_overlay_bridge.sh
bash scripts/build_shm_reader.sh
bash scripts/build_capture_supervisor.sh
bash scripts/build_capture_gpu_check.sh                       # leaves the Vulkan headers for the next line
bash scripts/build_camera_helper.sh --fake                    # the camera helper with a fake camera
bash scripts/build_presence_watcher.sh                        # notices that the headset came off
```

The shared-memory reader and the two capture programs belong to the paused track. Tests still run them.

Then, before each push:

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

| Check | What a pass shows |
| --- | --- |
| Seed run | The detectors still find the pinned objects in the public pictures. Without its downloads some tests skip or fail |
| Test suite | The code behaves as tested, with stand-ins for the camera and SteamVR |
| `ruff`, `bash -n` | Python style and shell syntax |
| The two header checks | The C++ headers still match the Python contracts. If one fails, run the same script with `--write`, rebuild the bridge or the camera helper, and commit the header |
| Smoke check | `.venv` works |
| `check_docs.py`, `generate_status.py --check` | Links and old addresses work; the generated pages are up to date |

**A pass with skipped tests is not the same as CI's pass.** The last line of the test output gives
only their number. Add `-v` to see each one with its reason, usually a missing build or package.
CI also builds the [paused provider's test programs](reference/capture-provider.md) and installs a
software Vulkan driver (`mesa-vulkan-drivers`), which the camera helper's GPU tests and the
bridge's Vulkan pictures need. It fails if one of its named suites skips. CI runs Python 3.12
only. [What each check covers](reference/development-checks.md) has the details.

**Documentation only?** Run `check_docs.py`, `generate_status.py --check` and the tests that read the
pages you changed. See [checking a documentation change](documentation-plan.md#verification-and-continuing-maintenance).

**A command in a guide?** Run the tests that read that page;
[this table](documentation-plan.md#verification-and-continuing-maintenance) names them. For the camera
HUD guide, about 12 minutes:

```bash
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python scripts/run_tests_no_skips.py \
  tests/test_camera_hud_command.py tests/test_app_window.py tests/test_display_window.py \
  tests/test_paired_window.py tests/test_synthetic_picture.py tests/test_synthetic_targets.py
```

None of these checks touches a headset.

## Where things live

| Path | What it holds |
| --- | --- |
| `sightcircuit/` | The library. The [pipeline reference](reference/pipeline.md#python-package-and-pipeline) lists its modules |
| `sightcircuit/commands/` | The bodies of the active commands ([list](reference/pipeline.md#commands)) |
| `scripts/` | The files you run. For an active command, `scripts/<name>.py` is a thin wrapper that works without installation |
| `tools/` | The native programs: overlay bridge, camera helper, presence watcher, capture provider |
| `tests/` | The test suite. In CI a module may take 30 seconds, or its own limit in `tests/time_budget.json` |
| `evaluation/` | The list of public test pictures and their pinned results. Private pictures go into `evaluation/local/` |
| `docs/` | Documentation. `docs/evidence/` and `docs/history/` are records |

Git ignores `evaluation/local/`, `artifacts/`, `.cache/`, `.venv/`, `.venv-replay/`, `recordings/`,
`calibration/` and `models/`. Never commit what is in them.

Tests enforce two rules: no active script imports another, and the library never imports `scripts/`.

### Paused or retired: leave these alone

- the capture-provider track: the
  [scripts the reference lists](reference/capture-provider.md#paused-capture-provider-track),
  `tools/capture_*` except `capture_gpu_check.cpp`, and `patches/mrhand/`;
- the SteamVR mirror as a live input, now a diagnostic;
- the headset output of the replay, the marker tools and the fallback measurement. The commands
  refuse it by name.

<a id="commands-and-entry-points-2026-11-07"></a>

## Commands and entry points

An editable install gives each active command a name of its own, with hyphens. For example:

```bash
.venv-replay/bin/pip install --no-deps -e .
.venv-replay/bin/sightcircuit-evaluate-detectors --help
```

Use an editable install only. A plain install has no `docs/` or `evaluation/` beside the package, and
some commands read them. The paused provider's scripts have no such name.

<a id="hashed-locks-2026-11-07"></a>

## Change a pinned package

`requirements-<set>.txt` (replay, window, dev) are the pins people edit. `requirements-<set>.lock` is
what setup installs, with a hash for every file.

1. Edit the `.txt` files. Every package stands twice: in `requirements-dev.txt` for `.venv`, and in
   `requirements-replay.txt` or `requirements-window.txt` for `.venv-replay`. Change both.
2. Run `bash scripts/compile_locks.sh`. It needs uv 0.12.23; set `SIGHTCIRCUIT_UV` to that binary if
   yours is another version.
3. Commit the `.txt` files and every lock that changed, then run setup and the checks again.

A test fails if a lock and its `.txt` file disagree. No test compares the two environments.

<a id="python-314-on-the-frame-2026-11-07"></a>

## Python 3.14 on the Frame

SteamOS on the headset has only Python 3.14. Two packages have another version there, because NumPy
2.2.6 has no build for 3.14: NumPy 2.3.2 and OpenCV 4.13.0.90, in place of 2.2.6 and 4.12.0.88. The
rest is the same. The headset's environment was built with them on 7 November 2026
([E87](evidence/e087.md)).

## Find the next guide

| Topic | Page |
| --- | --- |
| Replay a recording | [Guide](guides/replay.md), [reference](reference/replay.md) |
| Library, commands and timing numbers | [Pipeline](reference/pipeline.md) |
| Compare detectors | [Detector evaluation](reference/detector-evaluation.md) |
| Build the real camera helper | [Camera helper](reference/camera-helper-build.md#build) |
| Change the display or its bridge | [HUD development](reference/hud-development.md) |
| The SteamVR mirror | [Mirror](reference/mirror.md) |
| Record a result | [Evidence](evidence/README.md#maintaining-evidence) |
| The paused provider | [Capture provider](reference/capture-provider.md) |

## Earlier section links

<details>
<summary>Older links to this page lead here</summary>

- <a id="python-package-and-pipeline"></a>[Python package and pipeline](reference/pipeline.md#python-package-and-pipeline)
- <a id="latency-statistics"></a>[Latency statistics](reference/pipeline.md#latency-statistics)
- <a id="run-context-sensor-sidecar"></a>[Run-context sensor sidecar](reference/pipeline.md#run-context-sensor-sidecar)
- <a id="offline-foundation-for-the-minimum-live-poc"></a>[Offline foundation for the minimum live POC](reference/pipeline.md#offline-foundation-for-the-minimum-live-poc)
- <a id="detector-evaluation"></a>[Detector evaluation](reference/detector-evaluation.md#detector-evaluation)
- <a id="pinned-seed-counts"></a>[Pinned seed counts](reference/detector-evaluation.md#pinned-seed-counts)
- <a id="tests-that-need-downloaded-assets"></a>[Tests that need downloaded assets](reference/detector-evaluation.md#tests-that-need-downloaded-assets)
- <a id="what-validation-demonstrates"></a>[What validation demonstrates](reference/development-checks.md#what-validation-demonstrates)
- <a id="window-rendering-and-hardware"></a>[Window rendering and hardware](reference/development-checks.md#window-rendering-and-hardware)
- <a id="continuous-integration"></a>[Continuous integration](reference/development-checks.md#continuous-integration)
- <a id="generated-evidence-summaries"></a>[Generated evidence summaries](reference/development-checks.md#generated-evidence-summaries)
- <a id="recorded-mp4-inspection"></a>[Recorded MP4 inspection](reference/replay.md#recorded-mp4-inspection)
- <a id="file-decoding-environment"></a>[File-decoding environment](reference/replay.md#file-decoding-environment)
- <a id="annotated-replay-window"></a>[Annotated replay window](reference/replay.md#annotated-replay-window)
- <a id="existing-steamvr-mirror-diagnostic"></a>[Existing SteamVR mirror diagnostic](reference/mirror.md#existing-steamvr-mirror-diagnostic)
- <a id="bounded-mirror-recognition"></a>[Bounded mirror recognition](reference/mirror.md#bounded-mirror-recognition)
- <a id="isolated-luma-reader-and-synthetic-producer"></a>[Isolated luma reader and synthetic producer](reference/shared-memory.md#isolated-luma-reader-and-synthetic-producer)
- <a id="paused-capture-provider-track"></a>[Paused capture-provider track](reference/capture-provider.md#paused-capture-provider-track)
- <a id="dedicated-capture-build-prerequisites"></a>[Dedicated capture build prerequisites](reference/capture-provider.md#dedicated-capture-build-prerequisites)
- <a id="compile-the-unmodified-capture-reference"></a>[Compile the unmodified capture reference](reference/capture-provider.md#compile-the-unmodified-capture-reference)
- <a id="build-and-test-descriptor-transport-changes"></a>[Build and test descriptor transport changes](reference/capture-provider.md#build-and-test-descriptor-transport-changes)
- <a id="build-and-test-owned-publication"></a>[Build and test owned publication](reference/capture-provider.md#build-and-test-owned-publication)
- <a id="build-and-test-the-gpu-capability-query"></a>[Build and test the GPU capability query](reference/capture-provider.md#build-and-test-the-gpu-capability-query)
- <a id="build-and-test-image-import-ownership"></a>[Build and test image import ownership](reference/capture-provider.md#build-and-test-image-import-ownership)
- <a id="build-and-test-gpu-resource-ownership"></a>[Build and test GPU resource ownership](reference/capture-provider.md#build-and-test-gpu-resource-ownership)
- <a id="capture-watchdog-provider-lifecycle-and-restoration-preparation"></a>[Capture watchdog, provider lifecycle and restoration preparation](reference/capture-provider.md#capture-watchdog-provider-lifecycle-and-restoration-preparation)
- <a id="worker-containment-and-publication-recovery"></a>[Worker containment and publication recovery](reference/capture-provider.md#worker-containment-and-publication-recovery)
- <a id="provider-protocol-and-layer-ownership"></a>[Provider protocol and layer ownership](reference/capture-provider.md#provider-protocol-and-layer-ownership)
- <a id="inactive-configuration-bundle"></a>[Inactive configuration bundle](reference/capture-provider.md#inactive-configuration-bundle)
- <a id="metadata-only-provider-inspection"></a>[Metadata-only provider inspection](reference/capture-provider.md#metadata-only-provider-inspection)
- <a id="controlled-metadata-layer-trial-and-recovery"></a>[Controlled metadata-layer trial and recovery](reference/capture-provider.md#controlled-metadata-layer-trial-and-recovery)
- <a id="service-only-recovery-rehearsal"></a>[Service-only recovery rehearsal](reference/capture-provider.md#service-only-recovery-rehearsal)
- <a id="platform-managed-session-rehearsal"></a>[Platform-managed session rehearsal](reference/capture-provider.md#platform-managed-session-rehearsal)
- <a id="metadata-trial-across-platform-sessions"></a>[Metadata trial across platform sessions](reference/capture-provider.md#metadata-trial-across-platform-sessions)
- <a id="edge-hud-offline-test-plan"></a>[Edge HUD offline test plan](reference/hud-development.md#edge-hud-offline-test-plan)
- <a id="checkpoint-artifact-manifest"></a>[Checkpoint artifact manifest](reference/hud-development.md#checkpoint-artifact-manifest)
- <a id="observer-report-to-mapping-candidate"></a>[Observer report to mapping candidate](reference/hud-development.md#observer-report-to-mapping-candidate)
- <a id="observer-scene-precondition-statistics"></a>[Observer scene precondition statistics](reference/hud-development.md#observer-scene-precondition-statistics)
- <a id="synthetic-hud-validation-counts"></a>[Synthetic HUD validation counts](reference/hud-development.md#synthetic-hud-validation-counts)
- <a id="hud-mask-fill-evaluation"></a>[HUD mask fill evaluation](reference/hud-development.md#hud-mask-fill-evaluation)
- <a id="native-vr-panel-build-and-validation"></a>[Native VR panel build and validation](reference/hud-development.md#native-vr-panel-build-and-validation)
- <a id="generated-hud-contract-header"></a>[Generated HUD contract header](reference/hud-development.md#generated-hud-contract-header)
- <a id="generated-camera-export-header"></a>[Generated camera export header](reference/camera-helper-build.md#if-you-change-the-helper)
- <a id="camera-helper-build-lane-s-2026-11-09"></a>[Camera helper build](reference/camera-helper-build.md#build)
- <a id="presence-watcher-build-2026-11-20"></a>[Presence watcher build](guides/camera-recognize.md#the-presence-stop---presence-watcher)

</details>
