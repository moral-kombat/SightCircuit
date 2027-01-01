# Steam Frame and Arcturus camera integration

How a program can get camera pictures on the headset, what each way gives, and what has been measured. Read this
before you change the camera helper or look at another way to read the cameras.

Two pictures are easy to mix up:

- **The cameras** picture the room, before the headset adds its own display. So our boxes should not be in their
  pictures, says our [review of the SDK](history/2026-11-09-arcturus-sdk-input-review.md). No run has shown it yet:
  [acceptance row G8](live-capture.md#what-the-open-rows-ask) asks for it. SightCircuit reads the [Arcturus Vision
  Camera](https://arcturus.vision/), by its maker's description an add-on with two colour cameras for the headset's
  front port. The headset's built-in cameras are others.
- **The SteamVR mirror** is what SteamVR shows, our own panel included.

**Measured** on this page means measured on our headset, with the record's E number. What a vendor or another
project says is marked as theirs. The date or version of a source does not show that it works on a newer system.

<a id="what-the-available-sources-establish"></a>
<a id="project-device-results"></a>

## Ways to get a picture

| Way | What it gives | State here |
| --- | --- | --- |
| [Arcturus camera SDK](#arcturus-camera-preview-sdk) | Raw frames from both cameras of the Arcturus Vision Camera | **The live input** since 16 November 2026. SightCircuit reads the left camera |
| SteamVR mirror, `/dev/video99` | The finished picture, with our own panel in it ([E18](evidence/e018.md)) | Worked in short recognition runs ([E48](evidence/e048.md), [E81](evidence/e081.md)). Now a diagnostic |
| [Valve's public OpenVR camera interface](#valves-documented-application-interface) | RGBA frames | Gave no frame here and turned passthrough black ([E3](evidence/e003.md)) |
| A Vulkan layer inside SteamVR | The buffers the headset shares internally | [Paused](reference/capture-provider.md). Ours loaded and read metadata only ([E65](evidence/e065.md)) |

**Do not run the public camera probe again unchanged.** The [headset guide](on-device.md#then-verify-camera-access)
has the rule.

<a id="arcturus-camera-preview-sdk-2026-11-09"></a>

## Arcturus Camera Preview SDK

This is the vendor's library, given under a developer agreement. It is not a public interface. The owner accepted
the agreement, version 2026-11-08, and got the SDK from the vendor.

- **What is in the repository:** two public headers and the agreement, in
  [`third_party/arcturus-camera-sdk/`](../third_party/arcturus-camera-sdk/README.md), with pinned checksums. The
  library itself is never committed, downloaded or linked in CI.
- **One program at a time** can connect to the camera service.
- **What it hands over:** raw DMA-BUF buffers in NV12 or P010, possibly compressed. With each come the format, plane
  layout, exposure times, lens data, transforms and pose.
- **Camera controls** are shared. A change would affect every program that uses the cameras. SightCircuit changes
  none.
- **Frames are refused** until the owner switches on developer camera access in Camera Switch.
- **The agreement has duties** for camera data. They apply to SightCircuit as soon as it uses the SDK. The folder's
  README lists them.

The [helper reference](reference/camera-helper.md) says how SightCircuit uses the SDK. The
[probe guide](guides/camera-probe.md) says how to check the camera without reading a picture.

### What our own runs measured

| Subject | Result | Record |
| --- | --- | --- |
| Format | NV12, 8 bit, compressed (Qualcomm UBWC), 2464 by 2464 pixels for each camera, two planes | [E97](evidence/e097.md) |
| Rate | 60 sets a second. The two pictures of a set are less than a microsecond apart. In runs of the app the helper was given 47 to 59 a second while the box pictures went as copies, and 31 to 34 with the other ways; why is not known | [E97](evidence/e097.md), [E124](evidence/e124.md) |
| Reading the pixels | Only through the GPU: a compressed buffer cannot be read as plain NV12. The driver refused our first way to import it and accepts the second | [E98](evidence/e098.md), [E99](evidence/e099.md) |
| Orientation | The picture must be turned 90 degrees before detection | [E103](evidence/e103.md), [E105](evidence/e105.md) |
| Exposure times | Ahead of the headset's own clock, so far by anything from 0.08 to 5.9 seconds. The gap differs from one start of the headset to the next and seems to grow while it runs. No delay can be worked out from these times | [E102](evidence/e102.md), [E107](evidence/e107.md), [E113](evidence/e113.md) |
| Camera light | The camera service turns on a white LED while a program reads frames. SightCircuit does not touch it | [E97](evidence/e097.md) |
| Headset taken off | Frames still came until the run ended, 6.3 seconds after SteamVR had noticed. What happens later is not known | [E100](evidence/e100.md) |
| Passthrough | Unchanged in these runs, by the wearer's reports | [E96](evidence/e096.md), [E97](evidence/e097.md), [E99](evidence/e099.md) |
| The service's socket | Not always there. An update of the Arcturus application took it away until the application was opened again. A crash of the headset's tracking service took it away too. Without it no camera run can start | [E95](evidence/e095.md), [E104](evidence/e104.md), [E111](evidence/e111.md) |

## Valve's documented application interface

OpenVR has a public camera interface for applications. It did not work on this headset. This section is for a test
after something has really changed. Valve's [header][openvr-api] and [sample][openvr-sample] show this order:

1. Start OpenVR and get `vr::VRTrackedCamera()`. The sample asks for the headset with
   `vr::k_unTrackedDeviceIndex_Hmd`.
2. Call `HasCamera`, then `GetCameraFrameSize` for the frame type you want. Check every error. A true `HasCamera`
   alone proves nothing.
3. Read the lens data with `GetCameraIntrinsics` and `GetCameraProjection`. Read the number of cameras and their
   layout; do not assume a stereo pair ([Valve's geometry example][openvr-geometry]).
4. Open the shared stream with `AcquireVideoStreamingService`. Use the buffer size that `GetCameraFrameSize` gave,
   not one you worked out. A handle alone proves nothing either: ours was refused at the next call
   ([E3](evidence/e003.md)).
5. Ask for frames with `GetVideoStreamFrameBuffer`, about every 16 ms. Pass
   `sizeof(vr::CameraVideoStreamFrameHeader_t)` as the header size. Read the header first and compare
   `nFrameSequence`, so that you do not copy the same frame twice.
6. Close the stream with `ReleaseVideoStreamingService` on every way out, errors included. The OpenGL way also
   needs `ReleaseVideoStreamTextureGL`.

What is easy to get wrong:

- Frames for the CPU are **RGBA, four bytes a pixel**. A detector that wants BGR or RGB needs a conversion.
- There is no documented way to choose the colour or the monochrome cameras. `AcquireVideoStreamingService` takes a
  device number, and `nCameraIndex` in the lens calls is not documented as a choice of camera.
- [Layout flags][openvr-layout] say whether the frame is mono or stereo and how two pictures are packed. In the
  maximum-undistorted type, zero alpha marks a pixel that is not valid.
- The [frame header][openvr-frame] gives the middle of the exposure in **ticks of the host**. These are not
  milliseconds, seconds or Unix time.
- [`NoFrameAvailable`][openvr-errors] is normal at the start and after the headset was idle. Treat it differently
  from a wrong device, size, handle or connection.
- [`IVRCameraComponent_003`][openvr-driver] is for makers of drivers, not for applications.

<a id="steam-frame-observations-from-community-code"></a>
<a id="public-api-and-camera-ownership"></a>
<a id="experimental-live-capture"></a>
<a id="third-party-camera-claims-2026-11-04"></a>
<a id="community-references-selected-for-follow-up-2026-10-16"></a>
<a id="1-spyjacob-arcturus-live-capture-and-hand-tracking"></a>
<a id="3-frametop-built-in-camera-research-and-related-leads"></a>

## What other projects report

**These are other people's claims, each about the version linked.** The last column says what we saw. Before you use
code from one of them, pin its current version and record the licence in [THIRD_PARTY.md](../THIRD_PARTY.md).

| Claim | Source | On our headset |
| --- | --- | --- |
| OpenVR gives a camera handle, but no frame size and no lens data | [spyjacob][hand-findings] | The same ([E3](evidence/e003.md)) |
| `/dev/video99` is the finished mirror. XRService, the headset's tracking service, owns the real camera devices | [spyjacob][hand-findings] | The mirror: yes ([E18](evidence/e018.md)). The rest was not checked |
| The camera buffers are 2464 by 2464 NV12, compressed, at 60 a second | [spyjacob][hand-report] | The same through the SDK ([E97](evidence/e097.md)) |
| The colour picture is 10 bit and not compressed | [Frametop][frametop-buffer] | Not what the SDK gives us ([E97](evidence/e097.md)) |
| It is 10 bit and compressed (TP10 UBWC), and plain 8 bit for about a second while SteamVR starts | [roommate-radar][radar-buffer] | Not what the SDK gives us ([E97](evidence/e097.md)) |
| While the Arcturus service has the colour cameras, XRService closes its own passthrough. Its log lines say `[ExternalCameraOwnership]` | [roommate-radar][radar] | The log shows the request; the wearer still saw colour ([E96](evidence/e096.md)) |
| The service sends frames through `/tmp/av1_external_camera_provider.sock`. The file `/tmp/passthrough_camera.lock` keeps a second service out | [roommate-radar][radar] | The socket: yes ([E104](evidence/e104.md), [E111](evidence/e111.md)). Only the SDK connects to it |
| The colour cameras [pause when the headset comes off][radar-presence] and [when a game starts][radar-game] | roommate-radar | Our reader still got frames with the headset off ([E100](evidence/e100.md)). The game case was not checked |
| The numbers of the video devices change when the colour module is attached | [roommate-radar][radar-nodes] | Not checked. Find a device by what it is, not by its number |

- **roommate-radar is under AGPL-3.0.** Its facts are given here in our own words. Nothing is copied from it.
- **Nobody describes a signal that says a buffer is complete** (a producer fence) for the way through the Vulkan
  layer. A fence on the reader's side does not give it.
- **spyjacob's layer** hands the buffers from SteamVR's compositor to a program that [writes small grey
  pictures][hand-capture], commonly 640 by 640, into `/dev/shm/mrhand-pt`. There is no colour. Which camera a picture
  belongs to, and when it is complete, are guesses. Its [times][hand-timebase] say when a picture was seen, not when
  it was taken, and [what is missing][hand-timing] is listed. The author also reports that detection slowed down and
  that passthrough showed faults. The [format][hand-protocol] is in the pinned source.
- **Frametop's `ft-camd`** passes on the four infrared tracking cameras. It needs the rights `CAP_SYS_PTRACE`,
  `CAP_PERFMON` and `CAP_DAC_READ_SEARCH`. [Its page][frametop] reports trouble with colour, lens data and waking up.
- **[Frame Passthrough Shortcuts][source-switch]** switches between colour and monochrome cameras through private
  interfaces. It gives no frames.
- **[Arcturus's own applications][arcturus-apps], [Splat Workshop][splat-workshop] and [Spirula][spirula]** make
  recordings or work with them. They show no way for another program to get live frames.

<a id="arcturus-developer-page-2026-11-07"></a>

## Showing passthrough behind an application

Arcturus's [page for developers][arcturus-developers] describes this other direction: an application draws, and the
real room shows behind it. We read the page on 7 November 2026 and have run nothing from it.

- It uses OpenXR's alpha blending. The page covers Unity, Unreal Engine 5.8 and plain OpenXR.
- In plain OpenXR, a program picks a swapchain format with alpha and checks `xrEnumerateEnvironmentBlendModes`. It
  then sets `XR_ENVIRONMENT_BLEND_MODE_ALPHA_BLEND` in `XrFrameEndInfo` before `xrEndFrame`. If the picture's colours
  are not premultiplied, it also sets `XR_COMPOSITION_LAYER_UNPREMULTIPLIED_ALPHA_BIT`.
- There are two samples of 14 September 2026, one for Unity and one in C++ with Vulkan. Both are under MIT and marked as
  a development build.
- It works only for applications that run on the headset, not for games streamed from a PC.
- **It gives no camera frames.** At that time the page said that no direct camera interface was available. The SDK
  above came two days later.
- What such an application draws would also appear in the mirror, like our panel.

It is the way to look at if showing our panel through SteamVR's overlay turns out to be unreliable. It would replace
the bridge, not repair it. The samples would first need a pinned version, checksums and a recorded licence.

## Calibration, spatial labels and Gaussian splats

This work is deferred. A box in a flat picture does not say where an object is in the room.

- **A label fixed in the room** would need the lens data, the position of the camera on the headset, the time of the
  picture, the matching position of the head, and depth.
- **Splats** are rebuilt from recordings, not from a live picture. [Splat Workshop][splat-workshop] says that an
  Arcturus `*_stereo.mp4` file holds two video tracks with lens and position data. It uses [Spirula][spirula] and a
  [list of calibrated cameras][spirula-manifest].
- **Keep the original recordings with all their data** for that. Our generated test clips do not have this format.
- A community recorder works differently: [continuous video from one tracking camera and separate stereo
  pictures][hand-recorder].

<a id="implementation-sequence-and-remaining-checks"></a>

What comes next is in [current work](live-capture.md#current-work-order). The first research, with more links, is in
two dated pages: [October and early November](history/2026-11-07-camera-research.md) and
[the review of the SDK](history/2026-11-09-arcturus-sdk-input-review.md).

[openvr-api]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/headers/openvr.h#L4919
[openvr-sample]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/samples/tracked_camera_openvr_sample/tracked_camera_openvr_sample.cpp#L349
[openvr-geometry]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/samples/hmd_opencv_sandbox/opencv_process.cpp#L81
[openvr-layout]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/headers/openvr.h#L2073
[openvr-frame]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/headers/openvr.h#L2102
[openvr-errors]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/headers/openvr.h#L2052
[openvr-driver]: https://github.com/ValveSoftware/openvr/blob/0924064316de3effbcd1acf1e309182a2deb1c05/headers/openvr_driver.h#L3168
[hand-findings]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/FINDINGS.md#L6-L20
[hand-report]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/REPORT.md#L26-L48
[hand-capture]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/capture/ptgrab.cpp
[hand-protocol]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/capture/handcam_proto.h#L30-L44
[hand-timebase]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/REPORT.md#L116-L117
[hand-timing]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/REPORT.md#L174-L180
[hand-recorder]: https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/FINDINGS.md#L23-L34
[radar]: https://github.com/danthedaniel/roommate-radar/blob/d6e8a8cbdb6c1197514e382662951231fd641941/docs/arcturus-av1.md#L62-L127
[radar-buffer]: https://github.com/danthedaniel/roommate-radar/blob/d6e8a8cbdb6c1197514e382662951231fd641941/docs/arcturus-av1.md#L80-L95
[radar-presence]: https://github.com/danthedaniel/roommate-radar/blob/d6e8a8cbdb6c1197514e382662951231fd641941/docs/arcturus-av1.md#L75-L76
[radar-game]: https://github.com/danthedaniel/roommate-radar/blob/d6e8a8cbdb6c1197514e382662951231fd641941/docs/arcturus-av1.md#L219-L220
[radar-nodes]: https://github.com/danthedaniel/roommate-radar/blob/d6e8a8cbdb6c1197514e382662951231fd641941/docs/arcturus-av1.md#L64-L71
[frametop]: https://github.com/Frametop/frametop/blob/adebd7d6cfc938477bf8e42a8bcb1c41a32a6f9c/hands/README.md
[frametop-buffer]: https://github.com/Frametop/frametop/blob/adebd7d6cfc938477bf8e42a8bcb1c41a32a6f9c/hands/README.md#L81
[source-switch]: https://github.com/KominoVR/frame-passthrough-shortcuts/blob/032841dcde61059b25d33a487bf202a30fbf58f1/src/openvr_camera_source.cpp#L29-L117
[splat-workshop]: https://github.com/thunderheronight/splat-workshop/blob/a4ef32f28aab0b8372c09a8c221ef0f59bfeff4a/README.md
[spirula]: https://github.com/arcturus-vision/spirula-studio/blob/069fb5e489fb81c4c8d04b515330851ab88c7965/README.md
[spirula-manifest]: https://github.com/arcturus-vision/spirula-studio/blob/069fb5e489fb81c4c8d04b515330851ab88c7965/src/sfm/README.md#L300
[arcturus-apps]: https://arcturus.vision/apps
[arcturus-developers]: https://arcturus.vision/developers
