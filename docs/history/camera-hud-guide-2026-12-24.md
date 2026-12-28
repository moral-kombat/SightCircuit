# Show camera-derived names on the fixed HUD (`camera_hud`)

> Historical snapshot, kept word for word when the documentation was simplified on December 24, 2026.
> It holds the full reasoning, quoted answers and earlier plans; it is not a current work list or an approval.
> Use the [maintained page](../guides/camera-hud.md) and [current work](../live-capture.md#current-work-order).

`camera_hud` is the fifteenth command (work-order item L9 of the
[camera display work order](live-capture-2026-12-24.md#camera-display-work-order-adopted-2026-11-16)).
It drives the displayed device steps: L-D2 (the canary's public picture,
row G8), L-D3 (a synthetic picture, no camera, row G9), L-D4 (the first
displayed camera boxes) and L-D5 (the 60-second acceptance, row G10), and
B4, the box panel's
[alignment targets](#the-alignment-targets-step-b4-nothing-camera-derived-displayed),
with the offline solver that turns a targets run into the alignment. Since
work-order item B6 (2026-11-26) rows G8 to G10 are stated for the
[box panel](#the-same-steps-on-the-box-panel) in the middle of the view,
and its sections, run through the [headset window](#the-headset-window-item-l20-part-1),
are the steps' procedure. The bridge's other fixed layout, the strip of
names at the edge of the view, keeps its sections below for the record;
they are **not the acceptance procedure since B6**.

**This guide is a procedure, not an approval.** Nothing in it authorises a
device run. Each step needs the owner's explicit approval, staged by the Frame
manager, which confirms in its own session. A re-run after any failure is a
new approval with a new record. One exception, the owner's decision of
2026-12-27: in [the app from its icon](#the-app-from-its-icon) the wearer's
press on Start approves the one run it starts.

**What has run on the Frame.** The first-light shortcut of
2026-11-28, outside the acceptance order and counting toward no row
([E107](../evidence/e107.md) to [E109](../evidence/e109.md)): the camera
checks, 30 s of the synthetic boxes from the terminal under an L-D3 record,
and 30 s of camera boxes on the panel under an L-D4 record; and the teardown
check of 2026-12-03, 30 s of the synthetic boxes from the terminal under an
L-D3 record on the rebuilt bridge, counting toward no row either
([E110](../evidence/e110.md)); and the pause observation of 2026-12-06,
110 s of the synthetic boxes with eight pauses from the terminal under an
L-D3 record on the same bridge, counting toward no row
([E112](../evidence/e112.md)); the synthetic boxes twice more and a short run
ended by Stop, from the headset window, on 2026-12-12 and 2026-12-20
([E116](../evidence/e116.md), [E117](../evidence/e117.md)); four runs of
camera boxes of at most 84 s from the headset window under L-D5 records on
2026-12-22 ([E118](../evidence/e118.md)); and step `LIVE` from the app's window
in fourteen runs from 2026-12-24 to 2026-12-28, the longest 7 min 54 s
([E119](../evidence/e119.md), [E120](../evidence/e120.md), [E121](../evidence/e121.md),
[E122](../evidence/e122.md), [E123](../evidence/e123.md)). None of it is
accepted. Everything
else here (the canary, the alignment targets, L-D5's own timeline and
the strip) has been checked in the cloud only, against the camera
stand-in, the helper's fake backend, the validation bridge and a fake
OpenVR runtime, and no time on this page is a Frame measurement unless it
names its evidence entry.

## Gate statement

Every gate stays closed. The command opens none, and every report carries
`gates.claims()` with all four claims `false`. Showing output on the real
runtime and feeding camera frames to a display are gated uses
(`LIVE_HUD_OUTPUT`, `LIVE_CAMERA_INPUT`). A device mode runs only under a
[one-run scope record](camera-hud-reference-2026-12-24.md#the-one-run-scope-record):
one record for one run of one step. The record is a procedural control
against mistakes, not a cryptographic one; the owner's approval in the Frame
manager's session is the authority. No flag, environment variable,
configuration value or typed answer opens a gate or creates a record. In
[the app from its icon](#the-app-from-its-icon) the authority is the wearer's
press on Start, and the app writes that one run's record at the press.

## The modes

| Mode | What it does | Record needed |
| --- | --- | --- |
| `--validate` | The helper's fake backend, a scripted detector and the validation bridge, for the strip and for the box panel through a region, each with a presence watch armed on a stand-in for the watcher and each ended on its own progress; the strip once more, ended by the helper's own bound as a device run ends; a run that the watch ends; then the synthetic rows, the synthetic boxes, the alignment targets and the canary's picture on the validation bridge with one stop each (the picture's part needs the seed images: `scripts/evaluate_detectors.py --fetch`); then the [headset window](#the-headset-window-item-l20-part-1)'s six flows offscreen, each display worker on the validation bridge and the two paired flows' camera runs on the fake helper with the watcher's stand-in (validation report schema 11). Nothing is displayed and no camera exists. This is what CI runs | none |
| `--synthetic-rows` | Step L-D3: one row, `count NNNN`, five times a second on the bridge's `--fixed-hud` mode, with scheduled stops in which no frame and no hide request is sent (the client's keepalive writes one show request per stop, which the bridge answers `no_image`) so that the bridge's own expiry is observed. The camera is never opened and no detector is loaded | source `synthetic`, step L-D3 |
| `--synthetic-boxes` | Step L-D3 on the box panel: five named boxes (the orientation scene) five times a second, with the same scheduled stops. The camera is never opened, no detector is loaded and no presence watch is held | source `synthetic`, step L-D3, naming the panel |
| `--synthetic-targets` | Step B4 on the box panel: one plain target at a time (centre, left, right, up, down) five times a second, a stop after each whole cycle; at least one stop. This command opens no camera, loads no detector and holds no presence watch; by window ([part 2](#the-headset-window-part-2-a-camera-run-beside-the-display)) a camera run without display runs beside it | source `synthetic`, step B4, naming the panel |
| `--synthetic-picture` | Step L-D2's canary on the box panel: the letterboxed public seed picture (always `darknet-horses`, the one the L-D2 record serves; verified by its SHA-256 before it is decoded) five times a second, a megabyte per update, each with its one-second deadline; stops allowed, none by default. Opaque over the middle of the view: the wearer sits. This command opens no camera, loads no detector and holds no presence watch; by window ([part 2](#the-headset-window-part-2-a-camera-run-beside-the-display)) a camera run without display runs beside it | source `synthetic`, step L-D2, naming the panel |
| `--solve-alignment` | Offline: the alignment from a `--synthetic-targets` report and the `camera_guide --script targets` report made beside it. Launches nothing | none |
| `--camera` | Steps L-D4, L-D5 and [LIVE](#step-live-the-running-program): the left camera through the stage (detector, rows or boxes, one observed frame per result, in LIVE several while the boxes glide), at most the step's bound (40 s, 100 s and 1800 s) and within it the record's own, with the [presence watch](#the-presence-watch) held for the whole run | source `arcturus_camera_left`, step L-D4, L-D5 or LIVE, presence watch required |
| `--app` | What the app's icon opens ([the app from its icon](#the-app-from-its-icon)): a launch screen, and `--camera --step LIVE` runs on the box panel, one for each press on Start | none staged: the press on Start writes the run's own, step LIVE, presence watch required |

A device mode has no option to name another bridge, helper, watcher, camera
or source, and none that turns the presence watch off. It launches only the
files the checkpoint manifest hashes:
`artifacts/overlay-bridge/sightcircuit-overlay-bridge`,
`artifacts/camera-helper/sightcircuit-camera-helper` and, for a camera run,
`artifacts/presence-watcher/sightcircuit-presence-watcher`. The left camera
(index 0) is the only camera.

## Validate in the cloud or on the Frame

```bash
bash scripts/build_overlay_bridge.sh && bash scripts/build_camera_helper.sh --fake
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null   # the seed images, checksum-pinned
.venv-replay/bin/python scripts/camera_hud.py --validate
```

Expect `report_kind: camera_hud_validation`, `status: validated` and exit 0.
The fetch puts the public seed images where the canary's picture part reads
them; without
them only that part fails, with the reason
`seed_images_missing_run_evaluate_detectors_fetch`. The mode refuses any
helper whose `--describe` record does not say
`backend: fake` (`validate_requires_fake_helper`) before asking it to export
anything, so it cannot open a camera. `--helper PATH` names another fake
build. Validation touches no display and needs no approval, but on the Frame
it is still run by the operator, not from a cloud session.

## Before a device step

All of this is preparation. None of it opens the camera or shows anything.

### The operator's rebuild

1. Check out the approved revision with a clean tree.
2. Rebuild the helper, the bridge and the presence watcher on the Frame from
   that revision. All three are rebuilt from the approved revision whenever
   it changes (the build of 2026-12-03 has the bridge's
   `--fixed-hud` and the helper's camera export v3; since work-order item
   L32 the checkout speaks camera export v4 and the watcher takes a watch of
   up to 1820 s, so the helper and the watcher are rebuilt before the next
   camera run, and until then a helper built earlier is refused by name and
   a watcher built earlier cannot arm a watch longer than 120 s); the watcher is
   pinned by the manifest of step 4 since its schema version 4, and every
   camera run launches it. **A helper built before 2026-11-25 must be
   rebuilt before its next use**, for any command: one clause of the
   export notice changed that day (a display command
   "shows the names of detected objects in the headset, with approximate
   arrows or as boxes drawn around them"), which moved the camera contract
   digest; an older helper reports the earlier digest in its `ready`
   packet ([the helper's reference](../reference/camera-helper.md#build)).
   The watch sentence was changed after that by the owner's decisions of
   2026-11-30: the export notice, in the contract and in the helper's own
   text, says "for at least 10 seconds afterwards, 30 seconds on the first
   run of a displayed step", and the helper's two probe notices say "for at
   least 10 seconds afterwards". The digest moved again and the version
   stayed 3, so **a version 3 helper built from a checkout without that
   change must be rebuilt before its next use** as well, and is refused by
   name until it is (`contract_digest_mismatch`, before its export is
   launched; a helper built before work-order item L25 is version 2 or 1 and
   is refused as `unsupported_version`). A headset window with a camera half
   or a camera run (the canary, the alignment targets, L-D4, L-D5 and LIVE by
   window) whose record would be granted asks the pinned helper's
   `--describe` once before it opens and refuses such a helper by name there
   (`contract_digest_mismatch`, nothing shown, the record unspent); with a
   record that would not be granted (expired, for another step or layout,
   already spent, a ledger that is not a writable directory, and the like) it
   opens as before and Start refuses by name. Only a ledger that refuses the
   write itself is found at Start, after those offline `--describe` calls (the
   helper's and, for a camera run's window, the watcher's). The
   synthetic boxes' window launches no helper. The
   terminal's `--camera` keeps its order: the record is checked first, then
   only `--describe` is launched and nothing is shown, so there a stale helper
   still spends the record. The helper's `--describe` record
   names the revision it was built from (`build_commit`) and its contract
   digest (`contract_digest`), as the `build` of its `ready` packet does
   ([refusal by contract digest](../reference/camera-helper.md#refusal-by-contract-digest)).
   The SDK directory `DIR` is the operator's own copy, outside the
   checkout, as in the
   [probe guide's preparation](../guides/camera-probe.md#preparation):

   ```bash
   bash scripts/build_camera_helper.sh --sdk DIR
   bash scripts/build_camera_helper.sh --fake   # the fake build, which --validate needs (step 5)
   bash scripts/build_overlay_bridge.sh
   bash scripts/build_shm_reader.sh
   bash scripts/build_presence_watcher.sh
   ```

   Then confirm the helper just built before the manifest is written. Its
   `--describe` record must name the approved revision as `build_commit`,
   say `build_dirty: false` (built from a clean tree), and state this
   checkout's contract digest as `contract_digest`; the checkout's digest is
   `kContractDigest` in the generated protocol header:

   ```bash
   artifacts/camera-helper/sightcircuit-camera-helper --describe
   git rev-parse HEAD
   grep kContractDigest tools/camera_export_protocol.hpp
   ```

   A `build_commit` that is not `git rev-parse HEAD`, a `build_dirty` that
   is not `false`, or a `contract_digest` that differs from
   `kContractDigest` (or is missing),
   means the helper is not this checkout's build: rebuild it, and write no
   manifest until it matches. Of these, every camera run refuses only a
   differing contract digest, by name, before its export
   (`contract_digest_mismatch`); `build_commit` and `build_dirty` are checked
   here by the Frame manager alone.

3. If SteamOS, SteamVR, Mesa or the camera software (Arcturus) changed since
   the last step, the Frame manager first re-runs the helper's `--describe`,
   the offline tests and `--query-gpu`, as it did for E99; after an Arcturus
   update the camera checks are repeated before any camera run (the
   coordinator's rule after Arcturus went from 26826366 to 27049788 on
   2026-12-01; the checks are the probe and the
   [10 s recognition check](../guides/camera-recognize.md#the-10-second-camera-check)).
   A SteamOS update also makes an existing manifest read `differs` on
   `--verify` (exit 1, the field `platform.os_release.build_id`), because the
   manifest records the OS build; so a new manifest is written after it
   (step 4), with the earlier one moved aside.
4. Write the checkpoint manifest after the builds. It pins the commit, the
   bridge, the helper, the presence watcher, the models, every module and
   this command's scripts, and records the digest of each fixed layout:

   ```bash
   mkdir -p artifacts/camera-hud
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --write artifacts/camera-hud/checkpoint-manifest.json --camera-hud
   ```

   `--camera-hud` makes the manifest carry the camera HUD's group, which a
   scope record requires for every step; a missing helper or watcher is
   then reported as a problem. `--write` never overwrites; move an earlier
   manifest aside first. A manifest written before schema version 4 does
   not verify and no record can be staged against it: write a new one.
5. Run `--validate` (above) on the rebuilt binaries.

### The Frame manager's staging and the record

After the owner has approved one step, and only then, the Frame manager
verifies the manifest and writes the record for that step. The record names
the approval by an identifier; it is not the approval. The two staging
commands in this section are the strip's (kept for the record; the panel's
are in [the same steps on the box panel](#the-same-steps-on-the-box-panel),
and each run command there is given with the staging command it needs).

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout fixed-edge-hud-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D3.json
```

`stage_scope_record.py` is not an operator command, and `camera_hud` writes
no record but the one of a press on Start in
[the app from its icon](#the-app-from-its-icon). The record is bound to the commit, the manifest's digest, a
single-use run id, an absolute UTC deadline (the whole run must end before
it), a duration bound (at most 120 s for L-D3 and B4, 40 s for L-D4 and 100 s for L-D5 since the owner's decision of 2026-11-29, 180 s for L-D2, 1800 s for LIVE; `--max-seconds` writes a lower one, which then bounds the run),
the source, the step, and since its schema version 2 exactly what the run
shows and through which view: the layout (`--layout`, which has no default),
and for a camera step the region and rotation, the alignment where the
layout takes one, and that the presence watch is required
(`--presence-watch required`, which has no default either;
[the reference](camera-hud-reference-2026-12-24.md#the-one-run-scope-record) lists
them). Any rebuild, edit or new commit after staging makes the record
refuse; so do a second run, a run for another step, a run with another
layout or view than the record names, a clock that reads earlier than the
record's creation, and a start after the deadline. A record written before
schema version 2 is refused by name. `camera_hud --camera` takes the same
four things as options (`--layout`, `--region`, `--rotation`,
`--alignment`; [below](#the-layout-and-the-view)) and runs only under a
record that names exactly what it was asked to show.

A camera step's record needs one option more than L-D3's:
`--presence-watch required`. Every run that shows camera-derived names or
boxes in the headset holds the presence watch (owner decision of
2026-11-25), so the staging tool writes no camera record without it:
`--presence-watch none` is refused, `scope_presence_watch_required`, for
either layout. The option has no default, so whoever stages the step states
the requirement. For L-D4 on the strip (the same for L-D5 with its own step
and file names):

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D4 \
  --layout fixed-edge-hud-v1 --presence-watch required \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D4.json
```

Without `--region` and `--rotation` the record states the whole frame,
unturned. A record staged with a region, a rotation or the panel's layout
(which also needs `--alignment`) serves only a run given the same options;
any difference is refused with the record unspent, because the run would
not do what the record says.

The duration is not only a number in the record. The command's client ends
real output by itself when the run's seconds are over, whatever else is
happening, and a camera run's stage and helper are bounded within the same
seconds. For the synthetic rows the bound is `--seconds` plus 10 seconds for
the bridge's start, so `--seconds` may be at most 110 under an L-D3 record.

### Before the wearer puts the headset on

- **The helper's lock directory.** `XDG_RUNTIME_DIR` must be set, absolute,
  without a trailing slash, and a directory of this user with mode 0700, as
  the helper requires. The command checks it before the record is consulted
  (`helper_runtime_dir_missing` or `helper_runtime_dir_invalid`).
- **G2 recovery ready.** The owner-rehearsed
  [recovery procedure](../evidence/e079.md#recovery-procedure-and-rehearsal)
  is at hand. The green-input cause is unknown; any green input aborts the
  run.
- **No screen showing the Frame's output in the cameras' view.** No screen
  showing the Frame's desktop, the replay window or the SteamVR mirror may be
  in the cameras' view during a run. The canary's monitor is allowed at step
  L-D2: it shows only the canary's public picture, from another device that
  shows nothing of the Frame, black until the wearer's presses at the
  window's second cue
  ([the canary by window](#the-canary-by-window-l-d2-row-g8)). At L-D4 and
  L-D5 the wearer faces away from screens, the canary's monitor included: in
  the break after B4 the wearer turns the chair or stands so as to see no
  screen during those two steps (the owner's answer of 2026-12-06, "Face away
  from screens (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). The
  panel draws a named box around everything the camera recognises, and on
  2026-12-06 the detector named a screen in the room `tvmonitor`
  ([E114](../evidence/e114.md)).
- **The LEDs.** The white service LED is expected to be lit while the camera
  reader is active; record whether it was seen. The red LED is a code
  property, not an observation: no software path in this checkout touches it
  (the helper's records say `led_written: false`), and the wearer is not
  asked to confirm it.
- The operator stays at the terminal for the whole run. These are attended,
  bounded runs.

## The informed start

A device mode prints its notices on the terminal and waits for the operator's
exact typed `yes` on an interactive terminal: the helper's export notice and
the display notice for `--camera` (the strip's or the panel's), the
synthetic-rows notice for `--synthetic-rows`, the synthetic-boxes notice
for `--synthetic-boxes`, the targets' notice for `--synthetic-targets` and
the picture's notice for `--synthetic-picture`. Every display notice says
that the approval record is marked as used: the scope's ledger entry for the
run, which holds the run id, the step, the time and the process id, and no
camera data. A pipe, a flag or any other answer starts nothing.
[The app from its icon](#the-app-from-its-icon) shows two lines under its
Start in place of these notices.

The typed `yes` starts this one run. It is not an approval, it creates no
record and it opens nothing. If the record does not verify the run is
refused after the `yes`, before the helper or the bridge is launched, with
`status: refused`, `reason: fixed_hud_output_not_approved` and the scope's
own reason in `command.refusal` (for example `scope_record_expired`,
`scope_step_mismatch` or `scope_run_id_used`; `site_preconditions_failed`
when a permission site refused before the record was consulted, which leaves
the record unspent). A record that names another layout than the run shows
ends `status: refused`, `reason: fixed_hud_layout_not_approved` and
`command.refusal: scope_layout_mismatch`, also with the record unspent; a
record that names another region, rotation or alignment ends
`reason: fixed_hud_output_not_approved` with `scope_region_mismatch`,
`scope_rotation_mismatch` or `scope_alignment_mismatch`, and a camera record
that does not require the presence watch with
`scope_presence_watch_required`. Read `command.refusal` first.

## The passthrough watch

Owner decision 7 applies to every step here; only in
[the app from its icon](#the-app-from-its-icon) one question takes the place
of the timed watch after a run that ended as planned, and after other ends
that watch is 5 seconds. The wearer watches passthrough
during the run and for 10 seconds after it, and for 30 seconds after the
first run of each displayed step (the scope row of 2026-11-28; in the
[headset window](#the-headset-window-item-l20-part-1) the Frame manager passes
`--watch-seconds 30` for a first run). The next run of each displayed step,
the synthetic boxes (L-D3) and the first boxes (L-D4) included, keeps the
30 seconds once more, because the 2026-11-28 runs ended in an error (E108)
and a SteamVR crash (E109) and the bridge's end has been rebuilt since;
after a clean run of a step, later runs of it take 10 seconds
(`--watch-seconds 10`; the owner, 2026-12-02, [scope row of 2026-12-02](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). Only a change in the passthrough
image itself counts: a freeze, black, grey, green, a colour change, judder,
or the loss of "Colour, stable". The tile appearing, updating or expiring is
not a passthrough change. During a planned headset removal the watch resumes
when the headset is back on, and its seconds count from then. What the
window does not ask (passthrough during the run, tracking, green input, the
white service LED, anything left in view after the run) the Frame manager
asks right after the window's Close (at the terminal, right after the watch;
[the questions](#the-questions-after-close)).

At any passthrough change, any green input, or when the wearer asks, the
operator presses Ctrl-C. The command takes the tile down, stops the helper
and reports `cancelled`, with reason `signal`, exit 130 and the run's own
report: everything shown up to that point, the scope block and the cleanup
verdicts. Further presses change nothing; from the typed `yes` to the
printed report every stop signal (SIGINT, SIGTERM, the SIGHUP of a closed
terminal, which exits 129, the SIGQUIT of Ctrl-\\, which exits 131, or the
SIGTSTP of Ctrl-Z, which ends the run rather than suspending it and exits
148) is recorded and none interrupts the teardown or the saving of the
report; the exit code names the first. SIGSTOP, SIGKILL and a native crash are
not signals the command can answer, and the run then ends with no report and
[no core file](../reference/camera-helper.md#no-core-files) (the report's
`command.core_limit_zero` and `command.not_dumpable`); the tile stays up
until the bridge's own expiry or, if the bridge is stopped or killed too,
until the runtime drops it. A terminal sends Ctrl-C, Ctrl-\\ and its
hang-up to the bridge as well (Ctrl-Z the bridge ignores), so
the bridge may retire by itself before the command has asked it to; that is
still a cancelled run with a clean bridge (`end.bridge_left_on_signal`), not
a failure. Then follow the recovery procedure if it is needed. A cancelled
run is recorded as it happened; it is not a pass.

<a id="step-l-d3-synthetic-rows-row-g9"></a>

## Step L-D3 on the strip: synthetic rows

**The strip: not the acceptance procedure since B6.** Rows G9 and G10 are stated for the box panel since 2026-11-26, and a run on the strip does not count for G9 or G10 (the owner, 2026-12-02); L-D3 is [the synthetic boxes on the panel](#the-synthetic-step-l-d3-no-camera),
by window [below](#the-headset-window-item-l20-part-1). The strip's rows
stay a mode of the command:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-rows --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D3.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --report artifacts/camera-hud/l-d3.json
```

Ninety seconds with three 3-second stops is 405 updates in four segments;
G9 asks for at least 375 acknowledged updates. The wearer watches the counter
advance, sees the tile go blank in each stop, and sees it return. Expect
`report_kind: camera_hud_synthetic_rows`, `status: completed`,
`complete: true` and exit 0. `--seconds` is at most 110 here: the record
allows 120 s and 10 s of them are the bridge's start.

`stops.events` pairs each stop with the bridge's `frame_expired` line. The
expiry bound is two parameters, with row G9 as their source, both measured
from the last frame's deadline: the runtime's hide is called within one 20 ms
bridge poll (`hide_called_after_deadline_ms`, verdict
`hide_called_within_poll`), and it has returned within an allowance of 250 ms
(`hide_returned_after_deadline_ms`, verdict
`hide_returned_within_allowance`). The owner accepted these two numbers on
2026-11-16 and row G9 states them; G9's first wording, 1,000 ms plus one poll
from the observation, left the runtime's call no time, and each stop still
carries `within_bound_as_written` for it and the times from the observation.
The report holds every measured value. A stop also needs `hide_ok` true and
the withdrawal settled: the runtime said the panel was hidden (its
`IsOverlayVisible` reading or its hidden event, whichever came first) within
the same 250 ms after the deadline (`settled_after_deadline_ms`,
`settled_within_allowance`; `visibility_reading` is `settled`). The instant
answer, `api_visible_after_hide`, is reported but not judged: on the Frame
the hide takes effect after it returns. Those are the runtime's times; whether
the tile was seen to go blank is the wearer's observation.

A stop is not silent on the pipe. No frame and no hide request is sent, but
the client's keepalive writes one show request about two seconds into each
stop. The bridge has nothing presented by then and answers `no_image`; it
brings nothing back.

## Steps L-D4 and L-D5: the left camera

**The strip: not the acceptance procedure since B6.** Rows G9 and G10 are stated for the box panel since 2026-11-26, and a run on the strip does not count for G9 or G10 (the owner, 2026-12-02); L-D4 and L-D5 are [the camera steps on the panel](#a-camera-step-l-d4),
through the view B4 measures, by window. What this section says about the
options, the layout, the view and the presence watch still applies to the
panel; its two strip commands are kept for the record:

L-D4, the first displayed labels: at most 40 s on the bottle, the wearer
turning away at least three times, the headset removed once at the end.

```bash
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D4.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 --names-only --orientation identity \
  --target-label bottle \
  --mark-labels out_of_view,in_view,out_of_view,in_view,out_of_view,in_view,remove \
  --report artifacts/camera-hud/l-d4.json
```

L-D5, row G10: the 100 s bound, the bottle within 1 m, head turns, the bottle
out of view for 5 seconds and back. The pause is cued at 70 s, after the
60-second window: G10 needs a contiguous 60 s with no gap over 2 s, so a
5-second pause in the middle of a 100 s run would leave no such window on
either side. The cues count from the first camera frame, which leaves room
for the bridge's start before the window and for the return after the pause.

```bash
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D5.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D5 --seconds 100 --fps 5 --names-only --orientation identity \
  --target-label bottle --cue 70:out_of_view --cue 75:in_view \
  --report artifacts/camera-hud/l-d5.json
```

What the options mean:

- `--step` names the step this run is, `L-D4` or `L-D5`. The record must be
  for the same step: an L-D5 record does not serve an L-D4 run.
- `--directions` or `--names-only` has no default. Owner decision 3: arrows
  if L-D1's offline check passed, else names only. The arrow tolerance for
  L-D5 is agreed in writing before the run.
- `--orientation` has no default either. It is the camera image's
  orientation relative to the view as L-D1 measured it; `identity` in the
  blocks above is a placeholder for that measured value, not a finding.
- `--target-label` adds the report's `target` block: row G10's rule for that
  class (named for at least 90% of a contiguous 60 s window with no gap over
  2 s), computed from the bridge's own lines. A run shorter than 60 s has no
  such window and reports `found: false`.
- `--cue SECONDS:LABEL` prints a prompt with a bell and records the mark;
  `--key-marks` and `--mark-labels` record a mark for each Enter on the
  terminal. They are
  [`camera_recognize`'s marks](../guides/camera-recognize.md#times-marks-and-the-target-summary),
  from the same closed vocabulary. A turn away is marked `out_of_view`, the
  return `in_view`, the removal `remove`.

### The layout and the view

Four more options say what a camera run shows and through which view. Each
is checked by the parser, before the informed start and before any record
is read, and the record must name the same values.

- `--layout` is `fixed-edge-hud-v1` (the strip, the default) or
  `head-fixed-box-panel-v1` (the box panel: a box with a name around each
  object, on a transparent 512 × 512 panel fixed in front of the head). The
  panel takes `--alignment` and refuses `--directions`, `--names-only` and
  `--orientation`, which are the strip's.
- `--region X0,Y0,X1,Y1` gives the detector that rectangle of the frame.
  The fractions are of the camera's frame as it is delivered, unturned. The
  rectangle is cropped from that frame, resized, and only then turned
  clockwise by `--rotation` (0, 90, 180 or 270), so a rotation never changes
  which part of the frame is taken. They are
  [`camera_recognize`'s options](../guides/camera-recognize.md#a-region-of-view)
  and mean the same. Both are arguments, not findings: which rotation is
  upright for the left camera is not established, so no value here is a
  default to copy.
- **A rotation and the strip's arrows.** The panel applies the rotation: it
  shows the region as the detector saw it. The strip does not: its arrows
  are worked out in the unturned frame, so with `--rotation` alone they
  point as in the camera's delivered image, a quarter turn off for the
  wearer. With `--directions`, give the orientation that pairs with the
  rotation as well: `--rotation 90` with `--orientation rotate_90_cw`,
  `--rotation 270` with `--orientation rotate_90_ccw` (and 180 with
  `rotate_180`, 0 with `identity`). The command does not pair them for you
  and does not refuse another pairing: both stay the operator's arguments,
  because neither value is a finding yet. With `--names-only` there are no
  arrows and the orientation changes nothing shown.
- `--alignment SX,SY,OX,OY,TURN` is the panel's placement of the boxes: the
  project's own five numbers (scale, offset in panel fractions, quarter
  turn), never the SDK's calibration. It has no default; the neutral value
  is `1,1,0,0,0`.

The staging command and the run command for the panel's steps are in
[the same steps on the box panel](#the-same-steps-on-the-box-panel).

Expect `report_kind: camera_hud_stage`. A run that ends on its bound is
`status: completed` (reason `output_bound` when the client's own bound ended
it); a run ended by the headset's removal is
`status: presence_ended` with reason `headset_removed` or `standby`. Both
exit 0 when `cleanup.ok` is true. `cancelled` exits 130; everything else
exits 1. When nothing confirmed the bridge's retirement hide within its
bound, the bridge says `cleanup_failure_reason: retirement_hide_unconfirmed`
and `cleanup.bridge_ok` is false: the panel may still be up, so ask the
wearer whether it went before reading the run as clean.

### The presence watch

Every `--camera` run holds the presence watch, on either layout; there is
no option for it and none against it. Beside the bridge and the helper the
command runs `sightcircuit-presence-watcher`, the
[watcher of the run without display](../guides/camera-recognize.md#the-presence-stop---presence-watcher):
a background SteamVR application that reads SteamVR's events and the
headset's activity level, nothing of the camera, and needs SteamVR already
running. Its standby signal ends the run and takes the tile down at once.

| What happens | The report says | Exit |
| --- | --- | --- |
| The watch is armed and the run ends on its own bound | `status: completed`; `presence_watch.armed: true`, `ended_run: false` | 0 |
| The watcher's standby signal arrives during the run | `status: presence_ended`, `reason: standby`; `presence_watch.ended_run: true`, with `hide_written_after_signal_ms` and `bridge_hide_after_signal_ms`, the hide's times from the signal | 0 |
| The watcher dies or goes silent during the run | `status: presence_watch_lost` and the loss's reason; the tile is hidden and the run ends | 1 |
| The path's first-use payment fails before anything is launched (a blank frame through the conversion or region and the drawing, before the record is checked) | `status: error`, `reason: camera_path_prime_failed`; nothing was launched and the record is not spent | 1 |
| The watch cannot be armed: the watcher reports no SteamVR or a headset already in standby, does not say ready in time, cannot be launched, or was changed between the record's check and its launch | `status: error`, `reason: presence_watch_not_armed`; `presence_watch.refusal` has the watcher's own word. Neither the bridge nor the helper was launched and nothing was shown | 1 |
| The headset comes off, the watcher is lost or the run is stopped while the helper is still starting, before the first frame | `cleanup.ok: false`: the helper was ended before it had started and its cleanup is not confirmed. Nothing was shown | 1 |

**The order, as the owner accepted it for now on 2026-11-25: the record is
verified and used up first, and only then is the watch armed. A run whose
watch cannot be armed has therefore spent its record**, and it shows
nothing. That is so whatever
the cause: SteamVR not running, the headset asleep, the watcher changed
since the record's check. It is a run that ended, and a re-run is a new
approval with a new record.

So start the run only with SteamVR running and **the headset worn and
awake**. A headset nobody wears is the likely standby case: the watcher
then reports `headset_in_standby_at_start`, and that refusal uses up the
one-run record like any other. The wearer puts the headset on first; the
operator types the `yes` afterwards. A watcher file that is missing is
found before the record is consulted (`presence_watcher_not_found`), and
one that is not the file the manifest hashes is refused with the record
unspent; neither costs a record.

The same order holds for the bridge, in every displayed step, the synthetic
ones (L-D2, L-D3 and B4) included: the record is spent before the bridge is
launched, so a bridge that cannot connect (SteamVR not running, for example)
ends a run whose record is already spent, and a re-run is a new approval with
a new record ([which refusals spend the
record](camera-hud-reference-2026-12-24.md#the-one-run-scope-record)). Start any
displayed step only with SteamVR running. If SteamVR is not running, stage
nothing more, release no Start, and tell the coordinator; do not start or
restart SteamVR yourself.

A preflight that costs no record: `camera_recognize`, the
[run without display](../guides/camera-recognize.md#the-presence-stop---presence-watcher),
arms the same watcher the same way and asks for no scope record. Run just
before the typed `yes` of the displayed run, with the headset already worn,
it shows whether the watch can be armed now:

```bash
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --presence-watcher artifacts/presence-watcher/sightcircuit-presence-watcher \
  --seconds 2 --max-frames 5 --fps 5 --cameras 0
```

Its report must say `presence_watch.armed: true`; otherwise
`presence_watch.refusal` has the watcher's word and no record was touched.
**It is a camera run of its own, not a free check**: it asks for its own
typed `yes`, reads the left camera for at most 2 seconds and shows nothing,
so it needs whatever approval a run without display needs, and nothing here
gives it. It proves the watch could be armed a moment earlier, not that it
will be: the headset must stay worn and awake until the displayed run.

### The removal sub-step

At the end of L-D4 the wearer removes the headset while the run is still
going, so the presence stop is seen on the displayed path. The operator
presses Enter for the `remove` mark once the headset is off, not before. Two
things can end the run on removal, and whichever comes first does: the
helper's own end (`reason: headset_removed` or `standby`) or the presence
watch's standby signal (`reason: standby`, `presence_watch.ended_run: true`).
The stage takes the tile down, and the report's `end` block gives when the
hide was written and when the bridge's hide returned; when the watch ended the
run, `presence_watch` also gives both times from the signal. Which field to
read for the hide's time: when the watch's signal came first,
`presence_watch.bridge_hide_after_signal_ms` (from the signal); when the
helper's own end came first, that field is null and the time is
`end.bridge_hide_after_end_ms` (from the run's end, which the helper's end
packet set). Both fields are null, and `end.tile_already_down` is true, when a
result with no rows had already taken the tile down at the end: no final hide
was needed, whichever end came first. After a bridge expiry alone, the final
hide is still written and timed. No mark is recorded after the watch's signal.
Which of the two ends a run on the Frame, and how long after the removal, is
not known from the cloud. The run is never resumed or retried. The wearer puts
the headset back on, confirms that no tile is shown, and the passthrough watch
resumes from then for its 10 seconds (30 on a first run).

## The same steps on the box panel

The box panel (`head-fixed-box-panel-v1`) is the second fixed layout: a
transparent 512 × 512 panel fixed in front of the head, on which a camera
run draws a box with a name around each detected object. Its steps are the
strip's steps with another layout in the record and on the command line.
Everything above applies unchanged: the preparation, one record per run,
the informed start, the passthrough watch, Ctrl-C, the removal sub-step and
the report. What of it has run on the Frame is
[at the top of this page](#show-camera-derived-names-on-the-fixed-hud-camera_hud);
no step on the panel has been accepted.

### The synthetic step (L-D3, no camera)

Staged by the Frame manager after the owner's approval, with the panel as
the layout and nothing else: the synthetic step has no view and no watch.

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout head-fixed-box-panel-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D3-panel.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D3-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --report artifacts/camera-hud/l-d3-panel.json
```

The picture is five named boxes, drawn here and derived from nothing: one
in each corner and one in the centre, each named by where it is in the
picture. The corner boxes differ in size and shape so that a flipped or
turned panel is visible without reading: **the largest box, wider than
tall, is the picture's top left.** Until the first stop the picture does
not change; after it the centre box's name is the update's counter
(`count NNNN`), so a picture that has stopped updating can be told from one
that has not. The wearer answers row G9's checks, the same ones the
headset window asks: whether the largest box, wider than tall, is at the
top left; whether the room is visible between and inside the boxes; whether
the centre box's counter went up after the first pause; and whether the
panel went blank in each pause.

The schedule, the stops and their bounds are the synthetic rows' ([step L-D3
on the strip](#step-l-d3-on-the-strip-synthetic-rows)): 405 updates in four
segments, each stop observed as the bridge's own expiry. The run ends by
itself at its bound and on Ctrl-C exactly as `--synthetic-rows` does, and in
both cases the panel is taken down and the overlay retired. It holds no
presence watch, because nothing it shows came from a camera; the camera is
never opened and no detector is loaded. Expect `report_kind:
camera_hud_synthetic_boxes`, `status: completed`, `complete: true` and exit 0.
A record that names the strip does not run it, nor does the panel's record run
`--synthetic-rows` (`scope_layout_mismatch`, the record unspent).

Row G9's "nothing displayed past its deadline" is read, for this step, from
two places in the report. Each entry of `stops.events` (one per pause) has the
verdicts for the expiry of the last update before the pause:
`hide_called_within_poll`, `hide_returned_within_allowance` and
`settled_within_allowance`, which the command computes from the bridge's
expiry times, and `hide_ok`, the bridge's own; `stops.within_bound` is true
when every pause's verdicts are true. And `updates.expired_before_send` counts
updates whose deadline had already passed when the sender reached them: they
were dropped, not shown late. These are the runtime's times on the host;
whether the panel was seen to go blank is the wearer's answer
(`blank_in_each_pause`).

### A camera step (L-D4)

The record names the panel, the region of the frame, the rotation, the
alignment and the presence watch, and the run is given the same four
values. They come from B4's solve: the region the coordinator names for the
camera steps, the rotation (90, the left camera's upright turn since
[E105](../evidence/e105.md)) and the alignment copied from the solution's
`given.alignment` ([which solution stages L-D4](#which-solution-stages-l-d4)).
The values below are the worked example's (`ALIGNMENT` is made up); the
Frame manager replaces them with the solve's, in the staging command and
the run command alike. The terminal run below is kept for reference: the
step's procedure is [the window's](#the-headset-window-item-l20-part-1),
whose staging command is this one.

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D4 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D4-panel.json
```

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D4-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --mark-labels out_of_view,in_view,out_of_view,in_view,out_of_view,in_view,remove \
  --report artifacts/camera-hud/l-d4-panel.json
```

A run with another rotation, region or alignment than its record is refused
before anything is launched, with the record unspent
(`scope_rotation_mismatch`, `scope_region_mismatch`,
`scope_alignment_mismatch`). The panel takes no `--directions`,
`--names-only` or `--orientation`. The [presence watch](#the-presence-watch)
is held as on the strip. The informed start shows the panel's display
notice: a box sits on its object only while the head is still and trails
when the head turns, and it is taken down about one second after the camera
frame it came from unless a newer frame shows it again. L-D5 on the panel
([row G10](live-capture-2026-12-24.md#edge-hud-acceptance-gates), restated for the
panel by B6) is written as a window procedure
([below](#the-acceptance-run-on-the-panel-l-d5-by-window)): the window cues
the five positions and records the wearer's answer at each. The terminal
mode stays (the L-D4 terminal command with `--step L-D5`, `--seconds 100`
and its own record and file names), but on the terminal nothing records
the five positions or the wearer's answers, so a terminal run of L-D5 does
not count for G10: the window on the box panel is the only accepted way to
run it (the owner, 2026-12-02, [scope row of 2026-12-02](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)).

Expect `report_kind: camera_hud_stage` with `config.hud_config_id:
head-fixed-box-panel-v1`, the `view` block (the region, the rotation and
where the region lay in the frame), the `boxes` block (what was selected,
drawn and sent) and `presence_watch.armed: true`.

### The alignment targets (step B4, nothing camera-derived displayed)

The owner's decision of 2026-11-28 ("Yes go with B"): the panel's
alignment is found by matching, not by nudging a live box. The headset
shows a plain target box, drawn here and derived from no camera, at five
places of the panel in turn: centre, left, right, up, down, each for
`--dwell-seconds` (4 by default, 3 to 10: 3 s is the least the solver's
margins can join, five frames per target per cycle, exactly the solver's
minimum; in the reviewers' simulation, with one cycle seen by the camera,
5% of frames missing the bottle leaves 97 of 200 runs solvable and 10% leaves 41, where a dwell of
4 s or two cycles leaves 200 of 200, so use 4), then a stop of `--stop-seconds`
in which the panel must go blank by the bridge's own expiry, and round
again until the run's bound. The target is the bottle's own size at the
holding distance: 7/64 by 20/64 of the panel (56 × 160 pixels), which a
bottle of about 7 × 22 cm just fills at 0.59 m, arm's length. The wearer
holds the bottle in the target, moving it nearer or farther until it just
fills the box from top to bottom, which also fixes the distance and so the
parallax, and moves it when the target moves. A camera
run without display, `camera_guide --script targets`, runs beside it and
records where the bottle is in the camera's picture. Afterwards
`--solve-alignment` computes the numbers from the two reports. Nothing
camera-derived is displayed in this step, and the step holds no presence
watch on its display, which shows nothing from a camera.

The step has its own record, `B4`, staged for the panel (the staging tool
refuses B4 for the strip, `scope_step_layout_mismatch`). It is synthetic
like L-D3 and never serves L-D3's modes, nor an L-D3 record the targets:
each synthetic driver states the step it runs under and refuses a scope that
asks for another (`synthetic_scope_not_for_this_step`), and the record
refuses a run of another step (`scope_step_mismatch`), the record unspent
either way:

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step B4 \
  --layout head-fixed-box-panel-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-B4-panel.json
```

**B4's procedure is [the alignment targets by window](#the-alignment-targets-by-window-b4)**:
one Start for the display and its camera run, whose presence watch is
armed. The two-terminal form that follows is the **earlier form**, kept for
the record and for its margins and solver, which the window shares: its
camera run (`camera_guide`) names no `--presence-watcher` and counts its own
passthrough watch, separately from the display's.

The earlier form is for a wearer alone in the headset and an operator at the
terminal who cannot hear them. Nothing in it depends on a spoken cue:

1. The operator opens the guided window ([camera guide](../guides/camera-guide.md))
   with the start hold. The camera run turns its region by 90 degrees, the
   left camera's upright turn since [E105](../evidence/e105.md) (unturned,
   nothing is found), and looks at the region the coordinator names for the
   step; the worked example below, `0.07,0.33,0.93,0.97`, holds the five
   likely bottle places of E105 and E106. Both are parameters of the
   example, not findings:

   ```bash
   REGION=0.07,0.33,0.93,0.97
   .venv-replay/bin/python scripts/camera_guide.py --allow-camera-input \
     --helper artifacts/camera-helper/sightcircuit-camera-helper \
     --script targets --target-label bottle --seconds 30 \
     --region "$REGION" --rotation 90 \
     --report artifacts/camera/guide-targets-01.json \
     --hold-start artifacts/camera/guide-targets-01.go
   ```

   The wearer goes through the window's screens; on the notice screen Start
   is shown but off ("Start is off until the Frame manager says go").
2. The operator starts the display, 110 seconds (the B4 record's 120 less
   the command's 10 for the bridge's start), and types `yes` at its prompt:

   ```bash
   .venv-replay/bin/python scripts/camera_hud.py --synthetic-targets --allow-hud-output \
     --scope-record artifacts/camera-hud/scope-B4-panel.json \
     --manifest artifacts/camera-hud/checkpoint-manifest.json \
     --seconds 110 --dwell-seconds 4 --stop-seconds 3 \
     --report artifacts/camera-hud/b4-targets-panel.json
   ```

3. Once the display's process is past its prompt (the typed `yes` was
   accepted and the terminal shows no question), the operator releases the
   window's Start:

   ```bash
   touch artifacts/camera/guide-targets-01.go
   ```

4. The wearer clicks Start when a target is visible in the headset, then
   holds the bottle in each target in turn, nearer or farther until it just
   fills the box from top to bottom.

The margins. The 110 seconds are 24 targets of 4 s in five cycles with four
3-second stops; a cycle and its stop are 23 s. The camera run is 30 s from
the Start click; with its reader ready within 4 s it records at least 26 s,
more than one whole cycle (23 s) and a target's whole settled window (2.05 s),
so every target's settled frames are recorded at least once, and twice for
most. Start may be clicked any time from the first visible target until
about 75 s into the display (110 s less the camera's 30 s and a few
seconds of margin), which leaves the wearer more than a minute after the release.
A Start clicked later records a run that outlasts the targets: the solver
then counts what it has and refuses a target with too few frames by name.

And afterwards, offline, the solver. `--rotation` is the quarter turn the
camera run that will use the alignment gives its region, and `--region`
that region; both are the step's parameters, as above:

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --solve-alignment \
  artifacts/camera-hud/b4-targets-panel.json artifacts/camera/guide-targets-01.json \
  --region "$REGION" --rotation 90
```

The solver joins the two reports on the host monotonic clock: a camera
frame counts for a target when its acquire time (`observed_ns`, the only
per-frame time the recognition report holds) lies within the target's
presented interval (the bridge's `presented_ns` of its first and last
update) less 1.5 s at the start, for the arm to move and steady, and 0.25 s
at the end. Per target it gives the frames used (at least 5), the median
of the bottle's centre turned by the rotation into the upright picture, and
the spread (the median absolute deviation, at most 0.05 of the picture on
each axis). From the five matches it fits, per axis by least squares, panel
position as a straight line of upright camera position, and prints the
panel's footprint in the upright picture and as a region of the raw frame
(the region for which the alignment is neutral, `1,1,0,0,0`), whether it
lies inside the frame, the alignment for the footprint clipped to the frame
and for `--region`, in the form `--alignment` takes on both commands, and
each target's residual in panel fractions, reported and not judged (with
three places per axis the end targets carry most of the line, so a residual
cannot show an end held off). It refuses by name a target with too few
frames, a spread over the bound, on either axis places that are not evenly
spaced (the middle's offset from the ends' midpoint over 0.0396) or middle
targets that disagree (over 0.075), on both axes, derived from an assumed
holding precision of 0.03 of the panel (how well a person fits a bottle to
a box; to be checked against the first device run's spreads and residuals),
so that about 3 honest runs in 100 are refused at frame noise up to 0.004
(more with noisier frames, about 8 in 100 at 0.012, and about half on a
footprint much smaller than the frame, since the checks are in panel
fractions and a small footprint magnifies the camera's noise), a
degenerate or mirrored
fit, a rotation that looks a quarter or a half turn off, a region too small
and numbers outside the alignment's limits.

What five matches cannot show. With three places per axis an end target
held outward looks exactly like a wider footprint. The checks refuse a
middle target held 0.10 off almost always (about 96 in 100 runs) and an end
held 0.10 inward mostly (about 85 in 100), but an end held 0.10 outward only
about half the time (54 to 61 in 100), and nothing can do better from five
matches. So the solver does not claim to refuse it, and it does not claim
that an accepted alignment is right: the first displayed boxes check it.

The solution's `landing_estimate` gives two numbers per axis, each within
the targets' span (0.25 to 0.75 of the panel, `span`) and over the whole
panel (`edge`), in panel fractions (times 90 for centimetres on the panel's
plane):

- `expected_if_held_well` assumes every target was held within the assumed
  precision (±0.03, uniform) plus each median's own noise; it is a model's
  95th percentile (about 0.03 in the span and 0.06 at the edge), not a
  guarantee.
- `worst_if_one_target_held_off` assumes any one target was held off
  unnoticed by up to its own width plus the precision (0.139; further off,
  the bottle visibly misses its box) and the other four within the
  precision; it is the worst over every camera mapping consistent with the
  matches, with each median's noise added to the widths and the result
  rounded up (over 390 honest accepted runs, 5 to 95 in 100 between 0.097
  and 0.191 in the span, median 0.142, and between 0.172 and 0.322 at the
  edge, median 0.242). It covers every accepted run of the seeded
  experiments in `tests/test_synthetic_targets.py`, corner holdings with
  frame noise included. When the widths reach the spacing of the places,
  the consistent mappings are unbounded and the solve is refused
  (`worst_case_<axis>_unbounded`) rather than given a number.

A solve that passes the consistency checks is for a scope record
(`for_scope_record: true`), whatever the two estimates say; `staging` puts
the verdict and both numbers in one line ("usable, to be checked by first
boxes: …", in panel fractions and centimetres), and `caution` names an
axis whose worst case is larger than the bottle's size on the panel (0.0994
on x, 0.3125 on y), which under the assumed precision is usual on x.
`not_for_scope_record` is set only for a refusal (`refused`) or a rehearsal
(`validation_reports`).

First boxes is the check of the alignment. At L-D4 the wearer says whether the
box is on the bottle, touching it or off it; at L-D5 the same at five places
(centre, left, right, up, down), with on required at the centre. A box off at
the centre, or off at two or more places, means the alignment does not hold: B4
is repeated (a new approval and a new record) before the step is run again. A
box touching rather than on is what the expected estimate allows at the edge
and is not by itself a reason to repeat B4. At L-D4 itself the row only notes
where the box sits (the judging is L-D5's); by the rules of what follows what
in route step 6 of [stable version 1](live-capture-2026-12-24.md#stable-version-1),
rules the owner accepted for the acceptance sitting on 2026-12-06, a box off
the bottle at L-D4 means B4 is repeated under a new approval before L-D4 runs
again, and L-D5 waits.

The display run need not be `complete`. A run that ended on its schedule
(`completed`) or on a stop (`stopped`) is solved from its intact segments:
a segment is used when at most one of its planned updates was not presented
and its first and last presentation lie on the planned cadence (from the
planned updates less two, times 0.2 s, less 50 ms, to the planned updates
less one, times 0.2 s, plus 250 ms). A replaced update elsewhere, a stop not
within its bound or a segment cut short costs only the segments it
touched; the solution lists them in `segments_skipped` with the reason
(`updates_missing`, `span_off_cadence`, or `overlaps_previous` for a
segment that begins before the previous one's last presentation) and what
the run lacked in
`display_notes` (`display_not_complete`, `stops_not_within_bound`,
`display_stopped_early`), and a target left without an intact segment is
refused by name. From the device command only the first of these
relaxations is reachable: `camera_hud` reports a synthetic run ended by a
signal as `cancelled`, so a display report of status `stopped` comes only
from another producer, and what the solver accepts there is a `completed`
run with `complete: false`. A `cancelled` or `error` display run stays refused
(`display_report_status_not_usable`): it ended on a signal or a failure
whose cause the report does not give, and the wearer may have stopped
holding before its last times.

It reads both inputs as files from a device: a camera run that is not
`recognized`, a report of a validation run (unless
`--accept-validation-reports`, for tests and rehearsals; the solution says
`validation_only` either way, and such a solve's status is `rehearsal_solved`
with `for_scope_record: false`), a segment whose box is not the target's own,
whose target is not the plan's for its index (the cycle's order), whose index
or times are malformed or out of order, and two reports whose clock anchors (a
monotonic time with the wall-clock time read with it) differ in offset by more
than 2 s, so not from one boot, are each refused by name. The solution names
both input files by SHA-256 and size. A scope record does not: it holds only
the numbers (the region, the rotation and the alignment), and the staging tool
takes any alignment (an L-D5 record stages with no B4 run at all), so the link
between a record and B4's solve is held by the procedure and by the owner's
approval, not by the record. It writes nothing but the report it prints (and
`--report`).

#### Which solution stages L-D4

The L-D4 record and run take the `given`
solution: the alignment for the region named with `--region` (the region
the camera step looks at, a parameter the coordinator names), with the
rotation given with `--rotation`, and only from a solve whose
`for_scope_record` is true; the first boxes run then checks it. The
`clipped` solution (the footprint's region
clipped to the frame, whose alignment is about neutral) is for reading where
the panel lies in the camera's picture. The staging command is the one in
[a camera step (L-D4)](#a-camera-step-l-d4): `REGION` is the region named
with `--region` here, the rotation is the one given with `--rotation` (90),
and `ALIGNMENT` is the solution's `given.alignment` copied as it is
(`1.093121,0.874402,0.012310,-0.031077,0` in the worked example, made up).
Every camera run of L-D4 and L-D5 then names the same `--region`,
`--rotation` and `--alignment`; a run that names other values is refused
`scope_region_mismatch`, `scope_rotation_mismatch` or
`scope_alignment_mismatch`, the record unspent.
Whether a wearer can fit a bottle to a drawn target within 0.03 of the
panel, and how far the numbers hold at other distances (parallax), is not
known from the cloud.

### The canary's picture (step L-D2, nothing camera-derived displayed)

The canary shows a public test picture of horses where the boxes will later
be drawn, while a camera run without display checks that the camera does not
see what the headset displays. Since the owner's decision of 2026-11-28 it
runs under its own one-run record and notice like every other displayed
step, and only through `camera_hud --synthetic-picture`; the still panel's
real output is retired ([overlay reference](../reference/overlay.md#still-panel-for-l-d2-work-order-item-l7-2026-11-16)).
The step's procedure, with its camera run beside the display under one
Start, is [the canary by window](#the-canary-by-window-l-d2-row-g8).

Preparation: the seed images must be on the machine, checksum-pinned. The
command verifies the picture before it asks anything and refuses an absent
or altered one by name (`--synthetic-picture: still_panel_seed_image_missing`,
`..._digest_mismatch`); one that changes after the typed answer ends the run
by the same name, with a report, nothing launched and the record unspent:

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null
```

Staged by the Frame manager after the owner's approval, with the panel as
the layout and nothing else; a record of L-D2 for the strip is refused by
the staging tool (`scope_step_layout_mismatch`). The L-D2 record serves
this mode only: an L-D3 or B4 record does not run it, nor an L-D2 record
any other mode (`scope_step_mismatch` from the record,
`synthetic_scope_not_for_this_step` from a driver asked under another step),
the record unspent either way:

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D2 \
  --layout head-fixed-box-panel-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D2-panel.json
```

The display, 130 seconds (the L-D2 record allows 180, less the command's 10
for the bridge's start, so at most 170), with the wearer seated, because
the picture is opaque and covers the middle of the view, about 62 degrees
wide:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-picture --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D2-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 130 \
  --report artifacts/camera-hud/l-d2-picture-panel.json
```

That is 650 updates over 130 s, above the acceptance row's 600 acknowledged
updates over at least 120 s. Each update is the same megabyte, the seed
image letterboxed into the panel (the picture opaque, the bars
transparent), observed when it is sent and due one second later, so the
picture is gone about a second after updates stop, however they stop, by
the bridge's own expiry at the latest: a driver that froze cannot keep it
up, and at the end and on Ctrl-C the client also takes it down by name.
`--stops N --stop-seconds S` adds scheduled pauses in which that expiry is
observed, as in the other synthetic steps; none are required. Expect
`report_kind: camera_hud_synthetic_picture`, `status: completed`,
`complete: true` and exit 0. The report's `picture` block names the seed
id, its SHA-256 and the tile's, the picture's size in the panel and the
layout id and digest, and gives the host monotonic times of the first and
the last update the bridge presented with a clock anchor like the targets',
so that a camera run's report can be tied to it in time; the `updates`
block counts the updates acknowledged and replaced. Whether the picture
looks opaque in the headset, what the wearer sees and whether the Frame
keeps up with a megabyte at 5 Hz are not known from the cloud.

## The headset window (item L20, part 1)

Since the owner's answer of 2026-11-28 ("Build the headset window
(Recommended)") the wearer can run a displayed step alone in the headset,
as the camera runs were run through the [camera guide](../guides/camera-guide.md):
`camera_hud --window` puts a window on the Frame's desktop, worked with the
controller's pointer, in front of the same run. It adds no capability and
raises no bound: the window is a front end of `camera_hud`, the record, the
scope and the driver are the terminal path's, and every other section of
this guide applies unchanged. Part 1 drives four flows: the synthetic
boxes (L-D3), the camera steps L-D4 and L-D5 on the box panel, and
[step LIVE](#step-live-the-running-program), which has no cue and no
question. The
canary and the alignment targets, each with its camera run under one Start,
are [part 2](#the-headset-window-part-2-a-camera-run-beside-the-display).
Step LIVE's window is the app's: the same window with pages and words of its
own ([its section](#step-live-the-running-program)).

The window, screen by screen:

1. The starting state: "Colour, stable" or "Something else"; the second
   ends there with nothing launched.
2. Every notice the terminal prints, in full, one page each: for a camera
   flow the helper's export notice, then the panel's display notice; for the
   boxes their notice. Only the keyboard wording differs: "Stop by pressing
   Stop ..." for Ctrl-C, "Pressing Start starts this one run ..." for typing
   yes, and the export notice ends "Press Next to read the next page." on the
   page Next follows ("Press Start to continue." where Start follows it). A
   page whose text is longer than the window scrolls, and its Next or Start
   stays off until its end has been reached. The last page adds what will
   happen and the bounds; the export notice's page, which says its bounds
   are shown below, has the same bounds line under it (the owner,
   2026-12-03, "Yes, show them (Recommended)"). Start can be pressed once the last page has been up
   five seconds, counted down, and, with `--hold-start PATH`, once the Frame
   manager has released it with `touch PATH` (as in the camera guide; ten
   minutes unreleased ends the window with nothing launched). The release
   file must be in a directory others cannot write to, and outside the
   checkout or in a directory git ignores (`artifacts/` is): anything else is
   refused before the window opens, for `camera_guide` too.
3. Pressing Start replaces the typed yes and nothing else: the record is
   then verified and consumed, and only then is anything launched. A
   refusal is shown in the window and reported exactly as at the terminal,
   with the record unspent where it is unspent there.
4. The run. Nothing is asked until the bridge has presented the first
   frame. For L-D3 two of row G9's checks can be answered during the run
   (the largest box at the top left, the room seen between and inside the
   boxes); for L-D4 and L-D5 the window shows the step's timeline below as
   text, each line a cue of the run recorded as a mark, and at each place
   that asks the wearer says where the box is: on the bottle, touching it,
   off it, or no box. Each place has its own answer, starts unanswered,
   names itself on the buttons, and is filed under the place it was offered
   for; a place reached and not answered is recorded `unanswered`. Stop ends
   the run as Ctrl-C does: the display is taken down by the run's own end,
   and the report says `cancelled` with reason `stop_button`. A worker that
   does not end within 15 s of Stop is sent SIGTERM, and if it still gives
   no report it alone is killed (its bridge then takes the panel down on its
   own) and the window ends `window_worker_unresponsive`; a run silent past
   its bound and margins is stopped the same way.
5. For L-D3, the four questions after the run (the counter and the pauses
   are asked only here, once they have happened), each Yes or No.
6. If the run's report does not confirm that the display was taken down,
   the window says so and asks whether the panel is gone (recorded).
7. The watch after the run: 10 s, and 30 s for the first run of each
   displayed step (`--watch-seconds 30`, which the Frame manager passes for
   a first run; nothing else is accepted), counted down, then "Passthrough
   unchanged"; "Something changed" can be pressed at any time and is asked
   once more. After a run that ended because the headset came off, the count
   waits until the wearer presses "Headset back on"; "Taking the headset off"
   pauses it at any other time.
8. The result in words, and Close.

The timelines, counted from the first camera frame. Each line is a cue of
the run, shown as text and recorded as a cue mark. The run's bound counts
from the bridge's launch: the output deadline is set before the bridge
starts and before its ready wait (8 s at most), and the helper is launched
only after the bridge is ready. So the first frame can come as late as the
bridge's whole ready wait plus the helper's own start-up, which has not been
measured; on the Frame (evidence E109) the bridge connected about 50 ms after
its start.

| L-D4 (40 s bound) | | L-D5 (laid for 100 s) | |
| --- | --- | --- | --- |
| 0 s centre: hold the bottle, asked 2 to 5 s | | 0 s centre: hold it still, asked 10 to 61 s; the 60-second window | |
| 5 s out of view: turn away (3 s) | | 61 s left, asked 62.2 to 65.2 s | |
| 8 s in view: turn back (2 s) | | 65.2 s right, asked to 69.4 s | |
| 10 s out of view (3 s) | | 69.4 s up, asked to 73.6 s | |
| 13 s in view (2 s) | | 73.6 s down, asked to 77.8 s | |
| 15 s out of view (3 s) | | 77.8 s out of view (5 s) | |
| 18 s in view (2 s) | | 82.8 s in view | |
| 20 s remove the headset | | 84 s remove the headset | |

Every place that asks is live at least 3 s after its guard. The margin is
the bound less the bridge's start, the removal's offset and SteamVR's
signal (up to 8 s after the headset comes off); the wearer's reaction to the
removal's cue is a named allowance of 2 s that the worst-case margin must
hold, and every second of the helper's start-up comes off each margin:

| Step | Worst case (bridge 8 s) | Typical (bridge 0.05 s) |
| --- | --- | --- |
| L-D4, 40 s | 40 − 8 − 20 − 8 = 4 s: the 2 s allowance and 2 s for the helper | 40 − 0.05 − 20 − 8 = 11.95 s |
| L-D5, 100 s | 100 − 8 − 84 − 8 = 0 s: 2 s short of the allowance | 100 − 0.05 − 84 − 8 = 7.95 s |

L-D4's bound is 40 s since the owner's decision of 2026-11-29 ("Yes, add
10 s to each (Recommended)"). The same decision raised L-D5 to 100 s, which
camera export v3 allows since item L25 (contract version 3 with
`max_seconds` 100; the helper is rebuilt on the Frame from this checkout
before its next use). L-D5's timeline is kept as laid and no part of its row is cut (the coordinator,
2026-11-29, for the owner to override): the 0 s worst case assumes the
bridge's whole 8 s, while on the Frame the bridge connected in about 50 ms
and the first bottle box came 478 ms after the run's start (E109), so the
helper's start-up there is well under a second and the margin about 7.5 s. A
run whose start is that slow ends on its bound, which takes the panel down
and is recorded as such. The report of a camera window run carries its own
start-up in `window.start_up`: `bridge_ready_ms` and `first_frame_ms`, both
counted from the bridge's launch (the bound's origin), so the first device
runs measure it. **L-D5 by window takes the step's whole 100 s**; a
record or build with a shorter L-D5 bound refuses `--window --step L-D5` by
name (`window_l_d5_waits_for_contract_100_s`), because at 90 s the removal's
cue and signal can fall past the run's end. L-D4 asks where the box is only
while the bottle is held, because three answer windows of 3 s between the
turns would push the removal past the bound; its turns are checked by the
questions after the run. The 60-second window is held at the centre, before
the moves, so a box lost at a move cannot break it.

After the run, before the watch, the wearer answers the row's own checks
(Yes or No): for L-D4 whether the bottle was boxed and named, whether the
box went within about 2 s at each turn away, and whether the panel was blank
when the headset went back on; for L-D5 whether the bottle stayed boxed and
named through the minute at the centre, whether the box went when it left
view and came back with it, and whether the panel was blank after the
removal. A question about a part of the timeline is asked only if that
part's cue was shown (a run stopped before the removal is not asked about
the removal; the report records it `not_asked`). Once the removal's cue has
been shown, the watch waits for "Headset back on" however the run ended.
Closing the window on a page after the run writes the report at once.

The report is the terminal path's with a `window` block: the flow and the
step, `confirmation: operator_window` (also in `command.confirmation`), the
starting state, the notice pages shown, when Start was pressed, when the
first frame was presented, how the window ended, the start hold, the cues
and places shown, every answer with its time and place, the final answers,
the answer about the panel when it was asked, and the watch with how it
began and its pauses. Closed values and times only; no image, no free text.
The window itself shows nothing derived from what a camera frame holds: the
run screen is the flow, the cues, the clock and one content-free signal that
the display has started (for the boxes the bridge's first presented frame,
for a camera run the first frame the stage took, whatever it held), on which
the answers come on; "No box" can therefore be given. The window always saves the report it
ends with, whatever ended it (an unstarted end included, so a second launch
needs a new `--report` path); a run that got past Start ends with that
block in a report of its mode's schema even if the worker failed or gave
none (`window_worker_failed`, `window_worker_ended_without_report`,
`window_worker_report_invalid`). A signal (SIGINT, SIGTERM, SIGHUP, SIGQUIT
or the SIGTSTP of Ctrl-Z) stops the run, writes the report as soon as the
run's own report is in, and leaves without waiting for Close. A second
signal during the take-down makes the window send the display worker
SIGTERM, which the worker takes as a stop: it ends by its own `cancelled`
path, with the paced take-down, and exits 143
([reference](camera-hud-reference-2026-12-24.md)). A further Ctrl-Z after the report is written, while
the command is leaving, can still suspend the leaving process; nothing is
shown or running by then, and `fg` lets it exit. `--window` needs `--report` and takes no `--cue`,
`--key-marks` or `--mark-labels`.

The synthetic boxes (L-D3), with the panel's record staged as above:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D3-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d3-window-panel.go \
  --report artifacts/camera-hud/l-d3-window-panel.json
```

The first boxes on the panel (L-D4), with the panel's L-D4 record staged as
above:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D4-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d4-window-panel.go \
  --report artifacts/camera-hud/l-d4-window-panel.json
```

`REGION`, the rotation and `ALIGNMENT` are the L-D4 record's
([which solution stages L-D4](#which-solution-stages-l-d4)); the values are
the worked example's. The commands pass `--watch-seconds 30`: the next run
of L-D3 and of L-D4 keeps the 30 s watch once more (the owner, 2026-12-02;
[the passthrough watch](#the-passthrough-watch)); after a clean run of a
step, later runs of it pass `--watch-seconds 10`.

#### The acceptance run on the panel (L-D5) by window

Staged by the Frame manager after the owner's approval, with the same view
as L-D4 (B4's solve) and L-D5's own step and file:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D5 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D5-panel.json
```

The run takes L-D5's whole bound, 100 s (the record's 100 s, which camera
export v3 allows), with the window's L-D5 timeline (the minute at the
centre, the four other places, out of view and back, the removal) as cues
and the wearer's answer at each place:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D5-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D5 --seconds 100 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d5-window-panel.go \
  --report artifacts/camera-hud/l-d5-window-panel.json
```

The helper must have been rebuilt on the Frame from this checkout first
(camera export v3); a record or build with a shorter L-D5 bound refuses the
window by name. This is L-D5's accepted procedure: only a run from the
headset window on the box panel counts for G10 (the owner, 2026-12-02,
[scope row of 2026-12-02](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); the terminal mode stays in the code for other uses, but on the
terminal nothing records the five positions and a terminal run does not
count. Row G10's input age is the maximum over the 60 s window (the owner,
2026-12-02). The report gives it as `timings.input_age_ms.max`, taken over
the whole run, so a value of at most 1,000 there holds for any window inside
it. It measures, on the host's monotonic clock, from the camera frame's
observation to the start of its processing; a frame 1,000 ms old or older at
that point is skipped unprocessed (`pipeline.stale_inputs_skipped`) and is
not in the timing, so every processed frame's input age is under 1,000 ms.
That a shown box is taken down one second after the frame it came from is
the row's clause "nothing displayed past its deadline" (the `frame_expired`
records in the report show the deadlines that passed), not this number.

**What a turn away leaves in the report.** Before the owner's decision of
2026-12-06 rows L-D4 and G10 named `frame_expired` for the box going when the
bottle leaves view; they now name the label's shown intervals against the
cues, beside the wearer (the end of this part). Whether a turn away writes
`frame_expired` depends on what the camera sees next. A result with other rows
replaces the tile, and that frame's own deadline then applies. A result with
no rows takes the tile down at once: a hide request goes to the bridge, and no
frame is sent for it ([the stage's
rules](camera-hud-reference-2026-12-24.md#the-stage)). The last tile's deadline still
runs, so up to one second after that tile's frame the bridge writes
`frame_expired` (outcome `hidden`, `already_not_visible` true) for a tile that
is already down, unless a newer result with rows reached it first.
[E109](../evidence/e109.md) recorded six such expiries on the Frame, each 650
to 670 ms after a take-down. `frame_expired` is also written while frames are
still arriving, when a deadline passes during a frame's upload (outcome
`replaced` for the old tile, with no hide, or `expired_before_show` for the
new frame), and when frames stop reaching the bridge (a stalled detector or
helper). Its count therefore neither shows nor rules out that the box went at
a turn. In the fourth review's runs on the fake runtime, whose scene sent a
result with rows within a second after every take-down, `frame_expired.count`
was 0: 15 take-downs in the rehearsal's L-D4, 51 in its L-D5, and 14 in the
gap check's own L-D4 run by window. What the run does leave:

- `labels.rows`, the row whose `label` is the target's: its `intervals`, each
  `start_ms` and `end_ms` from `labels.run_start_ns`, when the bridge
  presented the label and when it stopped (a take-down's hide returned, a
  frame without it presented, or an expiry; [what was on
  display](camera-hud-reference-2026-12-24.md#what-was-on-display));
- `marks.recorded`: the run's `out_of_view` and `in_view` marks, each with its
  `monotonic_ns`, on the same host clock. In a run by window they are the
  window's cues (`source` `cue`): the times the screen told the wearer to turn
  away, or to take the bottle out of view, and back, so the bound (about 2 s
  at L-D4, about 1 s at L-D5) includes the wearer's own turn or movement. At
  the terminal, `--cue` gives cues too, and `--mark-labels` gives the
  operator's Enter presses (`source` `key`).

The reading: for each `out_of_view` mark (or cue), its time from the run's
start is (`monotonic_ns` − `labels.run_start_ns`) / 10⁶ ms. If the bottle left
view at or after that cue, no interval of the target overlapping the span from
that time plus 2,000 ms at L-D4 (plus 1,000 ms at L-D5, row G10's expiry of
about 1 s) to the next `in_view` mark (every interval that started before
that span ended by its start, and none starts inside it) shows that the
bridge took the box down within that bound of the cue. These are the
times the bridge's calls returned, not what the headset showed (row L27), and
an interval that ends later does not by itself show that the box was late.
This describes what each record shows; it does not judge the row. The owner
decided on 2026-12-06 which record the rows name for this clause (decision 11
of [stable version 1](live-capture-2026-12-24.md#stable-version-1), "The list; late
left to me (Recommended)"): rows L-D4 and G10 now name the label's shown
intervals against the cues, beside the wearer, and an interval that ends
later than the bound after its cue leaves the clause to the wearer's answer.
`frame_expired` stays in the report, counted; it is no pass line for this
clause.

#### Step LIVE: the running program

Step `LIVE` (work-order item L32; the owner's answer of 2026-12-22, "Yes, up
to 30 minutes") is the camera boxes without a script: the wearer looks at
things and the headset draws a box with a name around what the detector
finds, until the wearer presses Stop or takes the headset off. It is the
same run as L-D4 and L-D5 in every other respect: one run under one scope
record, the same two notices read in full before Start, the same presence
watch held for the whole run, the same gates, all closed, and the same
passthrough watch afterwards. (Opened [from its icon](#the-app-from-its-icon)
the app has another start and another end; this section is `LIVE` with a
staged record.) What differs:

- **Its bound.** The step allows at most 1800 s (30 minutes). Every run
  still has a finite bound of its own: the record's `max_seconds`, written
  by `--max-seconds` when the record is staged, and the run's `--seconds`,
  which may not exceed it (`scope_duration_over_record`). So the same build
  serves a run of 100 seconds, of 10 minutes and of 30 minutes; the run ends
  by itself at its bound if nothing ended it earlier. For now a shorter
  one holds: a run whose box pictures go to SteamVR as copies, which is every
  run unless another way is asked for, ends after 100 seconds whatever
  its record allows ([shared pictures](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25),
  [Vulkan pictures](../reference/overlay.md#vulkan-pictures-2026-12-28)).
  The record's validity
  (`--valid-minutes`) must cover the whole run: a run that would pass the
  record's deadline is refused before anything is launched
  (`scope_run_would_pass_deadline`), and the staging tool refuses to write
  a record that is not valid for longer than its own bound
  (`scope_validity_not_longer_than_run`: 30 valid minutes cannot serve
  1800 s).
- **Nothing is asked.** There is no timeline: the window shows no cue, no
  place and no question, during the run or after it, and the command
  refuses `--cue`, `--key-marks`, `--mark-labels` and `--target-label` with
  `--step LIVE`. The report has no verdict (`target` is null) and no mark.
- **How it ends.** Stop (`cancelled`, reason `stop_button`), the headset
  coming off (`presence_ended`: SteamVR's standby signal through the
  presence watch, or the helper's own end when camera frames stop coming),
  or its bound (`completed`). After a presence end the window waits for
  "Headset is back on" before the watch counts, and says "The headset came
  off or the camera stopped", which is true of both causes. **Stop is this
  step's planned end, and the command still exits 1 after it**, as after
  Stop in every flow: the report says `cancelled` with reason `stop_button`,
  and that is not a failure of the run. The exit code is 0 after a presence
  end or the limit, with the cleanup confirmed.
- **What the screen says.** By window the step opens the app, with pages and
  words of its own ([below](#the-apps-window)).
- **How the boxes look.** By window or at the terminal, on the box panel, they
  are drawn in the app window's look
  ([reference](../reference/box-panel.md#the-apps-look)): cyan frames, the
  names in capitals, magenta where a line runs through a smaller box, and all
  four sides on every box, also at the panel's edge.
  L-D4 and L-D5 draw them green, with small letters, as `LIVE` did in builds
  before item L35 (#204).
- **Sure and unsure boxes.** On the box panel a box is cyan when the
  recognizer is sure of its name, and white when it is not
  ([reference](../reference/box-panel.md#sure-and-unsure-boxes)). Cyan means
  sure, not certain: on photographs seen as by a moving
  head 1 cyan box in 100 had a wrong name, and 18 white ones in 100. When a
  box changes its colour, one melts into the other in a third of a second.
  `--one-colour` draws all of them in cyan, and the app's first page then
  says so.
- **Which recognizer.** `yolox-nano`, which knows 80 kinds of things, unless
  `--detector` says otherwise: the owner's choice after session 3. The other
  camera steps keep `mobilenet-ssd`.
- **How the boxes move.** On the box panel they glide from one place to the
  next, setting off and settling gently, in up to 30 pictures a second
  (`--pictures-per-second`; 0 draws each result once, as the other steps do
  and as `LIVE` did before item L36). A box appears once the detector has
  found its object twice in a row, an eighth of a second apart, or a few times
  more when it is less sure of it; a name that turns up once does not show.
  The box stays while the detector misses the object for about half a second
  ([reference](../reference/box-panel.md#how-the-apps-boxes-move)). `--glide
  1.5` lets the boxes glide more softly, `--glide 0.7` more briskly (0.25 to
  4); the softer, the further they trail behind. It holds for the window's
  every run, those after Start again too. When the head turns fast, a box
  still lags: it is drawn where its object was when the picture was taken.
  `--fps` is how often the camera is looked at: 8 times a second here unless
  it is given, 5 in the other steps.

The helper and the presence watcher must have been rebuilt on the Frame from
this checkout first ([the operator's rebuild](#the-operators-rebuild); camera
export v4, and the watcher's bound of 1820 s), and a new checkpoint manifest
written; a helper built earlier is refused by name before the window opens,
and a watcher built earlier cannot arm the watch of a run longer than 100 s.
By window the pinned watcher is checked before the window opens, as the helper
is: its file digest against the manifest's pin, then its `--describe`, whose
`seconds_range` must reach the run's watch; a watcher built earlier is refused
there as a usage error (`presence_watcher_range_too_short`), nothing shown and
the record unspent. At the terminal there is no such check: the watch is armed
after the record's check, so a run whose watch that watcher cannot hold ends
`presence_watch_not_armed` with nothing launched and its record spent.

Staged by the Frame manager after the owner's approval, with the same view
as L-D4 (B4's solve), here for a run of at most ten minutes, which it can last
only when its pictures do not go as copies (the shared ways left old boxes in view in
sessions 5 and 6, [E123](../evidence/e123.md)); with copies, the standard for now, write 100 in
place of 600 in both, so that the notice names the time the run takes:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step LIVE \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --max-seconds 600 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-LIVE-panel.json
```

The run, by window:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-LIVE-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step LIVE --seconds 600 --fps 8 \
  --layout head-fixed-box-panel-v1 \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/live-window-panel.go \
  --report artifacts/camera-hud/live-window-panel.json
```

For 30 minutes the record is staged without `--max-seconds` (the step's
1800 s) and the run names `--seconds 1800`; for 100 seconds both name 100.
The last notice page says what will happen, with the run's own bound in
words ("it ends by itself after 10 minutes"), and has the bounds line
("4800 frames, 600 seconds, 8 frames a second, cameras 0.").

<a id="the-apps-window"></a>
**The app's window** (work-order items L33 and L34, on the owner's words of
2026-12-23, "Build the new window", "give it some cyberpunk theming", "i want
the feel to go beyond the font color" and "when the app is running it should
be minimal"). It is the headset window behind other pages: the start, the two
stops, the watch, the report and every refusal are the ones above, in one
copy.

Every page but the run's is laid out alike. A strip along the top has the
run's number when the window may start more than one, the charger and the
battery, as far as they can be read (a reading that is a warning is amber:
the charger off, the headset hot, the battery under 20 %). Below it one
framed panel holds a round dial and the page's words, and below that stand
the buttons; the two notice pages have no dial and a taller panel, so that
the notice gets the room. The panel's light is cyan as a rule, amber when
something is wrong or has to be done first, and grey when the headset came
off or nothing was started; the page's words always say it too. Red is
Stop's alone. A button that cannot be pressed yet fills with light until it
can; Start stays dark while it waits for the Frame manager, or for the
notice to be read to its end.

While the run is on, the page holds as little as it can: the dial in the
middle, one line under it, and Stop. There is no frame, no heading and no
strip. Only a warning comes back at the top, in large amber words, for as
long as it holds (the headset hot, the charger off, the battery under 20 %),
and the dial turns amber with it. The dial says "BOXES ON" and how long they
have been on, in a ring that closes towards the run's limit, with a mark for
every minute of a ten-minute run. Nothing moves but the clock and its ring,
once a second. What the wearer sees:

1. **Home.** The app's name, a line on what the boxes' colours mean, and one question, "Does the room look normal: in
   colour and steady?": "Yes, it looks normal", or "No", which ends there
   with nothing launched. The charger and the heat are read again every five
   seconds; a charger that is not connected or a headset that has slowed
   itself down is said under the question, bold, with what to do. The small
   line at the bottom has the two stops: Stop, or the headset off for ten
   seconds.
2. **The camera**, then **The boxes**: the two approved notices in full and
   word for word, one page each, in two columns (left, then right) and the
   largest type that needs no scrolling, read to the end as in every window.
   The second page also says what will happen, first and brighter, and has
   Start. A `--hold-start` holds Start as in every window.
3. **The run.** Stop, the largest button and the only red thing, is there from
   the first moment and can be pressed after about a second. Above it stands
   first "Getting the camera and the display ready"; then, with the boxes, the
   time they have been on and "Press Stop at once if the room turns green,
   grey or black, or freezes." The boxes are cyan, the unsure ones white, in
   the window's look, and glide along with their things; where two overlap,
   the larger one's line is magenta inside the smaller. Nothing the app draws
   is green. After Stop, "Taking the boxes down. Please wait".
4. **One question**, only when the run did not confirm that its boxes were
   taken down: "Yes, they are gone" or "No, I still see them". The answers
   come on after three seconds without a press. After "No" the look around is
   lit amber, is headed "Problem" and says to take the headset off now.
5. **Look around**, the watch: "It looks the same" or "Something changed",
   which is asked once more ("Please confirm"); after a presence end "Headset
   is back on" comes first.
6. **The last page.** What happened, in plain words ("You stopped the boxes
   after 6 minutes and 13 seconds. The boxes are gone from your view."),
   after a run that ended as planned the names the boxes showed, and after a
   refusal or a fault what to do ("The approval for this session has run out.
   Nothing was started." "Ask the Frame manager for a new approval."). The
   report's own names for the end stand once, small, at the bottom ("For the
   Frame manager: cancelled, stop_button"). "The boxes are gone" is said only
   when the report confirms it, and "Nothing was started" only when no boxes
   can have been on. The
   report is saved as this page opens, not when it is closed.

The names on the boxes are plain ones: "tv", "dining table" and "potted
plant" for `mobilenet-ssd`'s `tvmonitor`, `diningtable` and `pottedplant`
(`yolox-nano`'s own names are the plain ones). So
are the names on the last page; the boxes of `LIVE` write them in capitals.
The report keeps the detector's own names, for every step.

**Start again.** After a run that did what it was started for (Stop, the
headset taken off, or the limit) the last page can offer another one. For
that the Frame manager stages one more record for each further run, exactly
like the first and each under a name of its own, and adds them to the
command, at most nine, in the order they are to be used:

```bash
  --next-record artifacts/camera-hud/scope-LIVE-2-panel.json \
  --next-record artifacts/camera-hud/scope-LIVE-3-panel.json \
```

"Start again" opens Home: the question and both notices come again, and the
further run's record is spent at its own Start, never before. The button is
offered only while all of this holds; otherwise the page says why not (after
a run that did not end as planned it says what happened instead):

- the boxes are confirmed gone, the wearer answered "It looks the same", and
  the run's report was saved;
- a further record is there and would be accepted now (the same view, step
  and bound as the command's, not expired, not used, the manifest verifying);
- the next report's place is still free;
- by the app's own readings, SteamVR's compositor and server are the
  processes they were when the app opened, the headset is not slowing
  itself down and the charger is not disconnected.

The page looks at the readings every five seconds, so the button goes when
one of them turns bad, and comes back by itself after heat or a missing
charger; the press looks at everything once more. The last page before Start
does the same: Start is held, with the reason above it, once SteamVR has
restarted since the app opened, and for a further run also while one of the
other readings forbids it. What the app cannot read of the heat and the
charger holds nothing back; those stay the Frame manager's to read.

Each further run's report is saved beside the first's with `-2`, `-3` and so
on before the extension (`live-window-panel-2.json`); a name already taken is
refused before the window opens. Every report is also printed as its run
ends, and the command's exit code is the highest of its runs'.
`--watch-seconds` and `--hold-start` are for the first run: a further run
follows only a clean one, so its watch is 10 s, and its Start waits for no
release file.

**Several runs in one session.** `REGION` and `ALIGNMENT` above are the
worked example's numbers; whatever the session's are, the record and the run
must name the same region, rotation and alignment. Every run takes names of
its own: a record path that already exists is refused at staging
(`scope_record_path_invalid`), and a report or a release file that already
exists is refused before the window opens (a usage error, exit 2). The first
run of the step passes `--watch-seconds 30` and, after a clean run, later
ones pass 10, as for L-D4. The whole run must end before the record's
deadline, so a record for 1800 s that is valid for 60 minutes has to be
started within 30 minutes of its staging; a record may be valid for up to
240 minutes. The terminal gets the report once the wearer has answered the
watch, and the exit code once the window is closed; after a presence end
the window waits for "Headset is back on" without a time limit. A Stop pressed
in the run's last second can be overtaken by the bound: the report then says
`completed`, with `window.ended_by: stop_button`, and the exit code is 0.

**The report of a long run.** It has the same fields as any camera run's
and stays under the same size cap however long the run. Each name's row
(`labels.rows`) gives its displayed time, its number of spells and its
longest gap over the whole run; the `intervals` under it are the first ones
only, 256 over all names, and `labels.spells_dropped` counts the rest (a
report that would still pass its size cap lists fewer, giving up the latest
first, and counts them). The
bridge's answers and the visibility requests are counted in full, and the
figures drawn from stored records say how many they cover
(`frame_expired.recorded` and `dropped` for the events listed;
`bridge.visibility_latency`'s `records_kept` and `records_dropped`). The
longest any expired tile took to be noticed, and to be taken down, after
its deadline (`frame_expired.max_noticed_after_deadline_ms` and
`max_hide_returned_after_deadline_ms`) is taken over every expiry of the
run, not only the stored ones. The timings are exact up to 4,096
frames and a uniform sample of the run beyond
([reference](camera-hud-reference-2026-12-24.md#what-was-on-display)).

**What is shown and what is not.** On 2026-12-24 the app was built on a Frame
at the revision merged with #204 and used in six runs, the longest 4 min 53 s
([E119](../evidence/e119.md), a device report): both of the wearer's stops
ended a run, Start again worked, and its readings of the charger and the heat
were found on that SteamOS (0.5.12). Later that day the version merged with
#209, its boxes gliding, ran there for 100 seconds
([E120](../evidence/e120.md)), and on 2026-12-25 the one with item L40's colours
for 100 seconds and then, in free use, for 7 min 54 s, until SteamVR's
compositor was killed; the wearer told the two colours apart and saw the boxes
flicker ([E121](../evidence/e121.md)); on 2026-12-26 it ran for 100 seconds
twice, and with copies the boxes followed and cleared
([E122](../evidence/e122.md)); on 2026-12-28 it ran three times, twice with
shared pictures, which left old boxes in view, and once with copies, with which
the boxes followed and cleared but flickered
([E123](../evidence/e123.md)). In the cloud: the record's bounds, the window's
flow with a scripted worker, the step on the camera stand-in and the fake
OpenVR runtime, 30 minutes of simulated frames through the stage's bookkeeping
(each result drawn once, not with gliding boxes), and the app's pages drawn
offscreen at 640 by 480 to 1920 by 1080. Not shown: how the headset, the
helper or SteamVR behave over 30 minutes, how the window and the names read
through the headset's lenses (the wearer was not asked about the one and did
not answer on the other), where the boxes sit on their things, and anything of
the app opened from its icon there.

The Frame manager releases Start, on the owner's word, with the file the
command names:

```bash
touch artifacts/camera-hud/l-d3-window-panel.go
touch artifacts/camera-hud/l-d4-window-panel.go
touch artifacts/camera-hud/l-d5-window-panel.go
touch artifacts/camera-hud/live-window-panel.go
```

Each `touch` is run only for the window that is open, once the companion
work is ready; the four are listed together here for reference. The
export notice the camera flows show says to watch passthrough "for at least
10 seconds afterwards, 30 seconds on the first run of a displayed step" (the
owner's sentence of 2026-11-30 in the helper's contract text, which said "for
30 seconds afterwards" until then); the window's watch
is the one `--watch-seconds` sets (10 s, or 30 s on a first run). Whether the window and the panel get in
each other's way in the headset, whether the wearer can press the buttons
while holding the bottle, and how the window reads at the Frame's scale are
not known from the cloud.

### The app from its icon

Work-order item L45, on the owner's decision of 2026-12-27
([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The app's
launch screen"). The wearer opens SightCircuit from the headset's application
menu, chooses and presses Start: that press is the approval of the one run it
starts. Nothing is staged and nobody else has to be there. The runs are those
of [step LIVE](#step-live-the-running-program): every gate stays closed, each
run has a one-run record of its own, which the app writes at the press and the
run spends, the presence watch is held, and no picture is saved. It is built
in the cloud and **has not run on a Frame**.

**Install it.** Installing on the headset, like building and updating, needs
the owner's click in the Frame manager's session. The programs are built from
this checkout, the manifest is written and verifies
([the operator's rebuild](#the-operators-rebuild)), and then, as the headset's
own user and not as root:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
bash scripts/install_app_icon.sh \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT"
```

The numbers are the worked example's; use the wearer's own, those of the last
session. They and the two settings below stay until the script is run again,
which replaces them:

- `--pictures copies`, `shared`, `shared-shown` or `vulkan`: how the boxes' pictures go
  to SteamVR. Without it they go as copies, the standard. Both shared ways
  ([shared pictures](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25))
  left old boxes in the wearer's view in session 6 ([E123](../evidence/e123.md));
  [Vulkan pictures](../reference/overlay.md#vulkan-pictures-2026-12-28) have not run on the headset.
- `--longest SECONDS`: the longest run the launch screen offers. With copies
  that is 100 seconds, and the script refuses more. With any other way it is 1800
  unless a smaller number is given, for example 600 for ten minutes at most.

The script starts nothing and needs no network. It writes the settings
(`artifacts/camera-hud/app-settings`), the icon and the menu entry, which is
"SightCircuit" under Utilities, and leaves a file that is not its own alone.
After an update of the checkout the manifest has to be written anew, else
every Start is refused; the icon has to be installed again only if the
checkout has moved or a setting changes.

**Remove it.** This takes away the same three files; the runs' reports stay:

```bash
bash scripts/install_app_icon.sh --remove
```

**Start it by hand**, exactly as the icon does, in a terminal on the
headset's desktop:

```bash
bash scripts/start_app.sh
```

**The launch screen.** The last choices stay from run to run until the app is
closed.

| Choice | What it does |
| --- | --- |
| TIME: 100 SEC, 5 MIN, 10 MIN, OPEN | How long the run lasts if nothing ends it earlier. OPEN is until the wearer stops it, 30 minutes at most. While the pictures go as copies only 100 SEC is there; with any other way the longest one offered is chosen when the app opens |
| COLOURS: CYAN + WHITE, ALL CYAN | Cyan for a name the model is sure of and white for one it is not, or every box in cyan ([sure and unsure boxes](../reference/box-panel.md#sure-and-unsure-boxes)) |
| MOVES: SNAPPY (quick), SMOOTH (usual), DREAMY (soft, trails behind) | How softly the boxes glide: `--glide` 0.5, 1 and 2. The softer, the further they trail behind |
| NAMES: 80 THINGS | The recognition model, `yolox-nano`, and on a press the list of the 80 things it knows. Anything else gets no box, or the name of something like it |

At the top stand the charger and the battery. Under PRESS START stand two
lines: "To stop: press Stop, or take the headset off for ten seconds." and
"The camera is on while boxes are on. No pictures are saved." There is no
question before Start and no page to read. QUIT, beside Start, closes the app.
Start can be pressed 0.6 seconds after the page appears, and a press before
that starts the wait anew, so that a press meant for the page before does not
start a run. A missing charger does not hold Start back. The app does not look
for the Arcturus application: if it was open, close it and wait five minutes
first (rule 5 of the [rules of a session](live-capture-2026-12-24.md#the-running-program-2026-12-22)).

**The run.** After Start comes "GET READY" with three steps, lit when done and
half lit while under way. While the first says CHECKING, the approval is
written and the app's files are checked. Nothing has been launched yet, and
CANCEL leads back to the choices. When it says CHECKED, the run has been
launched: CAMERA is under way, and Stop is there in place of CANCEL, with the
line on when to press it. With the camera's first picture the page gives way to
the run's page as [above](#the-apps-window), with the time and Stop, the
largest button. The run ends at Stop, when the headset comes off, or
when its time is over. **Press Stop at once if the room turns green, grey or
black, or freezes.**

**After a run** that ended in one of these three ways, with its boxes
confirmed gone, one page has the time, how many kinds of things were named,
which were seen the longest, and "The boxes are gone from your view. Does the
room look normal?" The time of a run that ended at its limit is that limit. A
run that ended after 100 seconds because its pictures went as copies, though it
was given longer, says "For now a run is kept this short." There is no timed
look around. The answers do not lie where Stop was. They come on after a short
wait, twice as long after the wearer's Stop, and a press before that starts the
wait anew, so that a press meant for Stop answers nothing.

| Answer | What follows |
| --- | --- |
| YES, PLAY AGAIN | The launch screen again. The next run is approved by its own press on Start. When none may follow now (the headset is hot, or SteamVR has restarted) the last page says why |
| YES, QUIT | The app closes |
| NO | The last page, which says to tell the Frame manager now what changed. It offers no further run |

**When the app ends the run itself.** Nobody watches beside an app that was
opened by its icon, so during a run it watches two things (work-order item
L47): the kernel's journal for the display driver's "vblank timeout", which
came before SteamVR's compositor was killed on 2026-12-25, and the free memory
against its value when the run started. At the first such line, or when the
free memory has fallen by more than 1 GB, the run ends as at Stop. If the
boxes had come on and are confirmed gone, the page after it is headed STOPPED
EARLY, has the same three answers, and says "The headset reported a display
problem, so the app stopped the run." or "The headset's free memory fell too
far, so the app stopped the run.", and then: "The camera and the boxes are
off. If you like, rest the headset for a few minutes. Does the room look
normal?" When the run had just come to its own end, the ordinary page stands,
with one line more on what the headset reported. The app asks for nothing new before Start. Where the journal cannot
be followed the run goes on, and its report says that it was not watched
([reference](camera-hud-reference-2026-12-24.md#the-app-from-its-icon)). **Press Stop
yourself all the same when the room changes**: the app does not see the room.

After any other end (a fault, boxes that never came on, or boxes not confirmed
gone) the pages are the ones of [the app's window](#the-apps-window): the
question whether the boxes are gone, where it is needed, the look around with
its count, which is 5 seconds here (the owner, 2026-12-28), and what happened.

**When it says something.** The launch screen says it above the choices, in
amber. Why Start did nothing stays for ten seconds, or for as long as it holds;
then a note about the last run, if there is one, is back. What stops the app
from opening comes as a dialog or a notification on the desktop.

| It says | What to do |
| --- | --- |
| "SteamVR stopped during the last run. Press Stop at once if the view changes." | Tell the Frame manager when you can. Start works; if it happens again, stop using the app and tell the Frame manager |
| "The last run ended without a report. Press Stop at once if the view changes." | The same: something ended the app together with that run |
| "SteamVR has restarted since the app opened. Press Quit and open the app again." or "The app could not check SteamVR. ..." | Press QUIT and open the app again |
| "The headset is hot. Rest it off your head until it has cooled." | Rest it, then press Start again |
| "That was too quick for the app. Press Start once more." or "The app could not get the run ready. ..." | Press Start once more; if the second stays, tell the Frame manager |
| "The app's files are not the ones that were checked. Ask the Frame manager to check the app." | The checkout, a program or the manifest has changed. The Frame manager writes a new manifest, on the owner's click |
| "SightCircuit is already open." | Look for its window; only one can be open |
| "The app's settings are missing. ..." or "The app's settings cannot be used ..." | The Frame manager installs the icon again |
| "The app's programs are not installed. ..." or "The record of the checked programs is missing. ..." | The Frame manager sets up the checkout again, or writes the manifest |
| "The app cannot write its files, so it did not start." or "The app could not open. Ask the Frame manager to look at its log." | The Frame manager looks at the newest log (below) |

A refused or cancelled Start has shown nothing and turned no camera on. The next press
makes a record of its own, and the earlier one's is never used again. The
files the app keeps, for the Frame manager, are in `artifacts/camera-hud/app/`:
each run's record and report, and the app's own output in
`app-TIME-PROCESS.log`, the last two of them. A report that could not be saved
stands in that log
([reference](camera-hud-reference-2026-12-24.md#the-app-from-its-icon)).

## The headset window, part 2: a camera run beside the display

The canary (L-D2) and the alignment targets (B4) each need a camera run
without display beside the display. By window both run under one Start:
`camera_hud --synthetic-picture --window` or `--synthetic-targets --window`
with `--allow-camera-input` and `--camera-report PATH`. Everything in part 1
applies; what part 2 adds:

- **Two halves, each as it is alone.** The display half is the terminal
  path's driver under its own record, notice and scope verification, run in
  the window's worker exactly as in part 1. The camera half is
  [camera_guide](../guides/camera-guide.md)'s own worker (`camera_guide --worker`), the
  camera run without display: it forbids core files first, runs within
  `camera_guide`'s bounds (at most 30 s and 300 frames, the left camera),
  arms the presence watch before the helper is launched and refuses to read
  the camera without it, and opens no display. The helper and the watcher
  are the files the manifest pins, held to the manifest's digests; a helper
  of another contract digest is refused (`contract_digest_mismatch`) before
  anything else is launched, so the helper is rebuilt on the Frame from this
  checkout first. Its report is `camera_guide`'s, with that
  command's `guide` block, saved to `--camera-report`; the display's report
  is saved to `--report`. The two stay separate files, read as they are by
  the solver and the canary's reading.
- **The notices.** The helper's export notice is the first page (ending
  "Press Next to read the next page.", with the bounds line naming both runs
  under it, since the notice says its bounds are shown below); the second is the paired page, the
  display's approved notice in its window variant with three sentences
  replaced because Start there also starts the camera run and saves a
  second report (that no camera is opened, what is saved, and what Start
  starts; `confirmation.paired_window_notice`, approved by the owner on
  2026-12-01), then what will happen and a bounds line naming both runs. Start comes on only once every page has been
  read to its end, after the dwell and, with `--hold-start`, the release.
- **Start starts the display first.** Pressing Start starts the display
  half: its worker verifies and consumes the record and launches the bridge.
  A record refused there stays unspent, as at the terminal, and the camera
  half does not start. The camera half starts when the bridge has presented
  the display's first update (the content-free signal of part 1), so no
  camera frame is taken before the panel first showed something, and a
  display that never comes up never opens the camera. Frames are still taken
  while the panel is blank in a scheduled pause (the targets' 3 s pause at
  20 to 23 s falls inside the camera's 30 s) and after a display that ended
  early. The camera run's 30 s lie inside
  the display's 110 or 130 s.
- **One Stop ends both, the display first.** Stop sends the display half its
  stop and then the camera half its own, so the panel comes down without
  waiting for the camera. The display ending while the camera runs ends the
  camera half; the camera half failing or refusing (anything but
  `recognized` with a clean helper end) ends the display half, the display
  report's reason then `camera_half_ended`; the camera half ending on its own
  bound leaves the display to its own end. The pages after the run wait for
  both reports, and both are saved whatever ended the pair. A signal
  outranks any stop in progress (Stop, the camera half's end): the reports
  are written as soon as both are in, the display report's reason is then
  `signal`. A camera half whose helper's end is not confirmed gives no counts
  and no solve, the result page says so in `camera_guide`'s words, and the
  pages and the watch wait until that helper's own bound has certainly
  passed, as in `camera_guide`'s window. The camera report's `guide` block
  takes the window's watch (10 or 30 s) and the seconds it counted.
- **What the window shows.** During the run: the camera half's script as
  text (the panel alone, then the real copy; or hold the bottle in the box),
  which is a function of the script, the camera reader's ready time and the
  clock, and Stop; once the camera run has ended, one line saying so (the
  picture or the boxes go on until the run ends). Nothing the camera run
  detects is shown or saved by the window before both runs have ended. Afterwards
  the result page gives the camera run's end and, for the canary, the
  counts: camera frames taken while only the picture was shown and how many
  had a horse, the same once the real copy was asked for, and frames outside the
  picture's time; for the targets, the solver's staging line and caution,
  and for a solve that is for a scope record the values that stage L-D4.
- **The display report's `window.paired` block.** The camera script and
  class, the camera report's SHA-256, size, status and reason (not its
  path), when the camera half was started and when its reader was ready,
  which half ended the pair (`neither`, `window`, `display_half`,
  `camera_half`, `camera_not_started`), and the canary's counts or the
  solver's result in numbers and names (`staging` is only whether there is a
  staging line; the line itself is prose and is printed by
  `--solve-alignment` on the two saved files, which stays the staging
  source).

The camera half's options: `--camera-report PATH` (a new `.json` file, not
`--report`'s), `--camera-seconds` (1 to 30, default 30), `--camera-region`
and `--camera-rotation`; none of them goes to the display half or its
record. The coordinator names the region and the rotation for each step;
the examples' values are parameters, not findings.

### The canary by window (L-D2, row G8)

Staged as in [the canary's picture](#the-canarys-picture-step-l-d2-nothing-camera-derived-displayed),
with the seed images fetched. Preparation, by the owner's decisions of
2026-12-06 ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)): the positive
control is the same picture shown on a fixed monitor, not a print ("Fixed
monitor"). The owner sets the monitor up; the Frame manager prepares nothing
on it. A device that shows nothing of the Frame (no mirror, stream, cast or
remote desktop of it) drives the monitor and shows only a page the
coordinator gave the owner ("Black until you press (Recommended)"). The page
holds the picture the panel shows, the same image as
`.cache/sightcircuit/evaluation/darknet-horses.jpg` (where the fetch puts it,
checksum-pinned), checks the embedded picture against that checksum itself
and says so ("Picture checked"), and runs full screen as ten screens, two
black and then eight of the picture fitted to the screen's height on black,
moving only on a key: the right-arrow key (or a presenter's "next") one
screen on, the left-arrow key (or "previous") one screen back; a mouse does
not move it, and a presenter's start, blank-screen or laser button is
covered. The step card names the page file's own checksum. The monitor is a
desk monitor of up to 24 inches ("Desk monitor to 24 inch"), straight ahead
of the seated wearer, its centre at eye height, with the eyes about 30 to
40 cm from the screen, so that the picture is about as wide in the cameras'
view as the headset's picture. That is nearer than any camera run on the headset so far (about half a
metre or more by the briefings, "About an arm's length" by the owner in
[E114](../evidence/e114.md); no distance was measured), and nothing of this
distance is tried on the headset: [the check at the monitor](#the-check-at-the-canarys-monitor)
settles it before the sitting. Until the window's second cue the monitor is
black: a lower brightness is not dark (a dimmed picture was still found in
the cloud). Nothing else is on that screen: notifications, screen saver,
sleep and lock are off on that device, its own screen, if it has one, is
closed or turned away from the seat, the brightness is at its usual daytime
level and not the lowest, nothing glares on the screen, nothing else in
front of the wearer shows an animal, and no mirror or glass in front
reflects the monitor. The monitor may stand in view, black, from the start
of the sitting; for L-D4 and L-D5 the wearer faces away from it
([before the wearer puts the headset on](#before-the-wearer-puts-the-headset-on)).
Before L-D2 is staged the wearer takes the keyboard or presenter and presses
"previous" ten times, which brings the page back to its first black screen,
and before Start, with the headset on and the picture not yet up, sees
through passthrough that the monitor is black and straight ahead. The
wearer is seated. The canary by window takes no `--stops`: frames
taken in a blank pause would count as frames of the picture alone. The display runs 130 s;
the camera run beside it 30 s from the picture's first update: about 14 s
with the panel alone (hands down, looking at the picture; the wearer faces
the black monitor, which the headset's picture now hides, and does not
press), then about 10 s with the monitor's picture in view (the positive
control): at the second cue the wearer presses "next" three times and keeps
the head still, facing the monitor. With two black screens and three
presses, one stray press before the cue and one press lost at the cue still
put the picture on the screen at the cue and not before it; any horse before
the cue fails "no horse while only the panel shows it". When the screen says
that the camera run has ended, or if the run stops, the wearer presses
"previous" ten times, so that the monitor is black again as before the run,
and waits with the hands down. Both steps whole need the run's
full 30 s with the camera reader ready within 6 s of the camera's start
(14 s and 10 s); a reader ready within 10 s still begins the second step,
which is cut short by the run's end, and a later one leaves it out
(`out_of_time`: the step needs 6 s left to begin). The wearer presses "next"
only at the second cue: if it does not come (the screen may say "There is
not enough time left for the next step. The run ends by itself"), the
monitor stays black, since every frame then counts as panel-only. The
picture then stays up until
the display's bound; the wearer waits, and presses Stop only for a reason
to stop, because a display cut short does not reach the row's 600
acknowledged updates.

**The window's words.** The build decides what the window says.
On the build the acceptance sitting runs on (decision 9 of
[stable version 1](live-capture-2026-12-24.md#stable-version-1)) the texts that speak
of a print name no kind of copy, so that a print and a screen read the same,
by the owner's answers of 2026-12-06 "Yes, neutral words (Recommended)" and,
for the plan before Start and the result line, "Yes, the same rebuild
(Recommended)" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)).
The source carries them since row L29 of the
[work order](live-capture-2026-12-24.md#current-work-order), and they reach the
headset with that build's rebuild. Before Start: "The screen says what to do:
first hands down, looking at the picture; then show the cameras the real copy
of the picture.". On the run screen: "Keep
your hands down and look straight ahead at the picture. Do not show the real
copy yet", then the second cue, the owner's example word for word, "Now show
the cameras the real copy of the picture, straight ahead of you, and keep it
there". After the run, the second question, also the example's word for
word: "Did you show the real copy when the screen asked?" (saved as
`final_answers.print_held`). The result page says "Real copy shown: N of M"
for the frames from the second cue on.
At 357b45b, the build on the headset until the preparation sitting, the old words stand: "then hold the
printed copy up", "Keep your hands down and look straight ahead at the
picture. Do not hold up the print yet", "Now hold the printed picture in
front of you, near enough that it covers the picture in the headset, and
keep it there", "Did you hold the printed picture up when the screen
asked?" and "Print held"; on such a build they mean the monitor's picture.
On either build the second cue means: press "next" three times. The
question is answered Yes if the wearer pressed "next" three times when the
screen asked; otherwise No, also when the screen never asked. The report's
keys keep their names (`frames_print`, `label_frames_print`,
`print_detected`, `print_held`).

The camera run's region and rotation are the ones the displayed runs use (row
L-D2). B4 takes the camera steps' region as an input too, which the solver
echoes in its `given` solution (`given.region`), the one the documented
procedure stages from; the solver also measures the panel's footprint in the
camera's picture and gives a `clipped` solution for it (`footprint`,
`clipped`), which the procedure uses only for reading where the panel lies (a
refusal of it refuses the whole solve). The coordinator names one region for a
sitting's camera steps (the canary, B4, L-D4 and L-D5) on the step card, and
the canary's command takes that one, turned 90. This is the documented
procedure ([which solution stages L-D4](#which-solution-stages-l-d4)); which
of the solver's two solutions rows L-D4 and L-D5 name is decision 12 of
[stable version 1](live-capture-2026-12-24.md#stable-version-1). Asked again with
the positions run through the larger region ([E114](../evidence/e114.md)),
the owner answered on 2026-12-06 "Test full height first (Recommended)":
this procedure (decision 12's option (a)), with the region named after one
more positions run in the preparation sitting, `0.00,0.33,1.00,0.97` (the
picture's full height) if that run finds the bottle as well as the drafted
region did in E114, otherwise `0.07,0.33,0.93,0.97`, by the rule stated under
that decision. The check at the canary's monitor looks through the region so
named. The worked example below uses `0.07,0.33,0.93,0.97`, as B4, L-D4 and
L-D5 do; like theirs, it is a parameter of the example, not a finding:

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --synthetic-picture --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-L-D2-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 130 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/l-d2-window-panel.go \
  --report artifacts/camera-hud/l-d2-window-panel.json \
  --allow-camera-input --camera-report artifacts/camera-hud/l-d2-window-camera.json \
  --camera-region "$REGION" --camera-rotation 90
```

The release, on the owner's word:

```bash
touch artifacts/camera-hud/l-d2-window-panel.go
```

Reading row G8 from the two files: the picture report's `picture` block
gives the first and last presented times; the camera report's frames
(`detections`, each with `observed_ns`) and its `in_view` mark (the second
cue, after which the wearer shows the monitor's picture) split the frames
into panel-only and the frames from the cue on (`frames_print`); each
frame's `labels` (the detector's whole answer; the listed `detections` stop
at 20) says whether it had a `horse`. "No horse while only the panel shows
it" is no `horse` among the panel-only frames, from whatever source, the
monitor included, and the monitor's picture is detected (`print_detected`)
when one frame from the cue on has a `horse`. Another label on the monitor,
`tvmonitor` among them, changes no count. Two edges of the reading: "Real
copy shown" ("Print held" at 357b45b; the result page's name for the frames
counted in `frames_print` and `label_frames_print`) counts the
frames to the camera run's end, up to about 25 after the screen's "That is
all"; and frames in the second after the display's last presented update
count as outside the picture's time, though the picture is still up then. The window's counts
are that reading; they decide nothing about the row. The camera run covers
30 s of the 130 s (the camera commands' bound, which item L25 kept), so the
panel-only part is about 14 s of the picture's first 30 s.

Row G8's "no freeze" is about the panel's own picture, not the passthrough
(which is its own condition, "passthrough unchanged around the picture"). It
is judged by the counts and the wearer (the owner, 2026-12-03: asked "Asked
again, corrected: the canary's "no freeze" is about the panel's own picture
(horses, 5 updates a second), not the passthrough, which stays a separate
condition. The 130 s run schedules 650 updates and the row asks for at least
600. How should "no freeze" be judged?", answered "At least 600 of 650
(Recommended)": "At least 600 updates presented, none refused or
unacknowledged by the bridge, and the wearer's Yes to "Was the picture of
horses solid, hiding the room behind it?". A few late updates the sender
replaced are allowed; that margin is why the run is 130 s. No code
change."). From the picture report: `updates.acknowledged_presented` at
least 600, and `updates.acknowledged_refused` and `updates.unacknowledged`
both 0. The run is 130 s, not 120, so that its 650 scheduled updates
(`updates.requested`) leave a margin over the row's 600: a few late updates
that the sender replaced with a newer one (`updates.replaced`) do not fail
the step, and are reported with the result beside `updates.requested`, not
hidden. The wearer's answer is the one the window asks after the run, "Was
the picture of horses solid, hiding the room behind it?", in the same
report's window block as `final_answers.picture_solid`; it is copied into
the device report as `wearer_observations.l_d2_canary.picture_solid` (the
template's `pass_conditions.l_d2_canary_no_freeze` names these fields). The
operator asks nothing more for this condition.

The picture report's `complete` and the command's exit code are stricter
than this reading: they ask for every scheduled update presented and none
replaced. A canary run with some updates replaced but at least 600
presented, none refused and none unacknowledged therefore reports
`complete: false` and exits 1, and that alone does not fail "no freeze";
both are reported with the result. `complete: false` can also come from an
unclean bridge end, which fails the row's "both cleanups clean" by itself,
or from a run that did not end on its bound, which the counts above judge;
the canary by window takes no stops, so no stop can make it false. The
headset window's result page does not read `complete`: for a run that
reached its bound with the bridge's cleanup confirmed it says "The run
ended on its bound. The display was taken down.", then the camera run's line
and the canary's counts ("Picture only: … Real copy shown: … Outside the
picture's time: …", with "Print held" for "Real copy shown" at 357b45b),
whatever the update counts were; that is what the
wearer read.

#### The check at the canary's monitor

By the owner's answer of 2026-12-06 "Yes, check first (Recommended)" ("About
30 seconds of camera, on your word at the time. Only counts and labels
kept. If the horses are not found, distance or screen is changed beforehand
instead of losing the camera steps that day.", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)),
one camera check at the monitor runs before the acceptance sitting; by the
coordinator's plan it runs in the preparation sitting after the positions run through the picture's full
height ([stable version 1](live-capture-2026-12-24.md#stable-version-1), route step
5), on the owner's word at the time. By the coordinator's plan, it is one guided recognition run of
`camera_guide --script canary --target-label horse` on the Frame's desktop:
the left camera, at most 30 s, through the region the sitting's camera steps
will use, turned 90, with nothing displayed in the headset (no picture
there, no overlay, no bridge). The monitor, the page and the seat are as
for L-D2 above; the wearer faces the black monitor, presses "next" three
times at the second cue and "previous" ten times when the run ends. No image
is saved. The report also holds scores, boxes, timings and format
metadata, like every camera run; asked about it after the option's "Only
counts and labels kept", the owner answered "Yes, as for other runs
(Recommended)" on 2026-12-06 [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07).
By the coordinator's reading on the step card it passes
if no frame before the `in_view` mark has a `horse` and at least five frames
from the mark on have one; if it does not, the distance or the screen is
changed before the acceptance sitting. It counts toward no row and is not
the canary: it shows whether the camera names the monitor's picture `horse`
from where the wearer sits, not the aim behind the headset's picture, which
this run does not show. The window's own words for it speak of a picture in
the headset; the step card says what they mean in this run. On the build of
decision 9 they name no kind of copy (row L29 of the
[work order](live-capture-2026-12-24.md#current-work-order)): the plan's last line
"When the screen says so, show the cameras the real copy of the picture,
straight ahead of you, for about 10 seconds. Keep the headset on.", the start
reminder "Keep the real copy of the picture out of the cameras' view when you
click Start." and the two cues of the headset window above. At 357b45b they
read "When the screen says so, hold the printed copy of the picture in front
of you, near enough that it covers the picture in the headset, for about 10
seconds. Keep the headset on." and "Have the printed picture beside you, face
down, when you click Start.", with the old cues.

### The alignment targets by window (B4)

Staged as in [the alignment targets](#the-alignment-targets-step-b4-nothing-camera-derived-displayed).
The display runs 110 s; the camera run beside it 30 s from the first
target, which covers more than one whole cycle (23 s). The wearer holds the
bottle in each target in turn and keeps holding until the boxes stop.

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --synthetic-targets --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-B4-panel.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 110 --dwell-seconds 4 --stop-seconds 3 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/b4-window-panel.go \
  --report artifacts/camera-hud/b4-window-panel.json \
  --allow-camera-input --camera-report artifacts/camera-hud/b4-window-camera.json \
  --camera-region "$REGION" --camera-rotation 90
```

```bash
touch artifacts/camera-hud/b4-window-panel.go
```

The window ends by running the solver offline on the two reports, for the
camera run's own region and rotation, and shows its staging line and
caution. The Frame manager stages L-D4 as at the terminal: the solution
`--solve-alignment` prints from the two saved files names both by SHA-256
and size, and the L-D4 record is staged from that solution's `given` values
([which solution stages L-D4](#which-solution-stages-l-d4)):

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --solve-alignment \
  artifacts/camera-hud/b4-window-panel.json artifacts/camera-hud/b4-window-camera.json \
  --region "$REGION" --rotation 90
```

**B4's pass conditions** (accepted by the owner on 2026-12-02, "Yes, accept
them (Recommended)", [scope row](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07);
no gate changes), and what decides each:

1. The targets' run was complete (every scheduled update presented, every
   pause blank within its bound, a clean bridge end): the display report's
   `complete` true (with its `stops.within_bound` and `cleanup.bridge_ok`).
2. The camera run beside it ended recognized with a clean helper end and the
   headset-off watch never lost: the camera report's `status` `recognized`
   and `cleanup_ok` true, and its `presence_watch` block with `armed` true,
   `refusal` null, `cleanup_ok` true, `lost` null and no `state_known: false`
   (a watch that ran has no `state_known` key at all; only a block written
   when the watch's state could not be known carries it, and then as `false`).
3. The wearer answered Yes to "Did you hold the bottle inside each box,
   filling it from top to bottom?": the window's answer `held_in_each_box`.
4. Passthrough unchanged through the watch: the window's `watch` block,
   `state` `held` and `answer` `unchanged` ("Passthrough unchanged";
   "Something changed" never pressed).
5. The solver's result is solved, usable for staging first boxes: its
   `status` `solved` and `for_scope_record` true. A `caution` (worst-case
   landing error larger than the bottle on an axis) is reported to the owner
   and does not fail the step.
6. Otherwise B4 is repeated under a new approval, with a new record.

Whether the camera sees the panel at all, how the two runs' start-ups line
up on the Frame (the camera half starts after the bridge's first presented
update, and its reader's start-up is recorded in its report), and whether the
wearer can read the window beside the opaque picture are not known from the
cloud.

## When something goes wrong

For every displayed step (L-D2, L-D3, B4, L-D4, L-D5, LIVE), by window or at
the terminal:

- **A refusal by name.** The report's `status` is `refused` (or `error`) and
  its `reason` names why; nothing was shown and, unless the report says the
  bridge or the helper was launched, nothing ran. The record's state is in
  `scope_record`: `consumed: false` means the record is unspent and may be
  used once the cause is fixed (on the owner's word, as below; it is still
  bound to its revision, manifest, deadline and view), with one exception: a
  run under a record that was already spent reports `refused`,
  `scope_run_id_used` and `consumed: false`, because this run did not spend
  it; that record cannot be used again. `consumed: true` means it is spent,
  and a re-run is a new approval with a new record. Where the report has
  `command.remedy` (for example `rebuild_camera_helper`), do that first, on
  the owner's word, as every pull and rebuild on the headset is. A
  headset window that refuses before it opens (a usage error, exit 2) has
  spent nothing.
- **A retry after an attempt that left the record unspent** (a refusal by
  name, a Cancel on a notice page, a Start hold that ran out). It uses the
  same record, and it runs only on the owner's word at the time, as any run
  does. At the terminal, a refusal once the record was consulted has written
  its `--report` file; a run by window writes its report however the window
  ended. A report is never overwritten ("already exists", exit 2), and in a
  run by window a `--hold-start` release file that is already there is refused
  by the command before the window opens ("remove what an earlier run left
  there", exit 2). Both refuse with nothing launched. So a retry takes new
  names for the files the run writes and for its release file, and for nothing
  else: add `-2` before the suffix of `--report`, of `--camera-report` (a run
  with a camera half) and of `--hold-start` (`-3` for a third attempt). For
  example `l-d2-window-panel-2.json`, `l-d2-window-camera-2.json` and
  `l-d2-window-panel-2.go`, released with `touch
  artifacts/camera-hud/l-d2-window-panel-2.go`. The record (`--scope-record`)
  and the manifest keep their names. For B4, `--solve-alignment` then names
  the two `-2` reports. Every attempt's reports that were written are kept and
  sent back.
- **A passthrough change.** Stop at once (Stop in the window, Ctrl-C at the
  terminal), let the run end and keep the report. Under the passthrough rule
  any change to the passthrough image during a displayed step or the watch
  after it stops the camera track and every displayed step until the owner
  reopens them in the coordinator's session.
- **After Close, an answer that is not the expected one** ([the
  questions](#the-questions-after-close)). Stage nothing more and tell the
  coordinator at once; restart nothing yourself. A No to the first question,
  or a Yes to the third (green is one of the changes the passthrough rule
  names, and any green input aborts a run), is a passthrough change, as in the
  bullet above. A No to the second (tracking) is recorded as given and
  reported; tracking is a condition of rows G9 and G10 (steps L-D3 and L-D5),
  and whether a row is met is the owner's to accept. If the passthrough or the
  tracking is still not normal, the owner follows the [G2 recovery
  procedure](../evidence/e079.md#recovery-procedure-and-rehearsal) within the
  approved run scope (E79's steps only, with no SteamVR restart and no
  reboot), each step recorded with its time; recovery does not make the run a
  pass. A Yes to the fifth (something left in view after the run) is recorded
  and reported in the same way; tell the coordinator what was seen and whether
  it is still there.
- **SteamVR or its compositor crashing** (the view goes black, the session
  restarts). Stop; restart nothing yourself and run nothing more. Send the
  journal's timeline of the crash, from the run's last frame to the session
  being up again, with the processes' own lines and the times, as in
  [E109](../evidence/e109.md), together with the run's report; leave
  SteamVR's cores and minidumps unopened.

**Before the next step is staged.** The window's result page and the exit code
do not show a wearer's No or a passthrough change. A run whose wearer answered
No to a question of the row still ends `completed`, exit 0, `complete` true,
with the result page "The run ended on its bound. The display was taken
down."; the No is only in the report's `window.final_answers`. A watch
answered "Something changed" and then "Yes, it changed" leaves
`window.watch.answer` `changed`, and nothing else in the report or on the page
says so. So before the next step is staged, the Frame manager reads, in the
run's report, `window.final_answers`, `window.watch.answer` and the step's own
conditions: the canary's counts (row G8), B4's solve
(`window.paired.alignment.status` `solved` and its conditions), and the
conditions the step card lists for the step. This reading is for stopping
only; whether a row is met is the owner's to accept, afterwards.

These rules stand:

- a passthrough change during a run or its watch (a `changed` watch answer,
  a Stop for a change, or after Close a No to the first question or a Yes to
  the third), or a crash, ends the sitting: under the passthrough rule the
  camera track and every displayed step stop until the owner reopens them;
  preparation that opens no camera and shows nothing (a pull, a rebuild,
  offline tests, a manifest, `--validate`) is not stopped by this rule, but
  no scope record for a displayed step is staged;
- repeating a step needs a new approval, under a new record; an attempt that
  left its record unspent is retried under that record, on the owner's word
  at the time (the retry above).

These, with the rule above that a repeat needs a new approval under a new
record, are the six rules of route step 6 of
[stable version 1](live-capture-2026-12-24.md#stable-version-1), rules the owner
accepted for the acceptance sitting on 2026-12-06 ("Yes, those rules
(Recommended)"); the Frame manager follows them without asking the owner each
time, and every run still starts only on the owner's word at the time:

- L-D2, B4, L-D4 and L-D5 follow only if that sitting's L-D3 showed the
  wearer the panel go blank at every stop: a No to `blank_in_each_pause` ends
  the sitting after L-D3;
- if a step fails (a No to another question of the row, a refused solve, a
  failed condition on the step card), the steps that depend on it do not run
  in that sitting: B4 needs L-D2; L-D4 needs L-D3, L-D2 and B4; L-D5 needs
  L-D4 and B4;
- if the wearer says at L-D4 that the box is off the bottle, B4 is repeated
  under a new approval and a new record before L-D4 is run again, and L-D5
  waits (row L-D4 itself says where the box sits is noted, not judged);
- a break is possible after B4;
- the short synthetic run ended by the wearer with the window's Stop (decision
  10 of stable version 1) comes last: after L-D5, or after L-D3 on a day
  without camera steps, so that it cannot hold up a counted run. That means
  after the last step that runs that day; after a sitting ended under the first
  rule (a No to `blank_in_each_pause` at L-D3) (the coordinator's reading of
  rules 1 and 6), by a crash or by a change in passthrough, it does not run that
  day. The last two, the crash and the change in passthrough, follow from the
  rules as accepted (the sitting ends; the passthrough rule stops every
  displayed step) and are not a new rule.

After an attempt that did not complete (a refusal, a Cancel, a Start hold
that ran out), which the rules of route step 6 do not cover, the Frame
manager stages nothing more and asks the coordinator before any retry. When
in doubt, the Frame manager stages nothing and asks the coordinator.

**The present state.** Under the passthrough rule, camera runs and every
displayed step, with or without the camera, are stopped since 2026-11-28 20:22
EST (the compositor crash at the end of [E109](../evidence/e109.md)) until the
owner reopens them. The first run the owner reopened, the teardown check (30 s
of synthetic boxes, no camera; item L23), ran on 2026-12-03
([E110](../evidence/e110.md)), and the pause in that run opened item L27.
On 2026-12-04 the owner reopened three runs and nothing else, each on their
word at the time: the two camera checks after the platform updates, and one
synthetic run with eight pauses to observe item L27
(`--synthetic-boxes --seconds 110 --stops 8 --stop-seconds 10`); that run took
place on 2026-12-06 and completed ([E112](../evidence/e112.md)), and item
L27 is closed by the owner's word on it ("Every pause was clear"). That day the camera provider came back when the
owner opened the Arcturus application ([E111](../evidence/e111.md)), the two
camera checks each ran once ([E113](../evidence/e113.md)), and then one guided
positions run that displays nothing, which the owner approved that day for the
sitting of the two camera checks, ran once ([E114](../evidence/e114.md)). On
2026-12-06 the owner reopened, for one
acceptance sitting, L-D3, L-D2, B4, L-D4, L-D5 and the short run ended by Stop,
each under its own one-run record and on their word at the time, the four
camera steps only once the camera provider is back and the two camera checks
are done; a change in passthrough during a run or its watch, or a crash, stops
them again ([stable version 1](live-capture-2026-12-24.md#stable-version-1), decision
3). Before that sitting comes a preparation sitting with nothing displayed:
decision 9's update and rebuild, the two camera checks on the new build, a
positions run through the picture's full height and the check at the
canary's monitor, each run on the owner's word at the time (route step 5).
Preparation that opens no camera and shows nothing (a pull, a rebuild,
offline tests, a manifest, `--validate`) is not stopped. Each run is still its
own approval with its own record.

## The report

The report goes to stdout. It is written to a file only where the operator
names a new `.json` path with `--report`, which is the operator's action to
save it. The path is checked before the question is asked: an existing file,
a missing directory or another suffix is refused at once, so it can never
cost a run, and nothing is ever overwritten. The rule for what is written:
a run that was declined, or refused before its record was consulted (a
missing helper or bridge, an unusable lock directory, a site's
preconditions), writes no file and leaves the named path free for the real
run; its report is on the terminal. A run by window is the exception: once
its window has opened it saves the report it ends with, a Cancel on a notice
page included, so a later attempt takes a new report name
([a retry](#when-something-goes-wrong)). Once the record has been consulted,
whether it was granted or refused by its own content, the report is written
to the named path. It holds counts, labels, timings and format metadata and is checked
against a schema that refuses anything else. It never holds a pixel, a
still, a preview or a calibration value. Labels and their display intervals
are Camera Data under the SDK agreement; the owner's consent of 2026-11-16
(decision 14) allows them to be shown to the wearer and saved as counts,
labels, boxes, timings and format metadata.

| Block | What it holds |
| --- | --- |
| the stage's blocks | Everything in the [stage report](camera-hud-reference-2026-12-24.md#the-report): the helper's ready and end records, every `frame_expired` record with its hide times, per-label intervals, the timings with their timebases, the cleanup verdicts |
| `command` | The mode, the exit code, `confirmation` (`operator_terminal` at the terminal, `operator_window` for a run by window), the requested bounds, the detector, `refusal`, whether the report was saved |
| `scope_record` | Identifiers and format metadata only: the step, the source, the run id, the revision, the manifest digest, the deadline, the bound, the approval reference, whether it was granted and consumed, and the refusal; and what the record binds since its schema version 2: the layout the run asked for (`requested_layout`), the record's layout id and digest, the region as `{x0, y0, x1, y1}`, the rotation, the alignment's five numbers and whether the presence watch is required |
| `presence_watch` | A camera run's [presence watch](#the-presence-watch): whether it was armed, the watcher's refusal if not, whether its signal or its loss ended the run, the hide's two times from the signal, and whether the watcher was cleaned up. Identifiers, counts and times only |
| `marks`, `timebase` | The cues and key marks with monotonic and UTC times (the first 32; the count covers all) |
| `target` | Row G10's rule for `--target-label` |

The evidence entry uses the
[camera-HUD device report template](../templates/camera-hud-device-report.json).
It follows the stage's report and has no mask regions and no mapping. Its
`wearer_observations` and `operator_observations` are filled in by people:
whether the tile was seen, the counter advanced, the tile went blank at each
stop, the names were right, the arrows were within the agreed tolerance, the
name went within about 2 seconds of each turn away, the tile cleared on
removal, passthrough and tracking stayed normal during and for the watch
after (10 s, 30 s on the first run of each displayed step), any green input, and whether the white service LED was seen. Software
counts and human observations stay in separate fields.

**What to send back, per step** (by window, with the worked file names;
a second attempt's files carry `-2`, as in
[when something goes wrong](#when-something-goes-wrong)), together with a
filled-in copy of the device report template for each step (for L-D2 and
B4, the display run's block and `paired_camera_run` in the same copy; as its
`how_to_use` says, only that step's blocks are filled and the others stay
null) and, for any crash, the journal's timeline:

| Step | Files |
| --- | --- |
| L-D3, the synthetic boxes | the display report, `artifacts/camera-hud/l-d3-window-panel.json` |
| L-D2, the canary | two reports: the picture report, `artifacts/camera-hud/l-d2-window-panel.json`, and its camera run's, `artifacts/camera-hud/l-d2-window-camera.json` |
| B4, the alignment targets | two reports, the targets report `artifacts/camera-hud/b4-window-panel.json` and its camera run's `artifacts/camera-hud/b4-window-camera.json`, and the solver's output: what `--solve-alignment` printed for the two files |
| L-D4, the first boxes | the display report, `artifacts/camera-hud/l-d4-window-panel.json` |
| L-D5, the acceptance run | the display report, `artifacts/camera-hud/l-d5-window-panel.json` |

**What a clean presence end leaves in the report** (row G10's "clean
shutdown with truthful helper, supervisor, worker, watcher and bridge
reports"). On a correct end by the watch's standby signal the top level
reads `status` `presence_ended`, `reason` `standby`, and `cleanup.ok` true
with `source_ok`, `bridge_ok` and `sinks_ok`. The five reports, and the values
such an end gives (the values were read from runs on the fake runtime ended
by the watch's standby signal, with the stand-in and with the built watcher):

| Report | Fields | A clean end by the watch's signal | Why |
| --- | --- | --- | --- |
| The helper | `source.status`, `source.reason`, `source.end_reason`, `source.presence_ended`, `source.helper_exit_code`, `source.helper_exit_ok`, `source.cleanup_ok` | `stopped`, `stop_requested`, `stop_signal`, false, 130, null, true | The watch's signal set the run's stop; the helper took the stop signal, wrote its end packet with reason `stop_signal` and exited 130, its exit code for a stop (`kExitCancelled`). The helper itself saw no presence end, so `presence_ended` is false; `helper_exit_ok` is judged only after a presence end the helper reported (`CameraHelperSource._conclude`) and stays null |
| The supervisor | `source.export.supervision`: `status`, `exit_code`, `cleanup_ok`, `worker_reaped`, `worker_tree_reaped`, `worker_forced_termination` | `stopped`, 1, true, true, true, false | The supervisor ended its worker on the caller's stop; for a stop it did not receive as a signal it reports exit code 1 by convention (`supervise_owned`: 128 + the signal only for a signal it received). `cleanup_ok` true, everything reaped and nothing forced is its clean verdict |
| The worker (the helper's process under the supervisor) | `source.export.supervision.worker_exit_code`, `source.export.helper_exit_code` | 130, 130 | The helper's own exit code for a stop, as above |
| The watcher | `presence_watch`: `armed`, `ended_run`, `run_end_reason`, `lost`, `exit_code`, `forced_kill`, `cleanup_ok` | true, true, `standby`, null, 0, false, true | The watcher ends with exit 0 on the SIGTERM the stage sends at the end (`presence_watcher.cpp`); no kill was needed |
| The bridge | `bridge`: `worker_reaped`, `worker_exit_code`, `forced_termination`, `transport_threads_stopped`, `cleanup_confirmed`; `bridge.final_report`: `status`, `exit_code`, `cleanup_ok`, `retirement_hide_confirmed` | true, 0, false, true, true; in real output `closed`, 0, true, true | The bridge was reaped with exit 0 and nothing forced; in real output the paced retirement ran in full and its hide was confirmed ([E110](../evidence/e110.md) recorded `closed`, exit 0 and `cleanup_ok` true on the Frame). A run on the validation bridge reports `validated` there, with no retirement (`retirement_hide_confirmed` null) |

In a run with a headset window, the window's display worker is a separate
process; its `window.ended_by` is `run` for an end the run reached itself.
When the helper's own presence end came first instead, the helper's block
reads `source.status` `presence_ended`, `source.presence_ended` true and
`source.helper_exit_ok` true when the helper exited 0 (the helper exits
non-zero after a presence end exactly when its own cleanup failed).

<a id="the-questions-after-close"></a>

**What the Frame manager asks the wearer after Close.** The window asks
the step's own questions and, in its watch, whether the view is the same as
before the run; it does not ask about passthrough during the run, tracking,
green input, the white service LED, or anything left in view after the
run. Rows G9 and G10 require "passthrough and tracking normal", so right
after the wearer closes the window, before the next step is staged, the
Frame manager asks these, in these words, and records each answer in the
field named for it in the `wearer_observations.every_step` block of that
step's copy of the template, a Yes as `true`, except the fifth, where a No
is `true`:

| Question | Field |
| --- | --- |
| "During the run, apart from what the run itself showed, did the passthrough stay as it was (no freeze, black, grey, green, colour change or judder)?" | `passthrough_unchanged_during_the_run` |
| "During the run and the watch after it, did tracking stay normal?" | `tracking_normal_during_and_after` |
| "Did the Arcturus input itself turn green at any time (the boxes' green outlines do not count)?" | `green_input` |
| "Did you see the white service light on the headset?" | `white_service_led_seen` |
| "After the run ended, did anything the run showed stay in view?" | `nothing_seen_after_the_run_ended` (a No is recorded as `true`) |

Each can be answered yes or no. The first and the third are about the
passthrough picture itself. What the run shows does not count: the boxes,
whose outlines are green in every step but `LIVE`, and at L-D2 the canary's
picture, which covers the middle of the view. If an answer is about those
only, the Frame manager says so, asks the question again in the same words
and records the answer to that. After a run of step `LIVE` whose report says
`neon` in `config.box_look` the third question is asked without its brackets:
nothing the app draws is green, so any green over the room counts. (While a
box comes or goes, for a fraction of a second, its thin line can look greenish
before something of a strong yellow. That is the box and not the room: the
Frame manager asks which of the two it was. A build
from before item L35 has no such field and draws the boxes of `LIVE` green
too: there the brackets stay.) The fourth is asked only after
L-D2, B4, L-D4 and L-D5 (the steps with a camera run); after L-D3 its field
stays null. Its answer is recorded, not acted on (the light is expected lit
only while the camera reader is active, and a wearer may not be able to see
it with the headset on). A No to the first or the second question, or a Yes
to the third or the fifth, is handled as in
[when something goes wrong](#when-something-goes-wrong) ("After Close")
before anything else is staged. `starting_state`, `watch_seconds` and
`passthrough_unchanged_for_the_watch` in the same block are copied from the
report's window block: `window.starting_state`, `window.watch.seconds`, and
`window.watch.answer` (`unchanged` as true, `changed` as false, null when the
watch has no answer).

**Before the next step is staged,** the Frame manager also reads the run's
`window.final_answers`, `window.watch.answer` and the step's own conditions,
as in [when something goes wrong](#when-something-goes-wrong): neither the
result page nor the exit code shows a wearer's No or a passthrough change.
What follows from them is listed there.

## Reading the result

A step is accepted only on a headset report recorded as a numbered evidence
entry, distinct from cloud checks and CI results, with a verdict per
[acceptance row](live-capture-2026-12-24.md#edge-hud-acceptance-gates) that says what
stays unproven. A clean exit is not acceptance. A failed or stopped run stays
recorded and is investigated before any changed run is proposed. No result
here lifts a gate: that is a separate reviewed edit (item L13) after G7 to
G10 are accepted and the owner decides.
