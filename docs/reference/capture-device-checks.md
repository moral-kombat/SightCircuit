# Retained device checks for the paused capture track

**The track is paused. None of these checks is a step to run now, and this page approves nothing.** They
belong to the [paused capture provider](capture-provider.md). Today's work is in
[live capture](../live-capture.md).

The page is kept for whoever takes the track up again, or has to test one of its tools after a change.
Repeat a check only when its code or the headset's software has changed.

| Check | What it touches | On the headset so far |
| --- | --- | --- |
| [Prerequisites](#check-native-capture-prerequisites) | Reads file facts | Compiler and headers present ([E21](../evidence/e021.md)) |
| [Reference build](#build-the-capture-reference-without-activation) | Builds, then generated pictures | Passed ([E23](../evidence/e023.md)) |
| [Transport](#test-the-transport-adaptation-without-capture) | Local sockets | Passed ([E25](../evidence/e025.md)) |
| [Publication](#test-owned-publication-without-capture) | Temporary files | Passed ([E27](../evidence/e027.md)) |
| [Vulkan query](#query-vulkan-capture-capabilities) | **Loads Vulkan** and asks questions | Passed, view normal ([E30](../evidence/e030.md)) |
| [Image import](#test-import-ownership-without-capture) | A stand-in for Vulkan | Passed, without the two-plane case ([E31](../evidence/e031.md)) |
| [GPU resources](#test-gpu-resource-ownership-without-capture) | A stand-in for Vulkan | No result on record |
| [Supervisor and provider](#test-the-watchdog-and-provider-without-capture) | Generated files and local sockets | An older version passed ([E35](../evidence/e035.md)) |
| [Metadata inspection](#test-metadata-only-inspection-without-capture) | Generated clients | Passed ([E37](../evidence/e037.md)) |
| [Shared memory](#check-existing-luma-shared-memory) | **Reads a provider's file**, if one runs | Only with generated pictures ([E23](../evidence/e023.md)) |
| [Old OpenVR probe](#advanced-probe-only-for-a-deliberate-future-retest) | **Asks SteamVR for camera frames** | **The view went black**, no picture ([E3](../evidence/e003.md)) |

"Passed" is a report about the version of its day. A build, or a test with generated data, never proves
that the camera can be read.

## Before any check

- Use a [terminal on the headset](../on-device.md#confirm-where-commands-run), in the top folder of a
  clean, up-to-date checkout of your own. **Never run these commands in a checkout that was prepared for a
  session.**
- Every pull and every build on the headset needs the
  [owner's word](../live-capture.md#current-work-order).
- Two checks use the checkout's `.venv-replay`. If there is none,
  [build it](../development.md#choose-an-environment) first.
- A good test run has no failures and no skips. Share its summary and the JSON reports.

Every build with `build_capture_reference.sh`:

- needs Bash, Git, Python 3, a C++17 compiler and a `libvulkan.so.1` that it can link;
- fetches pinned source into the ignored `.cache/`, keeps the license notices, and refuses a cache that
  was changed;
- works on a disposable copy, and writes to its own folder below `artifacts/`, with a
  `build-report.json`;
- installs nothing, runs no upstream script, writes no manifest or enable marker, and loads nothing;
- leaves the capture programs without execute permission.

**Do not install the results, make them executable or run `ptgrab`.**

## Check native capture prerequisites

```bash
python3 scripts/device_check.py --capture-prerequisites
```

It reports the architecture and the system, the compiler's version, Vulkan's `pkg-config` data, and
which known headers, libraries and community capture files exist. It opens no picture and no socket,
starts neither Vulkan nor OpenVR, and changes nothing.

- A missing development file is a matter for the build. It says nothing about the camera.
- `libvulkan.so.1` alone does not prove that headers or linker files are installed. Links are not
  followed.
- **Do not unlock SteamOS or run the upstream installer to fill a gap.**

What a build needs is in the [provider page](capture-provider.md#dedicated-capture-build-prerequisites).

## Build the capture reference without activation

This shows only that the unmodified pinned source compiles and links on the headset. It gives no command
for live capture. The upstream code still needs the fixes in the
[capture review](../history/2026-11-07-capture-reference-review.md#findings-that-affect-our-implementation).

```bash
bash scripts/build_capture_reference.sh &&
bash scripts/build_shm_reader.sh &&
.venv-replay/bin/python -m unittest discover -s tests -p test_shm_capture_check.py -v
```

The build leaves two inspection files and its report in `artifacts/capture-reference/`. The reader's
tests use generated pictures in temporary files.

## Test the transport adaptation without capture

```bash
bash scripts/build_capture_reference.sh --transport-fixes &&
artifacts/capture-transport-reference/sightcircuit-transport-fixture --self-test
```

The tests use local sockets and small generated memory files. They cover partial records, wrong or extra
descriptors, mixed generations, stalls, disconnects, and the closing of descriptors. They use no camera
and no Vulkan.

## Test owned publication without capture

```bash
bash scripts/build_capture_reference.sh --publication-fixes &&
bash scripts/build_shm_reader.sh &&
.venv-replay/bin/python -m unittest discover -s tests -p test_capture_publication.py -v
```

The build goes to `artifacts/capture-publication-reference/`. The tests publish generated pictures in
private temporary folders. They check both slots, that existing and foreign files are kept, time limits,
signals, and the death of the parent process.

The adapted capture program would publish to `$XDG_RUNTIME_DIR/sightcircuit-capture/frames.shm`, not to
the upstream file `/dev/shm/mrhand-pt`. It removes only a file that it can identify as its own. After an
abrupt death a stale file can stay, and a new publisher refuses to overwrite it.

## Query Vulkan capture capabilities

This asks whether the GPU could import the camera's images.

```bash
bash scripts/build_capture_gpu_check.sh &&
python3 scripts/capture_gpu_check.py --query-device
```

**Always use the Python command, never the native program.** The Python command holds the time limit:
ten seconds, then it terminates and kills the worker. Without `--query-device` it answers `not_run` and
loads nothing.

The worker loads the installed Vulkan, creates an instance and asks questions. It makes no logical
device, queue, image or GPU memory, and touches no camera and no provider. Vulkan layers that are
already configured are loaded as usual.

| Exit | Meaning |
| --- | --- |
| 0 | `queried`: the questions were answered, **even if a device lacks something** |
| 1 | The query, the driver, the report, the time limit or the cleanup failed |
| 2 | Wrong options |
| 3 | `not_run` |
| 128 plus the signal | `cancelled` |

How to read the report:

- `native.devices` lists each GPU with its missing extensions, memory types, queues and image limits.
- It also gives the number of **memory** planes for the NV12 modifier `0x0500000000000001`. That is not
  the number of color planes. The headset reported two.
- The query asks about images of 2464 × 2464 with up to two layers. The importer accepts one layer.
- `capability_checks_passed` covers only what was asked. It proves no working import.
- `cleanup_ok: false` after a forced stop means that a clean end of Vulkan was not confirmed.
- Different versions are no error. The headset showed 1.3.296 for the loader, 1.4.362 for the device and
  1.4.309 for the headers.
- Notes from the driver or Gamescope on stderr are normal.

Report any change in the normal passthrough view as well.

The tests of this query need no Vulkan driver. They use a stand-in loader.

## Test import ownership without capture

```bash
bash scripts/build_capture_reference.sh --import-fixes &&
python3 -m unittest discover -s tests -p test_capture_import.py -v
```

The tests use generated memory files and stand-in Vulkan functions. They cover refused metadata, who
owns memory and descriptors, rollback, and cleanup only after completion. For the case with two memory
planes, as the headset's GPU reports them, the only result on record is from the cloud
([E32](../evidence/e032.md)).

A pass does not prove that the camera's real images match the
[accepted profile](capture-provider.md#image-import), can be imported, or were complete.

## Test GPU resource ownership without capture

```bash
bash scripts/build_capture_reference.sh --resource-fixes &&
python3 -m unittest discover -s tests -p test_capture_gpu_resources.py -v
```

The tests use a stand-in for Vulkan. They cover the start and its rollback, memory limits, and the
lifetimes of the device and the imported images. The only result on record is from the cloud
([E33](../evidence/e033.md)).

## Test the watchdog and provider without capture

```bash
bash scripts/build_capture_supervisor.sh &&
bash scripts/build_capture_reference.sh --provider-fixes &&
python3 -m unittest discover -s tests -p test_capture_supervisor.py -v &&
python3 -m unittest discover -s tests -p test_capture_provider.py -v &&
python3 -m unittest discover -s tests -p test_capture_provider_check.py -v &&
python3 -m unittest discover -s tests -p test_capture_layer_config.py -v
```

The tests use generated files, private local sockets and a stand-in for Vulkan. They open no camera and
load no layer. For the present signal handling of `capture_supervisor.py`, no result from the headset is
[on record](capture-provider.md#where-the-track-stands).

**To prepare an inactive bundle,** choose a new folder. An existing one is refused and kept.

```bash
python3 scripts/capture_layer_config.py --prepare artifacts/capture-layer-plan-new
```

Expect `prepared_inactive_bundle`, with `activation_performed` and `runtime_restart_performed` both
false. This installs nothing. The bundle holds exact copies of the headset's present manifest and
library, or a note that there are none. **Keep it on the headset and never commit it.**

**To put a bundle's recorded files back.** This changes files on the headset, and only the pause holds it
back:

```bash
python3 scripts/capture_layer_config.py --restore artifacts/capture-layer-plan-new
```

It keeps files that were edited later. It does not restart SteamVR, and it does not unload a library that
is already loaded. That needs a new session. Twice so far a metadata-only layer was loaded for one session
and removed again ([E65](../evidence/e065.md)).

**After a broken earlier trial,** two commands remove what it recorded. Both refuse if the owner still
lives or the file is foreign.

- `python3 scripts/capture_supervisor.py --recover-session PATH` removes the publication file of a dead
  run. The path is in that run's report.
- `python3 scripts/capture_layer_config.py --recover-provider-runtime` removes the socket of a dead
  provider.

Capture itself is blocked, and the layer hands out no image descriptors.
[What is missing](capture-provider.md#where-the-track-stands) is in the provider page.

**Before any later capture trial,** check the selected physical camera, its orientation, that the scene
moves, a clean shutdown and a normal passthrough view. Do this before recognition or a display is
connected. UUIDs and layouts do not tell the Arcturus camera from the built-in ones.

## Test metadata-only inspection without capture

```bash
git rev-parse HEAD &&
bash scripts/build_capture_reference.sh --provider-fixes &&
python3 -m unittest discover -s tests -p test_capture_provider.py -v &&
python3 -m unittest discover -s tests -p test_capture_provider_check.py -v
```

This builds the metadata-only layer and its inspector, then runs generated clients and stand-in driver
calls. It loads no layer, contacts no real provider and restarts nothing. The build report must say:

- `provider_protocol_version: 3`
- `image_fd_export_enabled: false`
- `layer_retains_image_fds: false`
- `deployment_ready: false`

Share the revision too. A pass proves nothing about a real driver or a complete camera frame.

## Check existing luma shared memory

This reads gray pictures that another program already publishes. SightCircuit installs and starts no
such program.

**1. Look at the file's facts.** This opens nothing:

```bash
python3 scripts/shm_capture_check.py
```

`source.present: false` is the normal answer: no program publishes `/dev/shm/mrhand-pt`. **Do not
install a layer to make a file appear.** A file that is there does not prove live camera input.

**2. Build the reader on the headset.** Do not copy programs that were built for x86_64:

```bash
bash scripts/build_shm_reader.sh
```

Try it with [generated pictures](shared-memory.md#try-it-with-generated-pictures) first.

**3. Only if a provider already runs,** read one slot:

```bash
python3 scripts/shm_capture_check.py --read --camera 0 --seconds 10
```

- The source must be an ordinary file. The slot number says nothing about left, right or which camera it
  is.
- `--max-age-ms` sets how old a picture may be (default 1000). `--frames N` ends the read after N
  pictures.
- `native` gives the accepted pictures, their rate and size, the counters, the refused copies and the
  cleanup.
- Times say when the provider saw a picture, not when the camera took it.
- The writer's order stays unverified, even after a good read.

**4. To save one gray picture,** ask for it. Nothing is saved otherwise:

```bash
mkdir -p artifacts/shm-check
python3 scripts/shm_capture_check.py --read --camera 0 --seconds 10 \
  --preview artifacts/shm-check/new-preview.png
```

The target must be a new `.png` in an existing folder. The picture is at most 640 × 640 and is written
after the source is closed. **It is a private picture.**

A read takes the seconds you asked for. If the reader hangs, the command stops it three seconds later,
which can take two more. A crash of the reader is reported and leaves no picture.

| Exit | Meaning |
| --- | --- |
| 0 | File facts only, or a good read |
| 1 | Nothing there, too old, malformed, or another error. Also `core_files_not_prevented` |
| 2 | Wrong options |
| 128 plus the signal | `cancelled`: 130 Ctrl-C, 143 SIGTERM, 131 Ctrl-\\, 129 closed terminal |

Keep the JSON. Do not restart services because of a failure.

## Advanced probe, only for a deliberate future retest

**This old OpenVR probe turned the passthrough view black and returned no picture
([E3](../evidence/e003.md)). Do not repeat it on an unchanged runtime.** Another test needs a real
change in the runtime or in the capture code, and the owner's approval.

Current work does not need it: the camera comes through the [camera helper](camera-helper.md). The
helper's own [probes](../guides/camera-probe.md) are something else.

Building it, and asking for its help, start no OpenVR:

```bash
bash scripts/build_camera_probe.sh
artifacts/camera-probe/sightcircuit-camera-probe --help
```

The build needs Git, Bash and a C++17 compiler. It fetches the pinned OpenVR SDK into `.cache/openvr`
and refuses a changed copy.

Without arguments the probe answers `not_run`. A real run needs `--allow-passthrough-interruption`. The
flag accepts the disruption; it does not make the method work. The probe then:

1. asks `IVRTrackedCamera_006`, OpenVR's public camera interface, for the camera's presence, sizes and
   calibration;
2. opens a shared stream and tries for three seconds to copy a picture of at most 64 MiB (a slow call into
   SteamVR can make this longer);
3. releases the stream and prints a report. It saves no picture.

| Exit | Meaning |
| --- | --- |
| 0 | One valid picture was copied and the stream was released |
| 1 | The start, the interface, the cleanup or something else failed. Also `core_files_not_prevented` |
| 2 | The interface works, but no valid picture came |
| 3 | Not run: the flag was missing |
| 64 | Wrong arguments |

- A missing runtime registry or `NoServerForBackgroundApp` is a problem of the session. It does not
  prove that the camera is unsupported. The probe does not start SteamVR.
- A picture, if one came, would not prove which camera took it.

For an approved retest, this command saves the report and keeps the probe's exit code. **It can turn the
passthrough view black:**

```bash
(
  set -e
  bash scripts/build_camera_probe.sh
  sightcircuit_probe_status=0
  artifacts/camera-probe/sightcircuit-camera-probe --allow-passthrough-interruption \
    > artifacts/camera-probe/report.json || sightcircuit_probe_status=$?
  python3 -m json.tool artifacts/camera-probe/report.json || cat artifacts/camera-probe/report.json
  printf 'Probe exit code: %s\n' "$sightcircuit_probe_status"
  exit "$sightcircuit_probe_status"
)
```

Keep the report together with the runtime's version.
