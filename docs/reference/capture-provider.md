# Paused capture-provider engineering reference

**This track is paused. Nothing on this page is a step to run on the headset now.** The capture provider
was an earlier plan for reading the cameras from inside SteamVR. Camera frames now come through
the [camera helper](camera-helper.md) instead.

The code is frozen and kept in case the track resumes. This page is for whoever meets one of its
files, or takes the work up again. It approves nothing: do not activate a layer or restart SteamVR
because of it.

**Two commands start a test on the headset, and only the pause holds them back. The code does not block them.** Both
log the headset's session out. Never run them:

- `session_rehearsal.py --start … --allow-session-logout`
- `metadata_session_trial.py --start … --allow-session-logouts`

[What the other commands can still do](#what-these-commands-can-still-do) is in a table below.

- Commands for the headset: [device checks](capture-device-checks.md)
- What was tried there: [capture trials](../history/capture-trials.md)
- Today's work: [current work](../live-capture.md)

## Paused capture-provider track

While the track is paused:

- **Leave the frozen files as they are.** Two changes were approved since the freeze: the fix of two
  [cancellation races](../history/poc-scope-2026-12-24.md#capture-supervisor-fix-2026-11-04) in
  `capture_supervisor.py`, and its present [signal handling](#worker-containment-and-publication-recovery).
- **Never activate a layer or restart SteamVR from a cloud session.**
- **Never set `SIGHTCIRCUIT_CAPTURE_LAYER=1` globally.** It is the [layer's switch](#the-layers-switch).

The frozen modules, in `scripts/`:

| Script | What it does |
| --- | --- |
| `capture_layer_config.py` | Prepares an inactive layer bundle and restores exact files. Never restarts VR |
| `capture_layer_trial.py` | Runs a bounded, metadata-only SteamVR trial. systemd owns the recovery after it ends |
| `capture_provider_check.py` | Supervises the metadata inspection of a provider that already runs |
| `capture_service_lifecycle.py` | Observes control groups and makes bounded service changes. No VR calls |
| `capture_session.py` | Owns one private capture run and removes only the publication file it recorded |
| `capture_supervisor.py` | Bounds one native capture worker that was explicitly prepared |
| `metadata_session_trial.py` | Prepares and runs a metadata layer trial across two platform sessions |
| `service_rehearsal.py` | Rehearses a SteamVR stop and start over SSH, without a layer |
| `session_rehearsal.py` | Prepares and rehearses a logout of the graphical session through SteamOS |

Their tests, in `tests/`: `test_capture_layer_config.py`, `test_capture_layer_trial.py`,
`test_capture_provider_check.py`, `test_capture_service_lifecycle.py`, `test_capture_supervisor.py`,
`test_metadata_session_trial.py`, `test_service_rehearsal.py` and `test_session_rehearsal.py`.

The native code is in `tools/capture_*` and `patches/mrhand/`, built by `scripts/build_capture_*.sh`.
`shm_capture_check.py` and `capture_gpu_check.py` are read-only diagnostics and not part of the
frozen set.

The scripts keep their documented paths and have no `sightcircuit-<name>` command.
`tests/test_scripts_boundary.py` checks that:

- a frozen module imports only the standard library and other frozen modules;
- nothing but its own tests imports it;
- the rehearsal and trial scripts copy only frozen files into their runs (`SOURCES`);
- this section names every frozen module and test.

**Why the files have not been moved.** Three things hold their paths. Patch 0006 prints
`scripts/capture_provider_check.py`. The device procedures and `.github/instructions` name them. A
bundle already prepared on the headset records them and would have to be made again. A top-level
folder at the same depth would keep the code byte for byte, because each script finds the repository one
folder above its own (`ROOT` is `parents[1]`).

### What these commands can still do

The pause is a rule. The code itself stops only what this table calls blocked or refused. **Everything
else still runs if somebody starts it.** `BUNDLE` is a folder that `--prepare` wrote. `RUN` is the folder of
one earlier run.

| Command | If it is run |
| --- | --- |
| `session_rehearsal.py --start BUNDLE --allow-session-logout` | **Not blocked.** Logs the graphical session out once |
| `metadata_session_trial.py --start BUNDLE --allow-session-logouts` | **Not blocked.** Installs the layer for one session and logs out twice |
| `metadata_session_trial.py --recover RUN` | Removes that run's switch and manifest. Can log the session out once |
| `capture_layer_trial.py --rollback RUN` | Puts that run's files back. Can stop and start SteamVR |
| `service_rehearsal.py --recover RUN` | Can start SteamVR, if that run left it stopped |
| `service_rehearsal.py --start` | Refused as long as stopping SteamVR would end the graphical session, as on the shipped headset (`steamvr_stop_propagates_to_graphical_session`). Otherwise restarts SteamVR once |
| `capture_supervisor.py --capture` | Blocked, exit 3: `producer_access_contract_unavailable` |
| `capture_layer_trial.py --start-metadata-test BUNDLE` | Blocked, exit 3: `service_control_failure_unresolved` |
| `capture_layer_config.py --restore BUNDLE` | Puts the recorded files back at two paths |
| `capture_layer_config.py --recover-provider-runtime` | Removes the socket of a dead provider |
| `capture_supervisor.py --recover-session PATH` | Removes the recorded file of one dead run |
| `session_rehearsal.py --recover RUN` | Only observes. Never asks for a second logout |
| `capture_provider_check.py --inspect` | Reads metadata from a provider that already runs |
| `--prepare …` | Writes a new private folder and nothing else |
| `--preflight`, `--check`, `--report`, `--report-latest`, `--service-details`, `--runtime-status` | Only read |
| Any command without options | Nothing: `not_run`, exit 3 |

The two that are not blocked check a few things before they start. They refuse, for example, when:

- the terminal is not an SSH connection from another machine
  (`start_requires_independent_inbound_ssh`);
- the platform has changed since the bundle was prepared (`platform_changed_since_preparation`);
- SteamOS Manager is not version 26.4.1 (`unreviewed_steamos_manager_version`).

## How it was meant to work

The layer and the capture program come from a community project. Our patches change them.

1. XRService, the headset's tracking service, passes the camera's images to SteamVR's compositor.
2. The **layer**, a small Vulkan library inside the compositor, notes each image that the compositor
   imports.
3. The **provider**, a socket server in the layer, gives one client its list of images (the
   **registry**), with a file descriptor for each.
4. The **capture program** (`ptgrab`) copies the brightness of each image with its own Vulkan device
   into a file in shared memory, the **publication file**.
5. A [reader](shared-memory.md) takes the gray pictures from there. A supervisor limits the whole run
   and cleans up after it.

## Where the track stands

**No camera picture has been read through this track.** Only metadata was.

- Capture is blocked. `--capture` starts nothing, and patch 0006 replaces the capture program with a
  stub that refuses. Nothing installs the capture program or makes it executable.
- The provider answers requests for metadata only. It refuses image buffers (`capture_blocked`) and
  keeps no image file descriptor.

Two things are missing:

1. **Before any pixel is read:** a contract with XRService on who owns a buffer and when an image is
   finished. Our fence covers only our own GPU work, and nothing here waits for XRService's writes. The
   [synchronization review](../history/live-capture-2026-11-07.md#producer-synchronization-review-and-next-checkpoint)
   has the reasons.
2. **Before another metadata trial:** a way to follow the lifetime and version of single records. The
   registry as a whole never stayed unchanged for the required two seconds
   ([E65](../evidence/e065.md)). **Do not repeat the second metadata trial unchanged.**

Stopping and starting SteamVR by itself is no way to recover on this headset.
`gamescope-session.service` is `PartOf=steamvr.service`, so stopping SteamVR ends the graphical
session ([E63](../evidence/e063.md)).

Reported from the headset, each with the version of its day:

| What ran | Result | Record |
| --- | --- | --- |
| Build prerequisites | Compiler and Vulkan headers present, no community layer found | [E21](../evidence/e021.md) |
| Reference build and shared-memory reader | Built; the reader's tests passed | [E23](../evidence/e023.md) |
| Descriptor transport | Built; seven test groups passed | [E25](../evidence/e025.md) |
| Publication file | Eight tests passed | [E27](../evidence/e027.md) |
| Vulkan query | Turnip Adreno 750 reports what the import needs: two memory planes, dedicated allocation only. Passthrough stayed normal | [E30](../evidence/e030.md) |
| Image import | Built; ten tests passed. The two-plane case was not among them | [E31](../evidence/e031.md) |
| Supervisor, provider and recovery | 28 tests passed, with the older protocol version 2 | [E35](../evidence/e035.md) |
| Metadata provider and inspector, version 3 | 24 tests passed | [E37](../evidence/e037.md) |
| Inactive bundle | Prepared; nothing installed | [E38](../evidence/e038.md) |
| First layer trial | Failed at a service command. The files were put back | [E41](../evidence/e041.md) |
| Read-only runtime status | `runtime_observed` | [E46](../evidence/e046.md) |
| SteamVR stop and start | Failed; the runtime recovered on its own | [E63](../evidence/e063.md) |
| One session request through SteamOS | Completed; the headset looked normal | [E64](../evidence/e064.md) |
| Metadata trial across sessions, twice | The layer loaded, and normal startup came back. The registry check failed both times | [E65](../evidence/e065.md) |

No record shows that this track imported a real image or created a logical Vulkan device on the headset.
Nor does any record name a result there for the GPU-resource tests, the two-plane import test or the
present signal handling of `capture_supervisor.py`. The whole test suite did run there once
([E105](../evidence/e105.md)), but that record does not say whether these tests ran or were skipped.

## Dedicated capture build prerequisites

```bash
python3 scripts/device_check.py --capture-prerequisites
```

This only reads: short `g++ --version` and `pkg-config` queries, and the file facts of known paths. It
needs only Python's standard library. It loads no Vulkan, starts no OpenVR, contacts no provider,
reads no picture and installs nothing. Without the option the command prints the ordinary device
inventory.

A capture build needs a C++17 compiler, the headers `vulkan/vulkan.h` and `vulkan/vk_layer.h`, and the
installed loader `libvulkan.so.1`. The report also names the unversioned `libvulkan.so` and the
`pkg-config` data. Our builder needs neither.

- A path that is found does not prove that a link resolves, that a build links, or that the GPU can
  import camera buffers.
- The report lists the community layer's manifest, library, enable marker, socket and shared-memory
  file. Finding one proves neither that it is compatible nor that a provider runs.
- If headers are missing, the builder fetches a pinned copy into the ignored cache. Do not loosen
  SteamOS's protections for them.

The procedure for the headset is in the
[device checks](capture-device-checks.md#check-native-capture-prerequisites).

<a id="compile-the-unmodified-capture-reference"></a>
<a id="capture-watchdog-provider-lifecycle-and-restoration-preparation"></a>

## Build modes and their tests

`scripts/build_capture_reference.sh` compiles the pinned community source, either unchanged or with
our [patches](../../patches/mrhand/README.md). The results are for inspection only.

- It works on a disposable copy. The pinned cache stays clean, and a changed cache is kept and refused.
- It runs no upstream script and no package manager. It links `libvulkan.so.1`, which must be installed.
- It never loads the layer `reference-libVkLayer_mrhand.so` or runs the capture program
  `reference-ptgrab`. Neither has execute permission (mode 0644).
- `build-report.json` records the hashes of sources, patches, helpers and results, the compiler's
  target, where the headers came from, and `upstream_sources_modified`. `deployment_ready: false` is
  on purpose.
- Only our own test programs run. They use generated bytes, temporary sockets, `memfd` files and
  stand-in functions. They link no Vulkan loader and need no headset, camera or GPU driver.

| Option | Patches | Folder below `artifacts/` | Tests |
| --- | --- | --- | --- |
| none | none | `capture-reference/` | none |
| `--transport-fixes` | 0001 | `capture-transport-reference/` | The fixture's own `--self-test` |
| `--publication-fixes` | 0001 to 0002 | `capture-publication-reference/` | `test_capture_publication.py` |
| `--import-fixes` | 0001 to 0003 | `capture-import-reference/` | `test_capture_import.py` |
| `--resource-fixes` | 0001 to 0004 | `capture-resources-reference/` | `test_capture_gpu_resources.py` |
| `--provider-fixes` | 0001 to 0006 | `capture-provider-reference/` | Six suites, below |

| Pinned source | Commit | Cache |
| --- | --- | --- |
| Capture files | `ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082` | `.cache/capture-reference` |
| Vulkan-Headers v1.4.309 | `952f776f6573aafbb62ea717d871cd1d6816c387` | `.cache/vulkan-headers`, fetched only if the compiler finds no Vulkan headers |

A test skips when its fixture is not built. CI builds every mode first. It also checks the hashes, the
ELF headers and the missing execute permission.

The unchanged source:

```bash
bash scripts/build_capture_reference.sh
```

Descriptor transport:

```bash
bash scripts/build_capture_reference.sh --transport-fixes
artifacts/capture-transport-reference/sightcircuit-transport-fixture --self-test
```

Publication file, which also needs the shared-memory reader:

```bash
bash scripts/build_capture_reference.sh --publication-fixes
bash scripts/build_shm_reader.sh
python3 -m unittest discover -s tests -p test_capture_publication.py -v
```

Image import:

```bash
bash scripts/build_capture_reference.sh --import-fixes
python3 -m unittest discover -s tests -p test_capture_import.py -v
```

GPU resources:

```bash
bash scripts/build_capture_reference.sh --resource-fixes &&
python3 -m unittest discover -s tests -p test_capture_gpu_resources.py -v
```

Supervisor, provider, inspector and recovery:

```bash
bash scripts/build_capture_supervisor.sh &&
bash scripts/build_capture_reference.sh --provider-fixes &&
python3 -m unittest discover -s tests -p test_capture_supervisor.py -v &&
python3 -m unittest discover -s tests -p test_capture_provider.py -v &&
python3 -m unittest discover -s tests -p test_capture_provider_check.py -v &&
python3 -m unittest discover -s tests -p test_capture_layer_config.py -v &&
python3 -m unittest discover -s tests -p test_capture_service_lifecycle.py -v &&
python3 -m unittest discover -s tests -p test_capture_layer_trial.py -v
```

The Vulkan query has a builder of its own. It fetches no capture code and writes to
`artifacts/capture-gpu-check/`:

```bash
bash scripts/build_capture_gpu_check.sh
python3 -m unittest discover -s tests -p test_capture_gpu_check.py -v
```

## What the native helpers guarantee

These are contracts. Code that takes the track up again may rely on them.

<a id="build-and-test-descriptor-transport-changes"></a>

### Descriptor transport

`tools/capture_transport.hpp`, patch 0001.

- One answer is one generation of the registry. File descriptors are duplicated while the registry is
  locked, and they close on exec. There are at most 64 records.
- The receiver checks the generation, the buffer IDs, the bounds and that the peer is the same user.
  Every record brings exactly one descriptor; the closing record brings none.
- Cut-off ancillary data is refused. On any refusal or timeout the receiver closes what it received.
- One deadline of 500 ms covers the client's whole exchange, and one covers each batch of the server.

<a id="build-and-test-owned-publication"></a>

### Publication file

`tools/capture_publication.hpp` and `tools/shm_common.hpp`, patch 0002.

- It keeps the upstream [file layout](shared-memory.md#file-layout-and-reading-rules): a 96-byte header
  with two slots, at most 16 MiB a picture.
- It needs a private folder of its own and creates the file new, with mode 0600. It never overwrites.
- Before each picture it checks the file's identity, size and permissions.
- It refuses invalid metadata and a counter that goes backwards. It skips a picture that is not newer
  than the last one, or older than one second.
- The writer sets an odd sequence number, then a full barrier, then pixels and metadata, then the even
  number. This protects readers of the file. It does not wait for XRService's GPU writes.
- A run publishes for 1 to 10 seconds and stops on SIGINT, SIGTERM and its deadline. The deadline cannot
  interrupt a driver call. A file cut short between two checks can still fault the mapping.
- Normal cleanup removes only the file it can identify as its own.
- If the parent dies, the worker is killed and its file may stay. The next run refuses to overwrite it,
  and nothing removes it automatically.

The default path is `$XDG_RUNTIME_DIR/sightcircuit-capture/frames.shm`. A run under the supervisor uses
its [private folder](#worker-containment-and-publication-recovery) instead.

<a id="build-and-test-the-gpu-capability-query"></a>

### Vulkan query

`scripts/capture_gpu_check.py` and `tools/capture_gpu_check.cpp`. This one is not frozen.

- Without `--query-device` it answers `not_run` (exit 3) and loads nothing.
- It asks every physical device, does not pick the first, and creates no logical device. The questions
  need Vulkan 1.1; `capability_checks_passed` needs a device with 1.3.
- For the format that the [image import](#image-import) accepts, it reports memory planes, importability,
  dedicated-only flags, and size and layer limits. It also reports sampler conversion, host memory types,
  graphics queues and the R8 scaling features.
- Its limits are 10 seconds, 256 KiB of output and 32 KiB of errors. Then the process group is
  terminated, killed if needed, and reaped. A forced end reports that cleanup was not confirmed.
- Existing Vulkan loader and layer settings are left alone.

The [device command](capture-device-checks.md#query-vulkan-capture-capabilities) explains the report.

<a id="build-and-test-image-import-ownership"></a>

### Image import

`tools/capture_import.hpp`, patch 0003. It accepts one reviewed profile:

| Property | Accepted value |
| --- | --- |
| Size and format | 2464 × 2464, NV12, one array layer |
| Memory | DMA-BUF, binding offset zero, at most 1 GiB |
| DRM modifier | `0x0500000000000001` |
| Use | Sampled plus transfer source |
| Planes | Each used plane fits at least one row; the data of unused planes is zero |

- The number of memory planes is checked against the driver's own list for the modifier. It is not
  guessed from NV12's two color planes.
- Images with several layers are refused. The record does not carry the pitch between layers, and the
  importer must not invent it. For one layer that pitch is zero, as the
  [Vulkan 1.4.309 layout rules][modifier-layout] say.
- The dedicated allocation uses the image's exact required size, which must fit in the declared size
  ([VUID 02964][dedicated-allocation]). Upstream took the larger of the two.
- Not established by these checks: the exporter's flags and sharing mode, the real length behind the
  descriptor, the full compressed footprint, and which GPU or driver exported it.

Who owns what, and when:

- The descriptor stays ours until `vkAllocateMemory` succeeds. Then it belongs to Vulkan.
- Images are destroyed before their memory. If a batch fails halfway, its earlier images are released too.
- After a submission, only a completed fence wait (2 seconds) permits destruction. If completion is
  uncertain, everything is left to the end of the process and the helper stays unusable.
- It is for one worker thread. The device and the completion state (`Completion`) must outlive every image.

<a id="build-and-test-gpu-resource-ownership"></a>

### GPU resources

`tools/capture_gpu_resources.hpp`, patch 0004.

- It needs Vulkan 1.3 in loader and device, the four import extensions, YCbCr conversion, a graphics
  queue, cached host memory, device-local memory and the R8 downscaling features.
- CPU devices are excluded. If more than one GPU fits, it refuses instead of guessing.
- All our own allocations together stay within 256 MiB, a host buffer within 64 MiB, a scratch image
  within 2464 × 2464. Imported camera memory is not counted here.
- Memory that is not coherent is invalidated over its whole mapping, and the result is checked.
- Images, buffers and commands keep the device alive. An explicit close refuses while any are left.
- A state with unconfirmed work stays unusable for the rest of the process, even if a later call says
  that the queue is idle.

## Worker containment and publication recovery

`scripts/capture_supervisor.py` bounds one capture worker. Today it starts none: without options it
answers `not_run` and with `--capture` it answers `blocked`, both with exit 3. The mechanism is tested
against generated workers.

**Start.** `tools/capture_worker_exec.cpp` runs before the worker's libraries load. It sets
no-new-privileges, SIGKILL when the parent dies, a check of the parent's process number, and a
core-file limit of zero. It runs a file that is already open, ours, and not writable by others, so the
file that was checked is the file that runs. The worker inherits only that descriptor.

**Time and output.** A run gets the 1 to 10 seconds it asked for, plus three. Then come SIGTERM, 0.3
seconds, SIGKILL, and up to one second to reap. Output is limited to 256 KiB, 8 KiB a line and 256
events. A malformed or contradictory final report is a failure.

**After a kill.** A worker stuck in the kernel can stay unreaped. The report says so
(`worker_reaped: false`), and its files are kept. A killed worker never proves a clean end of Vulkan.

**Files.** Each run has a folder of its own, `$XDG_RUNTIME_DIR/sightcircuit-capture-*/` (mode 0700),
with a locked lease (mode 0600). The worker writes `frames.shm` there and announces its device, inode
and size. The supervisor removes that file only when the worker is reaped and the file still matches.
Replaced, unannounced or unknown files stay, and the report's `recovery_error` says why.

**After a crash.** `--recover-session PATH` removes the recorded file of a dead run. The run's report
has the path (`session_path`). The command first checks the lease and the recorded process start times.
It refuses a living run (`recovery_refused`, exit 1). Nothing sweeps old folders automatically.

**Signals.** SIGINT and SIGTERM are only recorded and polled for the whole run, even if the caller
ignored them. So a run always reaches its cleanup. It ends `cancelled`, with exit 128 plus the first
signal. The caller's own handlers are put back and not called. If the cancellation replaces an error,
the report keeps that error as `superseded_error`.

The supervisor has its own `RecordedSignals` for this, with the contract of the
[supervision primitive](pipeline.md#the-supervision-primitive). A frozen module may not import the
primitive itself.

## Provider protocol and layer ownership

`tools/capture_provider.hpp` defines protocol version 3: a packet of 328 bytes, native little-endian,
64-bit. It does not extend the old MRHAND protocol, whose clients and providers are refused.

- **Endpoint:** `$XDG_RUNTIME_DIR/sightcircuit-camera-provider/camera.sock`, never `/tmp`.
- **Request:** the first request chooses metadata or image buffers. Buffers are refused, because
  XRService hands nothing over.
- **Record:** the original 144-byte buffer description, plus epoch, generation, a device token, GPU and
  driver UUIDs, image and memory flags, and the pitches of each plane. A record with unknown creation or
  allocation data is marked incomplete and refused for capture. So is an image whose sharing mode is not
  exclusive, or that has extra flags or pitches.
- **Epoch and generation:** the epoch is a random number, new for each run of the provider. Every change to
  a device, an image, its memory or its binding advances the generation.
- **Consumer:** a changed epoch or generation, a timeout or a lost provider ends its attempt. It never
  connects to another provider instead.
- **Server:** a private folder, the same user only, an exclusive lock and bounded I/O. It removes only its
  own socket.
- **Layer:** an error in the registry ends capture. It never changes the result of the application's own
  Vulkan calls.

The metadata does not prove everything. A stable registry says nothing about finished frames. A UUID
names a GPU and a driver, not a camera or an eye.

After a crash, `capture_layer_config.py --recover-provider-runtime` removes the socket. It does so only
when the recorded process is gone and the socket still matches.

### The layer's switch

Only a process named `vrcompositor` with `SIGHTCIRCUIT_CAPTURE_LAYER=1` may start a provider, at most
twice in 120 seconds. The check runs again when the device is created, because the loader can fall back
to older entry points. A refused process passes its calls on untouched.

**Never set the variable globally.** `SIGHTCIRCUIT_DISABLE_CAPTURE_LAYER=1` switches the layer off.

## Inactive configuration bundle

`scripts/capture_layer_config.py` prepares the layer's files without installing them, and puts recorded
files back. Without options it does nothing.

`--prepare NEW_DIRECTORY` writes a private bundle: a manifest that is off by default, the inspection
library, and a plan with checksums. The plan also holds copies of what is now at the two target paths. It
writes neither target, sets no variable and restarts nothing. The copies can hold local configuration, so
keep bundles in the ignored `artifacts/`.

The two targets are:

- `~/.local/share/sightcircuit/capture/libsightcircuit_capture.so`
- `~/.local/share/vulkan/implicit_layer.d/sightcircuit_capture.json`

`--restore BUNDLE` changes a target only if it matches its recorded earlier state or the bundle's own
version. Later edits, links, FIFOs, changed hashes and another home folder are refused. It can be repeated
after a partial restore.

**Restoring files does not unload a library from a compositor that already runs.** That needs a new
session.

## Metadata-only provider inspection

`scripts/capture_provider_check.py` supervises the native inspector,
`tools/capture_provider_inspect.cpp`. The inspector is a program of its own, linked without Vulkan.

- `--inspect` asks a provider that already runs, for 1 to 5 seconds (`--seconds`, default 1). The limit is
  that time plus two seconds, with bounded output.
- It installs, starts and writes nothing. It asks for no image descriptor and reads no pixel.
- It reports up to 64 records: size, format, allocation, modifier and plane layout, exporter flags, UUIDs,
  epoch, generation, and who the peer is.
- "Compatible" is a check of metadata only. It proves no import, no camera and no finished frame.

| Exit | Meaning |
| --- | --- |
| 0 | `inspected`, also for an empty registry or unsupported records |
| 1 | No provider, an old or changed one, a bad report, an unexpected descriptor, or a timeout |
| 3 | `not_run`: no option was given |
| 128 plus the signal | `cancelled` |

## Controlled metadata-layer trial and recovery

**Blocked, and not a procedure.** `scripts/capture_layer_trial.py --start-metadata-test` is refused after
the service-control failures on the headset ([E41](../evidence/e041.md)). No option bypasses the block. Its
other options still work: `--preflight BUNDLE`, `--rollback RUN`, `--report-latest`, `--service-details`
and `--runtime-status`.

How the trial was built:

1. A one-second dummy unit proves that systemd runs `ExecStopPost`. It does not touch SteamVR.
2. A separate service starts the worker. The worker saves its rollback plan before it stops SteamVR.
3. It installs the library, the manifest and a drop-in with the switch, and starts SteamVR.
4. It waits up to 10 seconds for the provider and inspects its metadata for 2 seconds. The peer must be
   SteamVR's compositor.
5. `ExecStopPost` always runs the rollback, as a command of its own.

**Preflight** needs a fresh metadata-only build, a matching bundle and home folder, and none of our files
installed. It also needs no provider, no switch, the expected SteamVR service properties, an idle job and
a live compositor. It refuses instead of overwriting.

**Limits:** 60 seconds for the worker, 60 seconds for the stop phase, no automatic restart. A run that
times out can take about three minutes.

**Runs** are kept in `artifacts/metadata-trials/trial-*/`, private and ignored. `launch_unconfirmed` means
that the start could not be confirmed. Inspect and recover that run before another try.

**Service changes** go through `scripts/capture_service_lifecycle.py`:

- It sends one command per change. The command gets at most 20 seconds. The command and the watching after
  it share 25 seconds, inside 55 seconds in all.
- A stop counts only with no job, an inactive or failed unit, no main process and an empty original control
  group, seen twice.
- A start counts only with a running unit, an idle job, an invocation ID and a stable compositor.
- Data that cannot be read is "unknown", never "empty". Unified control groups must be readable.
- Another service controller can still act between a check and a write. Nothing here locks it out.

**Reading a report:**

- A failed command stays a failure (exit 1), even if the runtime recovers.
- `configuration_restored`, a confirmed start (`normal_service_started`) and `normal_runtime_observed` are
  three separate facts. An older `restored` label alone does not count.
- `normal_service_already_running` means that SteamVR was running when the recovery looked. The recovery did
  not start it.
- **Restored files alone do not prove that a loaded layer is gone.**
- Reports hold the failed phase, the operation, its exit code and at most 4 KiB of stderr. They never hold
  command output, arguments or environment values.
- The rollback starts SteamVR again only if the stop was confirmed, the switch is gone and the files are back.
  **If any of this fails, SteamVR can stay stopped.** It never restarts a console application.

**Two read-only queries:**

- `--service-details` makes one `systemctl show` query and reduces each Exec line to its program's path. An
  unknown format is `refused` (exit 1), with the property's name only.
- `--runtime-status` needs no build. Its two observations share 12 seconds. `runtime_observed` is exit 0;
  `runtime_unconfirmed` and `refused` are exit 1. It proves that processes live, not that the picture is
  right (`rendering_readiness_verified: false`). The wearer checks passthrough.

## Service-only recovery rehearsal

`scripts/service_rehearsal.py` was made to stop and start SteamVR once, without a layer.

- `--preflight`, `--report RUN` and `--report-latest` only read. Without options it does nothing.
- `--start` would restart SteamVR once. It needs SSH from another machine.
- `--recover RUN` works on one known run after its worker has ended.
- The worker gets 60 seconds and the stop phase 60. Runs are kept in `artifacts/service-rehearsals`.

The one run on the headset failed. The stop job was canceled, because the graphical session depends on
SteamVR ([E63](../evidence/e063.md)). The preflight now refuses this before anything is scheduled. **Keep
this guard.**

The tests contact neither systemd nor a camera. One test of the configuration suite skips if the native
provider fixture is not built:

```bash
python3 -m unittest tests.test_service_rehearsal tests.test_capture_layer_trial tests.test_capture_service_lifecycle tests.test_capture_layer_config -v
```

## Platform-managed session rehearsal

`scripts/session_rehearsal.py` tests SteamOS Manager's own `switch-to-game-mode` request. The request stops the
graphical session, and SDDM starts the next one. So no stopped interval is promised in which a layer could be
installed. The reviewed vendor source is [`v26.4.1`, commit
`a0d399d`](https://gitlab.steamos.cloud/holo/steamos-manager/-/blob/a0d399defebd60db30ba38325d9cf47dbda49bee/steamos-manager/src/session.rs).

| Option | What it does |
| --- | --- |
| `--preflight` | Reads the platform and the runtime |
| `--prepare NEW_BUNDLE` | Writes a private bundle: sources, hashes, platform fingerprint, baseline |
| `--check BUNDLE` | Compares it again. Refuses changed platform files and foreign drop-ins |
| `--start BUNDLE --allow-session-logout` | **Asks for the logout.** Needs SSH from another machine. `--wait` waits up to 180 seconds |
| `--report RUN`, `--report-latest` | Reads saved results |
| `--recover RUN` | Observes for up to 30 seconds. Never asks for a second logout |

- It sends one request and never repeats it. A request that failed may still have started the logout.
- The worker gets 120 seconds and the stop phase 45. Disconnecting does not cancel the run. Runs are kept in
  `artifacts/session-rehearsals`.
- It passes only with new invocation IDs for Gamescope, SteamVR and both session targets, no pending job, a
  live compositor, an active SDDM, and two seconds without change. What the wearer sees is confirmed
  separately.

It completed once on the headset, which looked normal afterwards ([E64](../evidence/e064.md)).

```bash
python3 -m unittest tests.test_session_rehearsal tests.test_service_rehearsal tests.test_capture_layer_trial tests.test_capture_service_lifecycle tests.test_capture_layer_config -v
```

## Metadata trial across platform sessions

`scripts/metadata_session_trial.py` loads the metadata-only layer for one session and removes it again,
with two logouts. **Do not repeat the second trial unchanged** ([E65](../evidence/e065.md)).

`--prepare NEW_BUNDLE --metadata-bundle BUNDLE --session-proof RUN` needs a completed session rehearsal on
the same platform and a checked version 3 bundle. It freezes the helpers, the inspector, the library, the
manifest template and the platform fingerprint. `--check BUNDLE` compares them again.

How it keeps to its own files:

1. Each run has a library path of its own. Those bytes are never replaced or removed, not even after a
   failure.
2. The manifest points at that library and keeps the [environment
   condition](https://github.com/KhronosGroup/Vulkan-Loader/blob/main/docs/LoaderLayerInterface.md#layer-manifest-file-format).
   The running compositor must not have the switch.
3. A runtime drop-in sets only `SIGHTCIRCUIT_CAPTURE_LAYER=1`, for future starts of `steamvr.service`. The
   cleanup is saved before the files appear. Then one session cycle is requested.
4. In the new, stable session it waits up to 8 seconds for the provider and inspects for 2 seconds. Peer,
   control group, mapped library, socket owner and session must match. Zero candidates is a valid result,
   but no sign of a camera.
5. Cleanup removes only the trial's own drop-in and manifest, reloads the manager and requests the normal
   session once.
6. "Restored" means a healthy new session without the switch or the library, the provider gone and its
   socket gone. Unknown sockets stay. The library and the sources stay for diagnosis.

**Settling.** Only one failure is tried again: `provider_registry_changed`. There are at most four
inspections in 12 seconds, with 1, 2 and 3 seconds between them. Each needs a full two seconds without
change. The trial stops at once on a transport or protocol failure, a changed session, peer or epoch, or
a generation that goes back. A later success never hides an earlier change.

**Limits.** The worker gets 150 seconds and the stop phase 180. `--wait` waits up to 360 seconds. Runs are
kept in `artifacts/metadata-session-trials`. Camera bytes, image descriptors, the detector and headset
output are not part of it.

**Result.** Both runs loaded the provider and brought back normal startup. The same eight candidate records
are in all three saved snapshots of the second trial. The registry check failed every time.

```bash
python3 -m unittest tests.test_metadata_session_trial tests.test_session_rehearsal tests.test_service_rehearsal tests.test_capture_layer_trial tests.test_capture_service_lifecycle tests.test_capture_layer_config -v
```

[dedicated-allocation]: https://github.com/KhronosGroup/Vulkan-Docs/blob/v1.4.309/chapters/memory.adoc#VUID-VkMemoryDedicatedAllocateInfo-image-02964
[modifier-layout]: https://github.com/KhronosGroup/Vulkan-Docs/blob/v1.4.309/chapters/resources.adoc#VkImageDrmFormatModifierExplicitCreateInfoEXT
