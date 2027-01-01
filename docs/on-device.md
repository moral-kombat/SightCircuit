<a id="continue-development-on-steam-frame"></a>

# Work on Steam Frame

How to run a command on the headset: check that your terminal is on the headset, or open one there. Then
take a read-only inventory and choose a guide.

**Camera runs and displayed steps are stopped between sessions.** Only the owner's click at the start of
a session reopens them ([current work](live-capture.md#current-work-order)). One exception: in [the app
opened from its icon](guides/camera-hud.md#the-app-from-its-icon), which is installed on the headset, the
wearer's press on Start approves that one run. A guide is a procedure, not a permission.

## Confirm where commands run

A browser on the headset can show a cloud session, another computer's terminal or a container. Its
commands then run there, not on the headset. Opening a chat on the headset does not move that chat's
commands to it.

Use a terminal on the headset, or a session already connected to it, such as the
[Frame manager's](glossary.md#people-and-sessions). If you are not sure, run the
[inventory](#run-the-device-inventory-first): it tells you which machine you are on.

<a id="starting-with-only-a-browser"></a>

## Get a terminal on the headset

**If a browser on the headset is all you have,** you cannot run these commands from it. A web page does not
reach SteamVR or the camera, and a cloud session cannot reach a headset on a home network by itself. You
need one of these:

- a terminal app on the headset's own desktop, such as Konsole;
- another computer on the same network, connected to the headset over SSH.

To connect over SSH:

1. On the headset, open **Steam Settings → System → Enable Developer Mode**.
2. Open the **Developer** settings and choose **Set User Password**. Type the password on the headset. Never
   put it in a chat or a committed file.
3. Read the headset's address under **Steam Settings → Internet**.
4. On the other computer, open a terminal and connect. Put the address in place of `<FRAME_IP>`:

   ```bash
   ssh steamos@<FRAME_IP>
   ```

If it asks for a password, use the one from step 2. From then on, what you type runs on the headset.

These menu names come from [community instructions][frame-ssh] and can change. If yours differ, follow
[Valve's setup page][valve-setup]. None of this needs a change to the system's protections or a restart of
SteamVR. No script here turns on developer access for you.

### Verify independent SSH access

Some work needs a terminal that stays usable when the headset's own screen does not. Check it from the
**other computer**, not from the headset:

```bash
ssh -o ConnectTimeout=10 steamos@<FRAME_IP> 'hostname && id -un'
```

Expect two names: `frame` and `steamos`. The command only reads them.

If it fails, leave the headset as it is and repair the connection before you start work that needs this
terminal. If it works, that still does not prove that a stuck SteamVR service can be restored.

**Tasks an agent may never run**, such as restarting SteamVR, need this terminal. A person runs them from the
other computer, after a separate review and approval.

## Obtain the repository

If there is no checkout yet, clone one into a folder of your own:

```bash
git clone https://github.com/moral-kombat/SightCircuit.git sightcircuit
cd sightcircuit
```

If there is one, use it and keep its local changes. Make no separate Git worktree unless somebody asks for
one. Update a clean `main` with `git pull --ff-only`. Never reset local work.

**On the project's headset every pull and every build needs the owner's word** ([current
work](live-capture.md#current-work-order)). Do not update a checkout that was prepared for a session, unless
the [plan](live-capture.md#what-comes-next) says so, as it does for the next session. A displayed run is
refused at any commit but the one that its record and its manifest name. So a new manifest and new records
follow.

## Run the device inventory first

It needs only Python 3, not the project's environment:

```bash
python3 scripts/device_check.py
```

It prints JSON: the machine, the system and its build, the Python version, the tools it found, the state of
the SteamVR service, the names of camera devices and whether there is a render node. It opens no camera,
starts nothing, changes nothing, and prints no credentials or environment values.

- **On the headset** `machine` is `aarch64` and `os` names SteamOS ([E1](evidence/e001.md)). Anything else
  means that your terminal is somewhere else.
- **A missing tool or service** may only mean that the terminal is isolated, for example in a container.
- **A camera device in the list** does not prove that the camera or the GPU can be used.

The [development page](development.md#prerequisites) has the tested Python versions.

## Then verify camera access

The camera is an add-on, the Arcturus Vision Camera. SightCircuit reads it with its own camera helper,
which works on the headset ([E99](evidence/e099.md)). The [probe guide](guides/camera-probe.md) checks
that access without reading a picture.

On a headset that is new to you, first check in the [Arcturus Camera application][arcturus-camera] that the
live view and recording work. The vendor has [instructions][arcturus-howto]. Finished recordings are useful
for the [replay guide](guides/replay.md).

**On the project's headset only the owner opens that application.** Opening it also installs an update that
is waiting. After that, no camera run of ours may start until the application has been [closed for five
minutes](live-capture.md#the-running-program-2026-12-22) and the owner says that the view looks normal. If
an update was installed, [four checks](guides/camera-hud.md#after-an-update) come first as well.

<a id="confirmed-public-probe-result"></a>

**Do not run the old OpenVR camera probe, `sightcircuit-camera-probe`, again unchanged.** It is not the [camera
probe](guides/camera-probe.md) of our own helper. The old probe returned no frames, and the passthrough view went
black while it ran ([E3](evidence/e003.md)). A new test needs a real change first, such as a new runtime. The program
makes no OpenVR call without an explicit flag. Its [old
procedure](reference/capture-device-checks.md#advanced-probe-only-for-a-deliberate-future-retest) is kept.

## Choose one guide

Read a guide's requirements and expected results before its first command. The
[index](README.md#use-steam-frame) lists every guide. The usual ones:

- [Replay a recording](guides/replay.md): inspect and label a finished video. No camera.
- [Frame sessions](guides/frame-sessions.md): the checks an agent may run, and how to record what the wearer
  saw.
- [Camera recognition](guides/camera-recognize.md) and its [window](guides/camera-guide.md): the camera is on,
  nothing is shown in the headset.
- [Camera HUD](guides/camera-hud.md): boxes in the wearer's view. The [box check](guides/box-check.md)
  measures how well they sit. Each check needs the owner's click for it.
- [Paused capture track](reference/capture-device-checks.md): its build checks, kept for reference.

## Earlier section links

<details>
<summary>Older links to this page lead here</summary>

Replay:

- <a id="prepare-a-recording-for-replay"></a>[Prepare a recording for replay](guides/replay.md#prepare-a-recording-for-replay)
- <a id="proposed-recording-growth-test"></a>[Proposed recording growth test](history/device-handoffs.md#proposed-recording-growth-test)
- <a id="decode-one-recorded-video-track"></a>[Decode one recorded video track](guides/replay.md#decode-one-recorded-video-track)
- <a id="open-the-annotated-replay-window"></a>[Open the annotated replay window](guides/replay.md#open-the-annotated-replay-window)

SteamVR mirror:

- <a id="check-an-existing-steamvr-mirror"></a>[Check an existing SteamVR mirror](guides/mirror-recognition.md#check-an-existing-steamvr-mirror)
- <a id="run-recognition-on-the-saved-mirror-image"></a>[Run recognition on the saved mirror image](guides/mirror-recognition.md#run-recognition-on-the-saved-mirror-image)
- <a id="run-bounded-recognition-from-the-mirror"></a>[Run bounded recognition from the mirror](guides/mirror-recognition.md#run-bounded-recognition-from-the-mirror)
- <a id="compare-detectors-on-frame-stills"></a>[Compare detectors on Frame stills](guides/mirror-recognition.md#compare-detectors-on-frame-stills)
- <a id="check-whether-the-vr-panel-appears-in-mirror-input"></a>[Check whether the VR panel appears in mirror input](guides/mirror-recognition.md#check-whether-the-vr-panel-appears-in-mirror-input)

Sessions and the agent:

- <a id="record-headset-observations-for-a-run"></a>[Record headset observations for a run](guides/frame-sessions.md#record-headset-observations-for-a-run)
- <a id="run-automated-checks-with-an-on-device-agent"></a>[Run automated checks with an on-device agent](guides/frame-sessions.md#run-automated-checks-with-an-on-device-agent)
- <a id="preflight-advice-from-another-frame-project-upstream-not-our-evidence"></a>[Preflight advice from another Frame project](guides/frame-sessions.md#preflight-advice-from-another-frame-project-upstream-not-our-evidence)
- <a id="context-for-a-new-development-session"></a>[Start a new session](execution-prompt.md), or the [earlier prompt](history/device-handoffs.md#context-for-a-new-development-session)

HUD checkpoint, retired:

- <a id="measure-the-observers-scene-precondition-on-saved-stills"></a>[Measure the observer's scene precondition on saved stills](guides/hud-checkpoint.md#measure-the-observers-scene-precondition-on-saved-stills)
- <a id="bounded-edge-hud-calibration-checkpoint"></a>[Bounded edge HUD calibration checkpoint](guides/hud-checkpoint.md#bounded-edge-hud-calibration-checkpoint)
- <a id="before-the-device-run"></a>[Before the device run](guides/hud-checkpoint.md#before-the-device-run)
- <a id="approved-run"></a>[Approved run](guides/hud-checkpoint.md#approved-run)
- <a id="reading-the-result"></a>[Reading the result](guides/hud-checkpoint.md#reading-the-result)

Capture track, paused:

- <a id="check-native-capture-prerequisites"></a>[Check native capture prerequisites](reference/capture-device-checks.md#check-native-capture-prerequisites)
- <a id="build-the-capture-reference-without-activation"></a>[Build the capture reference without activation](reference/capture-device-checks.md#build-the-capture-reference-without-activation)
- <a id="test-the-transport-adaptation-without-capture"></a>[Test the transport adaptation without capture](reference/capture-device-checks.md#test-the-transport-adaptation-without-capture)
- <a id="test-owned-publication-without-capture"></a>[Test owned publication without capture](reference/capture-device-checks.md#test-owned-publication-without-capture)
- <a id="query-vulkan-capture-capabilities"></a>[Query Vulkan capture capabilities](reference/capture-device-checks.md#query-vulkan-capture-capabilities)
- <a id="test-import-ownership-without-capture"></a>[Test import ownership without capture](reference/capture-device-checks.md#test-import-ownership-without-capture)
- <a id="test-gpu-resource-ownership-without-capture"></a>[Test GPU resource ownership without capture](reference/capture-device-checks.md#test-gpu-resource-ownership-without-capture)
- <a id="test-the-watchdog-and-provider-without-capture"></a>[Test the watchdog and provider without capture](reference/capture-device-checks.md#test-the-watchdog-and-provider-without-capture)
- <a id="test-metadata-only-inspection-without-capture"></a>[Test metadata-only inspection without capture](reference/capture-device-checks.md#test-metadata-only-inspection-without-capture)
- <a id="check-existing-luma-shared-memory"></a>[Check existing luma shared memory](reference/capture-device-checks.md#check-existing-luma-shared-memory)
- <a id="advanced-probe-only-for-a-deliberate-future-retest"></a>[Advanced probe, only for a deliberate future retest](reference/capture-device-checks.md#advanced-probe-only-for-a-deliberate-future-retest)
- <a id="deployment-preflight-and-command-shape-not-authorized"></a>[Deployment preflight and command shape (not authorized)](history/device-handoffs.md#deployment-preflight-and-command-shape-not-authorized)

Older trials, history:

- <a id="prepare-the-metadata-layer-trial"></a>[Prepare the metadata-layer trial](history/capture-trials.md#prepare-the-metadata-layer-trial)
- <a id="run-the-bounded-metadata-layer-trial"></a>[Run the bounded metadata-layer trial](history/capture-trials.md#run-the-bounded-metadata-layer-trial)
- <a id="read-the-service-failure-window"></a>[Read the service failure window](history/capture-trials.md#read-the-service-failure-window)
- <a id="inspect-the-service-relationships-without-restarting"></a>[Inspect the service relationships without restarting](history/capture-trials.md#inspect-the-service-relationships-without-restarting)
- <a id="read-the-platform-launcher-definitions"></a>[Read the platform launcher definitions](history/capture-trials.md#read-the-platform-launcher-definitions)
- <a id="check-runtime-liveness-without-restarting"></a>[Check runtime liveness without restarting](history/capture-trials.md#check-runtime-liveness-without-restarting)
- <a id="service-only-recovery-rehearsal-result"></a>[Service-only recovery rehearsal result](history/capture-trials.md#service-only-recovery-rehearsal-result)
- <a id="prepared-platform-session-test"></a>[Prepared platform session test](history/capture-trials.md#prepared-platform-session-test)
- <a id="prepared-metadata-session-trial"></a>[Prepared metadata session trial](history/capture-trials.md#prepared-metadata-session-trial)

</details>

[valve-setup]: https://partner.steamgames.com/doc/steamhardware/steamframe/setup
[frame-ssh]: https://github.com/thunderheronight/splat-workshop/blob/a4ef32f28aab0b8372c09a8c221ef0f59bfeff4a/README.md#ssh-access-to-the-frame
[arcturus-camera]: https://store.steampowered.com/app/4103250
[arcturus-howto]: https://arcturus.vision/howto
