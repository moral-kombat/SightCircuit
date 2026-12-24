# Probe the Arcturus camera SDK without reading a pixel (Phase A and Phase B)

This page is for the Frame manager, the agent session on the headset, with the owner wearing it. It
holds two things:

- **Two short probes of the camera service.** They show whether the service answers and delivers frame
  sets. They read no picture.
- **[Preparation](#preparation).** How to build the camera helper on the headset and check the build.
  Other guides link to it.

**What may be run now.** No probe. Both use the camera service, so they are stopped like every camera
run. Only the owner's click at the start of a session reopens them, and only if the text of the click
names the probe ([the rules of a session](../live-capture.md#the-running-program-2026-12-22)). This page is
a procedure, not an approval.

**When to use a probe.** When the camera path fails and you need to know where. It is not part of the
current route. After an update of SteamOS, SteamVR, Mesa or the Arcturus application,
[four checks](camera-hud.md#the-operators-rebuild) come before any other camera run, a probe included. The last
of them is the [10-second camera check](camera-recognize.md#the-10-second-camera-check).

| Probe | What the helper does | Its frame reader |
| --- | --- | --- |
| Phase A, `--hello` | Connects, reads the camera's control state once, disconnects | Never on |
| Phase B, `--probe-frames` | The same. It also reads the format, timestamps and validity flags of a few frame sets, then the control state again | On for at most 10 seconds |

Both have worked on the headset with the view unchanged ([E96](../evidence/e096.md),
[E97](../evidence/e097.md)). The last run was a Phase B on 7 December 2026 ([E115](../evidence/e115.md)).

The program is `sightcircuit-camera-helper`. `camera_probe` is something else: an older OpenVR program.
The view went black while it ran ([E3](../evidence/e003.md)), and no agent ever runs it.

## What this guide does not authorise

A probe reads no pixel and saves no image. It changes no camera control and no LED, and never asks for
exclusive control of the cameras. It makes no OpenVR call, and it starts, stops or restarts no service.
Of the camera's calibration it prints only the size and a checksum. The helper writes one empty lock
file, `sightcircuit-camera-helper.lock` in `$XDG_RUNTIME_DIR`, and leaves it there.

This page does not allow:

- reading pixels, or recognising objects;
- changing a camera control, an LED or the control of the cameras by some other means during a probe;
- another SightCircuit program, or another step on the headset, at the same time;
- a probe from a cloud session, or by the guarded agent's task runner. The Frame manager or the owner runs
  it at a terminal, with the owner present;
- copying the SDK directory, its Client Library or the linked helper into the repository or off the
  headset;
- another run after the view has changed. What happens then is the owner's decision.

<a id="the-owners-rules-for-the-probes-2026-11-09"></a>

## The owner's rules for the probes

- **The view.** Any change of the view that the wearer sees during the run, or in the 10 seconds after it,
  counts: grey, frozen, black, stuttering, or a shift of colour. One such change stops every camera run and
  displayed step until the owner reopens them. Only a kill of the headset's tracking service is handled differently, by
  [rule 4](../live-capture.md#the-running-program-2026-12-22) of a session.
- **What may be saved and published** is on the [scope page](../poc-scope.md#what-may-be-shown). Never a picture or
  calibration data.
- **The red camera LED** is left alone.
- **The gates** stay closed. The probes are uses outside the gate for live input.
- **The compiler** for the helper is the headset's own.

All but the last are on the [scope page](../poc-scope.md#architecture-decisions-2026-11-07).

<a id="the-agreements-terms-that-bind-the-operator"></a>

## What the SDK agreement asks of a run

The [developer agreement](../../third_party/arcturus-camera-sdk/AV1CameraSDK-LICENSE.md), version
2026-11-08, applies to every run, tests included.

- **The wearer knows what the camera does** (section 3.1). Before each run they are told what the helper will
  do, in the words of its own notice. They type the `yes` themselves, or hear you read the notice before you
  type it.
- **The red camera LED** stays as the service has it. You write down its state before, during and after the
  run.
- **Processing stops when the headset comes off** (section 3.2). A probe processes no image. If the headset
  comes off during Phase B, the helper goes on reading metadata to its time limit. Its notice says so.
- **Camera Data** (sections 1 and 3.2). The helper's records hold none, and `camera_data_fields` is empty.
  What you save or publish still falls under the owner's rule above.
- **No private camera interface** (section 3). The helper reaches the cameras only through the SDK.
- **The Client Library is never passed on** (section 2). The SDK directory stays outside the checkout. The
  linked helper stays in the ignored `artifacts/` folder on the headset.

## Preparation

Nothing here opens the camera, so it is not stopped while camera runs are. **Each pull and each build on the
headset needs the owner's word.** You need:

- a clean checkout at the approved revision;
- the SDK release directory on the headset, outside the checkout. It is a copy from Arcturus, never changed
  and never committed. It must be the release this repository pins: source revision `536217eb…`, agreement
  version 2026-11-08 ([the vendored headers](../../third_party/arcturus-camera-sdk/README.md)).

The commands use the usual checkout, `$HOME/sightcircuit`. To build in another one, go there instead.

1. **Check the SDK directory.** Put its path in place of `DIR`:

   ```bash
   cd "$HOME/sightcircuit"
   bash scripts/build_camera_helper.sh --sdk DIR --check-sdk
   ```

   Expect `SDK verified: source_revision …, agreement_version …; headers match the vendored copies.` and
   then `--check-sdk: stopping before any compile. Nothing was built.`

   A line that starts with `refused:` names what is wrong: a missing file, a wrong checksum, a different
   header, or a directory inside the checkout. Fix the directory, never the checkout.

2. **Build the helper.** This works on the headset only (aarch64) and takes about 7 seconds:

   ```bash
   cd "$HOME/sightcircuit"
   test -z "$(git status --porcelain)"
   bash scripts/build_camera_helper.sh --sdk DIR
   ```

   Expect `Built …/artifacts/camera-helper/sightcircuit-camera-helper`, and a reminder that the helper and
   the library are never committed, uploaded or shared. `build-report.json` beside the helper records the
   SDK release, the checksums of its files, the compiler, the commit and whether the tree was dirty. The
   [helper reference](../reference/camera-helper-build.md#build) says what the script checks.

   **Build again** if the helper comes from an earlier revision, unless nothing that it is built from has
   changed since. Every command that exports frames refuses a helper with another camera contract by name
   (`contract_digest_mismatch`). For the two probes nothing makes that comparison, so there the rebuild is
   the only protection. For a displayed run the same rule holds for [all three
   programs](camera-hud.md#the-operators-rebuild).

3. **Ask the helper what it is.** This connects to nothing:

   ```bash
   cd "$HOME/sightcircuit"
   artifacts/camera-helper/sightcircuit-camera-helper --describe
   git rev-parse HEAD
   grep kContractDigest tools/camera_export_protocol.hpp
   ```

   | Field | Must be |
   | --- | --- |
   | `event` | `describe` |
   | `backend` | `sdk`. If it says `fake`, stop: that is the test build |
   | `build_commit` | What `git rev-parse HEAD` prints, or an earlier commit if nothing that the helper is built from has changed since |
   | `build_dirty` | `false` |
   | `contract_digest` | The value of `kContractDigest` |
   | `sdk_release` | The pinned source revision and agreement version |

   If one of them differs, the helper is not this checkout's build. Rebuild it before any manifest is
   written and before any run.

4. **Run the offline tests.** They use a fake helper, open no camera and need no `.venv-replay`. On the headset
   give each module a command of its own: `python3 -m unittest tests.test_camera_helper`, then
   `python3 -m unittest tests.test_camera_helper_boundaries`. The other
   [rules for offline tests](camera-hud.md#the-operators-rebuild) hold there too. On any other machine one
   command runs both:

   ```bash
   cd "$HOME/sightcircuit"
   python3 -m unittest tests.test_camera_helper tests.test_camera_helper_boundaries
   ```

   Expect `OK`. If a test fails, stop: nobody runs the linked helper until a coder has seen the output.

<a id="preconditions"></a>

## Before a probe

Check all of this first:

- **The owner's word.** The session's click names this probe.
- **The camera service is there.** It listens on the socket `/tmp/av1_external_camera_provider.sock`.
  Without it the helper ends `provider_unreachable`. A recognition command then reports `helper_ended_early`,
  `sdk_error`. After a restart of the headset the socket may appear only once the headset is put on
  ([E107](../evidence/e107.md)).
- **If the service is missing, only the owner acts.** They open the Arcturus application, close it, wait
  five minutes and say that the view looks normal. Nobody else opens it. Opening it also installs the update
  that is waiting for it, and an update can take the service away again ([E111](../evidence/e111.md)).
- **The Arcturus application is closed.** The cameras take one client at a time. With the application open
  the helper ends `camera_busy` and never takes over. If it was open, wait five minutes after it was closed,
  and until the owner says the view looks normal.
- **Developer camera access** is on in Camera Switch. The owner turns it on, never during a run. Without it
  the helper ends `permission_denied`.
- **Nothing else runs:** no other SightCircuit program and no other step on the headset.
- **SteamVR runs and the view is in normal colour.** A probe restarts nothing.
- **The checkout is clean** at the approved revision, and the [preparation](#preparation) has passed there.
- **`XDG_RUNTIME_DIR`** names your own runtime directory: an absolute path without a slash at the end, owned by
  you, mode 0700. If an SSH session lacks it, export `/run/user/$(id -u)`. Never use `/tmp`.
- **[SSH from another computer](../on-device.md#verify-independent-ssh-access)** works, so that the run can
  be stopped without the headset.
- **You know the way back from a green view** ([the steps](camera-hud.md#when-something-goes-wrong)). Never
  restart SteamVR or the headset for it.

Then, with the headset on:

1. **Take the baselines**, once the counts have stopped moving. A wake from standby logs an ownership
   request by itself, and an early count would blame the probe for it. [E96](../evidence/e096.md) shows what they
   look like. Record:
   - boot id, OS build, kernel, SteamVR package, checkout, ICP firmware, Arcturus build and the hash of
     Camera Switch;
   - the log counts: `IPE_FRAME_PROCESS` failures, failed recoveries, colour-camera connects and
     disconnects, external camera ownership requests, IOVA faults, ICP IRQs and suspend exits.
2. **Brief the wearer.** Read them the notice of the phase, quoted below. They watch during the run and for
   10 seconds after the helper has ended, and say at once if something changes:
   - the view: unchanged, or grey, frozen, black, stuttering or shifted in colour, and when;
   - tracking: normal or not;
   - the red LED before, during and after;
   - any green view.

   The [observation page](frame-sessions.md#record-headset-observations-for-a-run) can take their answers.

## Phase A: connect, handshake and control state, reader never activated

Run it from an interactive terminal. A `tmux` window over SSH is fine. The answer is read from the terminal,
so do not pipe it. The records go into a new run directory; the notice and the prompt stay on the terminal.

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  test -z "$(git status --porcelain)"
  test -x artifacts/camera-helper/sightcircuit-camera-helper
  test -d "$XDG_RUNTIME_DIR"
  mkdir -p artifacts/camera-probe
  run="$(mktemp -d "$PWD/artifacts/camera-probe/phase-a-XXXXXX")"
  git rev-parse HEAD > "$run/revision.txt"
  cp artifacts/camera-helper/build-report.json "$run/"
  artifacts/camera-helper/sightcircuit-camera-helper --describe > "$run/describe.json"
  date -u +%Y-%m-%dT%H:%M:%S.%NZ > "$run/started.txt"
  set +e
  artifacts/camera-helper/sightcircuit-camera-helper --hello > "$run/hello.ndjson"
  echo "$?" > "$run/exit-code.txt"
  date -u +%Y-%m-%dT%H:%M:%S.%NZ > "$run/ended.txt"
  echo "Saved $run"
)
```

The helper prints its notice and then `Type yes to continue:`

> sightcircuit-camera-helper --hello: connects to the camera service; the
> reader stays off; no frames are read; watch passthrough during the run and
> for at least 10 seconds afterwards; this helper writes no file except one
> empty lock file.

Type `yes`, exactly. Anything else, `y` and `YES` included, ends the helper with `confirmation_declined`,
exit 5. No SDK call is made then.

**What you should see.** The helper ends within seconds of the `yes`, and the terminal shows `Saved` with the
run directory. `hello.ndjson` holds three records: `hello`, `controls` with `"phase": "hello"`, and `final`.
In the final record `reader_activated` is false. The helper waits at most 2,000 ms for the connection;
`--timeout-ms` sets 1 to 10000.

**If the block ends without a word,** in either phase, one of its first checks failed: the checkout is not clean, or
the helper or the runtime directory is missing. The camera was not touched.

**To stop it,** press Ctrl-C, or send SIGTERM over SSH. The helper takes the signal between two SDK calls,
disconnects and exits 130.

**Stop rule.** If the wearer sees any change of the view during the run or in the 10 seconds after it, run
nothing more, Phase B included. Keep the run directory. If the view does not come back by itself, follow the
[recovery procedure](../evidence/e079.md#recovery-procedure-and-rehearsal). Then report.

## Phase B: the reader active for at most 10 seconds, metadata only

Phase B runs only if the click's text names it too, and only after a recorded Phase A with the view unchanged.

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  test -z "$(git status --porcelain)"
  test -x artifacts/camera-helper/sightcircuit-camera-helper
  test -d "$XDG_RUNTIME_DIR"
  mkdir -p artifacts/camera-probe
  run="$(mktemp -d "$PWD/artifacts/camera-probe/phase-b-XXXXXX")"
  git rev-parse HEAD > "$run/revision.txt"
  cp artifacts/camera-helper/build-report.json "$run/"
  artifacts/camera-helper/sightcircuit-camera-helper --describe > "$run/describe.json"
  date -u +%Y-%m-%dT%H:%M:%S.%NZ > "$run/started.txt"
  set +e
  artifacts/camera-helper/sightcircuit-camera-helper \
    --probe-frames 10 --max-seconds 10 > "$run/probe.ndjson"
  echo "$?" > "$run/exit-code.txt"
  date -u +%Y-%m-%dT%H:%M:%S.%NZ > "$run/ended.txt"
  echo "Saved $run"
)
```

The notice of this mode names the limits it was given:

> sightcircuit-camera-helper --probe-frames: activates this client's frame
> reader for both passthrough cameras (avCam0 and avCam1) and reads the
> metadata of up to 10 frame sets within 10 seconds, one pass every 200 ms.
> Metadata only; no images are read; this helper writes no file except one
> empty lock file; anything you redirect or publish falls under the owner's
> consent decision (licence section 3.2); if you remove the headset during the
> run, metadata reading continues until the time bound. Watch passthrough
> during the run and for at least 10 seconds afterwards.

**What you should see.** Ten frame sets in about two seconds, then exit 0. The final record says
`"outcome": "ok"` and `"frame_sets": 10`, with `reader_activated` and `reader_deactivated` both true. On the
headset every run so far showed the same picture format ([E97](../evidence/e097.md),
[E115](../evidence/e115.md)):

- NV12 in the compressed UBWC layout, modifier `0x0500000000000001`, 2464 x 2464 pixels for each camera.
- About 60 frame sets a second. The helper looks only every 200 ms, so `sequence` rises by about 12 from one
  pass to the next. `sequence_gaps` counts each of these steps, and that is normal.

The camera service may light a white LED while the reader is on. The helper does not switch it.

Taking the headset off did not stop the frames the one time this was tried
([E100](../evidence/e100.md)). So a probe can go on to its limit. A recognition run can too, unless it was
given the [presence watcher](camera-recognize.md#the-presence-stop---presence-watcher).

| Option | Here | Allowed |
| --- | --- | --- |
| `--probe-frames` | 10 frame sets | 1 to 50 |
| `--max-seconds` | 10 | 1 to 10 |
| `--interval-ms` | 200, the default | 100 to 1000 |
| `--timeout-ms` | 2000, the default | 1 to 10000 |

- The run ends at the count or at the time limit, whichever comes first. Without frames it lasts the full
  10 seconds. A value outside the range is refused with exit 64.
- Each pass waits at most 50 ms for a frame set. A pass that gets none (`no_frame`, `not_ready` or
  `unavailable`) is recorded and the run goes on. Any other failure ends it.
- If an SDK call hangs, the helper ends itself after 6 seconds at these settings: `watchdog_expired`,
  exit 124.

Stopping and the stop rule are as in Phase A.

## Reading the result

| Exit | Outcome or reason | What it means | What to do |
| --- | --- | --- | --- |
| 0 | `ok`, with `cleanup_ok` true | A clean run. After Phase B, `reader_deactivated` must be true and a `controls` record with `"phase": "end"` must be there | Record the wearer's answers |
| 1 | `provider_unreachable` | The camera service is not there | See [before a probe](#before-a-probe). Only the owner opens the Arcturus application |
| 1 | `transport_lost`, `invalid_metadata`, `helper_error` | The connection broke, a reply was out of bounds, or the helper failed | Report it |
| 2 | `permission_denied` | Developer camera access is off | The owner turns it on in Camera Switch |
| 3 | `camera_busy` | Another client has the cameras, usually the Arcturus application | Find the other client and have it closed |
| 4 | `protocol_mismatch` | The camera service speaks another version than the SDK headers here | No further run until the code has been reviewed |
| 5 | see below | Refused before any SDK call | Fix the cause |
| 64 | `invalid_arguments` | An option or a number was wrong | Correct the command |
| 124 | `watchdog_expired` | An SDK call hung. Whether the reader is off is unknown | The wearer watches for 30 seconds. No further run in this sitting |
| 130 | `cancelled` | Stopped by a signal, with the cleanup done | Note why |

**After exit 5 or 64** the camera was not touched. The run may be repeated under the same approval.

**After any other result,** keep the report. Another run is a new run and needs the owner's word again.

**A clean exit does not say that frames came.** A Phase B that got only a few frame sets, or none, also ends
`ok` with exit 0. `frame_sets` in the `final` record says how many came. If it is less than you asked for,
report it.

**A clean exit says nothing about the view.** Only the wearer's answers and the baselines after the run do.

After `transport_lost`, `reader_deactivated` may say `session_closed` and `cleanup_ok` may be false. The
service closed the session then. It does not mean that the reader is known to be off.

The reasons behind exit 5:

| Reason | Cause |
| --- | --- |
| `confirmation_required` | The helper was not started from an interactive terminal |
| `confirmation_declined` | The answer was not `yes` |
| `runtime_dir_missing`, `runtime_dir_invalid` | `XDG_RUNTIME_DIR` is not set, or is not a private directory of yours |
| `helper_already_running` | Another helper holds the lock. Look for one that was left over |
| `lock_open_failed`, `lock_failed` | The lock file could not be opened or locked |
| `watchdog_unavailable` | The helper could not set up its own time guard |
| `core_files_not_prevented` | The helper could not rule out a [core file](../reference/camera-helper.md#no-core-files) |

## The report

Each line of the output is one JSON record. The
[helper reference](../reference/camera-helper.md#modes-records-and-exit-codes) lists the records and their
fields. In the `final` record, look first at:

- `outcome` and `exit_code`. After exit 5, 64 or 124 `outcome` is empty, and `reason` has the name;
- `frame_sets`, after Phase B: how many came;
- `cleanup_ok`;
- `reader_deactivated`;
- `controls_changed_during_run`: true means that somebody else changed a camera setting during the run.

### What leaves the device, and what does not

**May leave the headset,** to the coordinator:

- `describe.json`, `hello.ndjson` or `probe.ndjson`, `build-report.json`, `revision.txt`, `exit-code.txt`,
  `started.txt` and `ended.txt`;
- the baselines and log counts before and after;
- the wearer's fields below.

**Never leaves it:** the linked helper, the Client Library, anything else from the SDK directory, and any
path outside the checkout. If an `sdk_message` holds such a path, redact it and say so.

A probe makes no image, no recording and no detection.

<a id="wearer-and-operator-fields"></a>

### What the wearer saw

Write these into `owner-notes.txt` in the run directory, in the wearer's own words and with your clock's
times:

| Field | Values |
| --- | --- |
| `passthrough_during_run` | `unchanged`, `grey`, `frozen`, `black`, `stutter`, `colour_shift` or `other: <words>`, with start and end times |
| `passthrough_after_30s` | The same, for the watch after the run. It lasts 10 seconds now; the field kept its name |
| `tracking` | `normal`, or words and times |
| `red_led_before`, `red_led_during`, `red_led_after` | `on`, `off` or `not_checked` |
| `green_input` | `none`, or when it appeared |
| `camera_switch_changed_during_run` | `no`, or what the owner changed and when |
| `other_clients_running` | `none`, or what was closed before the run |

Anything but `unchanged` is a change of the view under the owner's rule. The helper also reports the red LED
(`red_recording_led_enabled`). That does not replace the wearer's answer.

## Baselines after

After the run and the watch, take the baselines again. Record what changed, with times to compare against
`started.txt` and `ended.txt`. An ownership request, a camera disconnect or an IPE failure in the log is a
fact to report. Without a visible change it does not count as a change of the view.

If the view, the colour or the tracking went wrong, follow the
[recovery procedure](../evidence/e079.md#recovery-procedure-and-rehearsal) and note each step with its time. A
recovery does not turn the run into a pass.

## The evidence note

Give the coordinator the files listed above, the wearer's fields and the changes in the baselines. The
coordinator writes the record and gives it its number
([how records are kept](../evidence/README.md#maintaining-evidence)). Nothing on this page is evidence, and a
clean probe opens no gate.

<details>
<summary>Earlier sections</summary>

- <a id="helper-identity-and-what-this-page-follows"></a>[Helper identity and what this page follows](../reference/camera-helper.md#modes-records-and-exit-codes)

</details>
