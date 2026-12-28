# Third-party sources

SightCircuit's own code and documentation are under the [MIT licence](LICENSE). Everything made by others keeps its own
terms: code we reuse, packages we install and files we download.

| What | Where it is kept | In this repository? |
| --- | --- | --- |
| [Detector models and test pictures](#development-fixtures) | Downloaded into `.cache/` | No |
| [Python packages](#python-dependencies) | Installed into virtual environments | No |
| [Valve's OpenVR SDK](#native-openvr-tools) | Downloaded into `.cache/` | No |
| [MRHAND protocol header](#mrhand-protocol-header) | `third_party/mrhand/` | Yes |
| [Two headers of the Arcturus camera SDK](#arcturus-vision-camera-preview-sdk-headers) | `third_party/arcturus-camera-sdk/` | Yes, with their agreement. The SDK's library is not |
| [Sources of the paused capture route](#capture-reference-build-dependencies) | Downloaded into `.cache/` | Only six patches, in `patches/mrhand/` |
| [Adapted code](#adapted-mit-bsd-and-apache-sources) | In the files named there | Yes |

**No model, picture or SDK library is in the repository.** Git ignores `.cache/`, the virtual environments and
`artifacts/`, where the builds go.

## Development fixtures

`scripts/setup.sh` and `scripts/setup_window.sh` download these files into `.cache/sightcircuit/assets/`.
[scripts/smoke-assets.json](scripts/smoke-assets.json) has the exact addresses and SHA-256 checksums.

| Files | Source | Use |
| --- | --- | --- |
| `MobileNetSSD_deploy.prototxt`, `MobileNetSSD_deploy.caffemodel` | [chuanqi305/MobileNet-SSD](https://github.com/chuanqi305/MobileNet-SSD/tree/bb17b6c3eef36d80be441ae8e5339be66e8e3b7a), [upstream license](https://github.com/chuanqi305/MobileNet-SSD/blob/bb17b6c3eef36d80be441ae8e5339be66e8e3b7a/LICENSE) | OpenCV CPU detector fixture |
| `dog.jpg` | [pjreddie/darknet sample data](https://github.com/pjreddie/darknet/blob/f6afaabcdf85f77e7aff2ec55c020c0e297c77f9/data/dog.jpg), [upstream license](https://github.com/pjreddie/darknet/blob/f6afaabcdf85f77e7aff2ec55c020c0e297c77f9/LICENSE) | Repeated sample-image frames for the smoke check |
| `yolox_nano.onnx` | [Megvii-BaseDetection/YOLOX release 0.1.1rc0](https://github.com/Megvii-BaseDetection/YOLOX/releases/tag/0.1.1rc0), [Apache-2.0 license](https://github.com/Megvii-BaseDetection/YOLOX/blob/0.1.1rc0/LICENSE) | 80-class COCO detector, the app's recognizer; trained on COCO, whose annotations are CC BY 4.0 |

The [seed evaluation manifest](evaluation/seed.json) names six
[darknet sample pictures](https://github.com/pjreddie/darknet/tree/f6afaabcdf85f77e7aff2ec55c020c0e297c77f9/data) by fixed
address and checksum. `scripts/evaluate_detectors.py --fetch` downloads them into `.cache/sightcircuit/evaluation/`. Their
labels are our own.

- The licence links lead to the upstream projects' notices. They do not turn a downloaded file into our own material.
- Sample videos and screenshots that we generate stay out of Git too.
- The small example for the numeric check, `datasets/mul_1.onnx`, comes with the installed ONNX Runtime package. It is not
  copied here.

## Python dependencies

| File | What it pins |
| --- | --- |
| [requirements-dev.txt](requirements-dev.txt) | PyAV, OpenCV headless, NumPy, ONNX Runtime, PySide6 Essentials and what they need |
| [requirements-replay.txt](requirements-replay.txt) | [PyAV 16.1.0](https://github.com/PyAV-Org/PyAV/tree/v16.1.0), under its [BSD 3-Clause licence](https://github.com/PyAV-Org/PyAV/blob/v16.1.0/LICENSE.txt) |
| [requirements-window.txt](requirements-window.txt) | The file above, plus NumPy, OpenCV headless, PySide6 Essentials, Shiboken and [ONNX Runtime](https://github.com/microsoft/onnxruntime) (MIT) with what it needs |

Each installed package has its own licence and notices. PyAV's ready-made packages also contain FFmpeg libraries and what
those need; their terms are in the installed package's notices. The replay window uses the MobileNet-SSD files above, and
their notices apply there too.

## Native OpenVR tools

The builds of the overlay bridge, the presence watcher and the camera probe download Valve's OpenVR SDK, at commit
`0924064316de3effbcd1acf1e309182a2deb1c05`, into `.cache/openvr`. They compile its loader from source.

- The SDK's [BSD 3-Clause
  licence](https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/LICENSE) and its
  other notices apply to that loader.
- The tools also use the JsonCpp code that comes with the SDK. Its public-domain/MIT notice stays in the downloaded
  `src/jsoncpp.cpp`.
- No source of the SDK or of JsonCpp and no compiled program is in the repository.

## MRHAND protocol header

[third_party/mrhand/handcam_proto.h](third_party/mrhand/handcam_proto.h) is an unchanged copy from
`spyjacob/steam-frame-hand-tracking` at commit `ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082`. Its
[MIT licence](third_party/mrhand/LICENSE) and [origin](third_party/mrhand/README.md) are beside it.

SightCircuit uses its layout for grey pictures in shared memory. No capture program, installer, driver or hand-tracking
model of that project is included or run. The program that produces test frames is our own and is not a camera source.

## Arcturus Vision Camera Preview SDK headers

Two public headers are unchanged copies from the SDK release at source revision
`536217ebbc0456df5db53658409b048cdd272785`:

- [AV1CameraClient.h](third_party/arcturus-camera-sdk/AV1CameraClient.h)
- [AV1CameraIPCProtocol.h](third_party/arcturus-camera-sdk/AV1CameraIPCProtocol.h)

**The SDK's agreement governs these files, not our MIT licence.** It is the [developer license
agreement](third_party/arcturus-camera-sdk/AV1CameraSDK-LICENSE.md), version 2026-11-08. The owner accepted it and got
the SDK directly from Arcturus. Its section 2 allows passing on the public headers only with the agreement and their
copyright notices, so the agreement is beside them. The folder's [README](third_party/arcturus-camera-sdk/README.md)
has their origin and checksums.

**The SDK's library, `libAV1CameraClient.a`, is not here.** Neither the repository nor CI stores or downloads it. Whoever
builds against it gets their own copy from Arcturus. The SDK's README, release manifest, CMake module, Docker build files
and examples are not copied either.

- Only two files include the headers: [tools/camera_backend_sdk.cpp](tools/camera_backend_sdk.cpp), the camera
  helper's one contact with the SDK, and [tools/camera_status_map.hpp](tools/camera_status_map.hpp), which translates
  its status codes.
- `scripts/build_camera_helper.sh --sdk DIR` links a library that you supply, on aarch64 only, into `artifacts/`. It first
  checks `DIR` against its release manifest and against these copies. CI builds only the stand-in, with `--fake`.
- Only the helper's `--export-frames` mode reads pixels, and every such run needs the owner's approval. Nothing here
  switches a camera on by default or changes a gate.
- Every camera feature built on the SDK is subject to section 3 of the agreement.

## Capture reference build dependencies

This part belongs to the [paused capture provider](docs/reference/capture-provider.md).

`scripts/build_capture_reference.sh` downloads `spyjacob/steam-frame-hand-tracking`, the project that the
[MRHAND header](#mrhand-protocol-header) comes from, at the same commit `ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082`, into
`.cache/capture-reference`, with its MIT licence. It compiles that project's `handcam_layer.cpp` and `ptgrab.cpp` for
inspection only: the results are not executable. It runs no upstream script, installs no layer and starts nothing. These
sources and programs are not in the repository.

Six patches change that source. They contain parts of it, so [its MIT licence](third_party/mrhand/LICENSE) applies to
them; [their README](patches/mrhand/README.md) has the origin and the details. A build mode applies its patch and all
earlier ones to a throw-away copy. The helper code and the test programs that it adds are our own, and only those are
run. The worker supervisor and the tools for configuration and recovery are our own too.

| Patch | What it adds | Build mode |
| --- | --- | --- |
| [0001-bounded-descriptor-transport](patches/mrhand/0001-bounded-descriptor-transport.patch) | A safe way to hand over descriptors | `--transport-fixes` |
| [0002-owned-bounded-publication](patches/mrhand/0002-owned-bounded-publication.patch) | A safe way to publish frames in shared memory | `--publication-fixes` |
| [0003-validated-image-import](patches/mrhand/0003-validated-image-import.patch) | Checks and clear ownership when an image is imported | `--import-fixes` |
| [0004-owned-gpu-resources](patches/mrhand/0004-owned-gpu-resources.patch) | Clear ownership of the GPU's objects | `--resource-fixes` |
| [0005-provider-lifetime-and-provenance](patches/mrhand/0005-provider-lifetime-and-provenance.patch) | Our own provider in place of the layer. The patch contains the upstream code that it removes | `--provider-fixes` |
| [0006-block-unleased-camera-reads](patches/mrhand/0006-block-unleased-camera-reads.patch) | A block on reading camera pictures; the provider then gives metadata only. The patch contains the text that it removes | `--provider-fixes` |

**Vulkan headers.** When the compiler finds none, this script, `scripts/build_capture_gpu_check.sh` and
`scripts/build_overlay_bridge.sh` download [Khronos Vulkan-Headers
v1.4.309](https://github.com/KhronosGroup/Vulkan-Headers/tree/952f776f6573aafbb62ea717d871cd1d6816c387) at
`952f776f6573aafbb62ea717d871cd1d6816c387` into `.cache/vulkan-headers`. The build of the camera helper can use that
copy. Its [licence
notice](https://github.com/KhronosGroup/Vulkan-Headers/blob/952f776f6573aafbb62ea717d871cd1d6816c387/LICENSE.md) and
`LICENSES` texts are kept, and each file's own Apache-2.0 or MIT notice applies. No Vulkan loader or driver is
downloaded. `scripts/build_capture_gpu_check.sh` compiles only our own code and downloads no capture source.

## Adapted MIT, BSD and Apache sources

Each row names the exact commit, the licence, what was taken and what was changed. The notices are in the files that carry
the adapted code. **Nothing is copied from AGPL or GPL sources.** The documentation cites them for facts only.

### Overlay bridge lifecycle

| Source | Licence | Taken | Changed |
| --- | --- | --- | --- |
| [JakeGreen2145/frame-testbench `native/observe.cpp`](https://github.com/JakeGreen2145/frame-testbench/blob/ea7f5109c05e56974f3ccc2e0b4af8fbf232579b/native/observe.cpp#L522-L586) at `ea7f5109c05e56974f3ccc2e0b4af8fbf232579b`, L22-L28 and L522-L586 | [MIT](https://github.com/JakeGreen2145/frame-testbench/blob/ea7f5109c05e56974f3ccc2e0b4af8fbf232579b/LICENSE), Copyright (c) 2026 Donn Green | The pattern of a saved stdout duplicate with fd 1 pointed at stderr, and a SIGALRM handler that only calls `write` and `_exit` | Rewritten in [tools/overlay_lifecycle.hpp](tools/overlay_lifecycle.hpp), which carries the notice: a caller-built JSON message swapped in with SIGALRM blocked, a torn line terminated first, per-phase and per-step re-arming, exit code 124 |

The order of connecting, first Background and then Overlay, is an idea from [coah80/framecorder `src/openvr.rs`
L11-L21](https://github.com/coah80/framecorder/blob/130840c871d3fa740fcf494f96ba046b29d76cf4/src/openvr.rs#L11-L21)
([MIT](https://github.com/coah80/framecorder/blob/130840c871d3fa740fcf494f96ba046b29d76cf4/LICENSE)) and
[Sippbox/frame-passthrough-pip `src/app/main.cpp`
L94-L110](https://github.com/Sippbox/frame-passthrough-pip/blob/babae0b9d8f1a0955207bcca3d91c4db6e2474b2/src/app/main.cpp#L94-L110)
([MIT](https://github.com/Sippbox/frame-passthrough-pip/blob/babae0b9d8f1a0955207bcca3d91c4db6e2474b2/LICENSE)). No
code was copied from either.

### Run-context sensor sampler

| Source | Licence | Taken | Changed |
| --- | --- | --- | --- |
| [JonahSimon/steam-frame-harness `frame/frame-sensors.py`](https://github.com/JonahSimon/steam-frame-harness/blob/6c16bf39780acbda28dfac41269b8fd82d97b27d/frame/frame-sensors.py) at `6c16bf39780acbda28dfac41269b8fd82d97b27d` | [MIT](https://github.com/JonahSimon/steam-frame-harness/blob/6c16bf39780acbda28dfac41269b8fd82d97b27d/LICENSE), Copyright (c) 2026 Jonah Paul Simon | Sensor discovery and sampling: thermal zones, cooling states, `max34417` power rails, cpufreq policies, GPU devfreq, battery, charger, PMIC VADC skin temperatures, `/proc/stat` load and `MemAvailable` | Ported to [sightcircuit/runtime/sensors.py](sightcircuit/runtime/sensors.py), which carries the notice: blank cells instead of -999 (and instead of 0 for a missing throttle state), Wi-Fi columns and `iw` dropped, one clock reading per row as UTC with offset and monotonic, a `root` for fake trees, bounded rows |
| [sasaken1102r/frame-perf-overlay `headset/sensors.cpp`](https://github.com/sasaken1102r/frame-perf-overlay/blob/066a5c87b4cc57a54ce60fbaea69e9fa39ae3a94/headset/sensors.cpp) at `066a5c87b4cc57a54ce60fbaea69e9fa39ae3a94` | [MIT](https://github.com/sasaken1102r/frame-perf-overlay/blob/066a5c87b4cc57a54ce60fbaea69e9fa39ae3a94/LICENSE), Copyright (c) 2026 sasaken1102r and contributors | The Frame sysfs paths, through steam-frame-harness, which names it as their source | No code from this file was copied directly; credited because the paths originate there |

### HUD geometric prediction

| Source | Licence | Taken | Changed |
| --- | --- | --- | --- |
| [DeeJanuz/vr-recorder `vr-mask.cpp`](https://github.com/DeeJanuz/vr-recorder/blob/78ab97e0700b6668978722111770b4657ec2ec92/vr-mask.cpp#L917-L977) at `78ab97e0700b6668978722111770b4657ec2ec92`, L917-L977 | [MIT](https://github.com/DeeJanuz/vr-recorder/blob/78ab97e0700b6668978722111770b4657ec2ec92/LICENSE), Copyright (c) 2026 DeeJanuz (the file has no header, so the LICENSE text is carried) | `Project()` (Sutherland-Hodgman clip against a near plane and widened side planes, then pinhole projection) and `Hull()` (monotone-chain convex hull) | Ported to Python in [sightcircuit/hud/geometry.py](sightcircuit/hud/geometry.py), which carries the LICENSE text: the pinhole uses the four `GetProjectionRaw` tangents, points arrive in eye space, and the upstream clamp at four times the larger frame dimension (L949-L952) is replaced by a check that raises |

The bridge's read-only `--headset-view-record` mode follows the list of `IVRHeadsetView` and `IVRSystem` calls in the same
file, at L1381-L1393. That code was not copied.

## Research references

Projects that we read or cite, with nothing copied from them:

- **[frame-perf-overlay](https://github.com/sasaken1102r/frame-perf-overlay/tree/066a5c87b4cc57a54ce60fbaea69e9fa39ae3a94)**
  at `066a5c87b4cc57a54ce60fbaea69e9fa39ae3a94` (MIT). The [lifecycle review](docs/lifecycle-review.md) read its
  `headset/vr_overlay.cpp` and `headset/vk_texture.cpp` for cleanup order and ways of measuring. Nothing from these
  two files is used. No claim is made about its upload speed or about the devices it works on. The paths in its
  `headset/sensors.cpp` are used in the [sampler above](#run-context-sensor-sampler).
- **The projects that the [camera reference](docs/steam-frame-camera.md) links,** such as Valve's OpenVR SDK, Arcturus's
  Spirula fork and community capture and reconstruction projects. Apart from the header, the SDK headers and the patches
  above, none of their code or programs is here. Read their licences and keep their notices before you use any of it.
- **Claims and advice of others,** given in our own words. They are not our evidence:

| Source | Licence | Used for |
| --- | --- | --- |
| danthedaniel/roommate-radar `docs/arcturus-av1.md` at `d6e8a8cbdb6c1197514e382662951231fd641941` | AGPL-3.0 | Facts about the camera service, in the [camera reference](docs/steam-frame-camera.md#third-party-camera-claims-2026-11-04) |
| coah80/framecorder `AGENTS.md` on `dev` at `0c624afb008e0f2e1e467eacae9a9206480943ba` | MIT | Advice for work on the headset, in [Frame sessions](docs/guides/frame-sessions.md#preflight-advice-from-another-frame-project-upstream-not-our-evidence) |
| Frametop/frametop `hands/README.md` and `screens/keyboard.cpp` at `adebd7d6cfc938477bf8e42a8bcb1c41a32a6f9c` | MIT | A claim about the camera's picture format, and a reference for the fallback input |
| Brobert-in-aus/cuff `docs/INTERNALS.md` at `4b7f54a8cd240f6118dd3c35e41ea0ac22afc787` | Not recorded | A report, cited only |
| nicolas-riera/Quest1-SteamOS `docs/passthrough.md` at `4e2a7decc8434acb6cec4e6ba2d089c336faedad` | Not recorded | A report, cited only |

`screens/keyboard.cpp`, the last two sources and some public issues are cited in the archived plan of
[7 November 2026](docs/history/live-capture-2026-11-07.md).
