# L31: the tracking service killed during a sitting — what our software does

Cloud study for work-order row L31, at commit `779f0e7` (the build on the
headset). Code reading only.

## What happened (relayed, not verified from the cloud)

On 2026-12-12 SteamVR's tracking service (XRService) was killed twice, about
5 and about 7 minutes after the last SightCircuit run. Nothing of ours was
running either time, and the headset read 95 to 96.5 °C. Each time the journal
had "SIGXCPU handler called on thread TrackingCamPoll", and about 0.2 s later
vrserver's text log had "terminated by an external signal: Process was killed
by signal 9". The thread ran under SCHED_RR with RLIMIT_RTTIME soft 100 ms and
hard 200 ms. vrserver and vrcompositor kept running each time. vrserver fell
back to 3DoF and restarted XRService after about 15 s. The wearer saw black,
then black-and-white passthrough, then colour. The camera provider paused its
cameras and released its lease, then resumed (lease generations 2 and 3).
vrcompositor logged a recenter at the first restart.

All of the above is relayed by the Frame manager. None of it comes from code,
and none of it was checked here.

## What this study is

- **A reading of the code at `779f0e7`.** Every fact used here was checked
  against `git show 779f0e7:<path>`. Nothing was built, run, fetched or
  changed, and no test ran.
- **A check of five earlier component readings.** These covered the bridge,
  the presence watcher, the camera helper, the orchestration, and residue and
  load. All 299 quoted snippets were matched against the commit by script.
  The facts that the conclusions rest on were then re-read by hand (see the
  [facts table](#facts-table)).
- **Three kinds of statement, kept apart:**
  - **Code**: guaranteed by the code whatever SteamVR does.
  - **Relayed**: device facts from the Frame manager or the evidence records,
    not checked from the cloud.
  - **Inference**: reasoning that neither the code nor a record settles.

Run types covered:

- **The two camera checks**: the helper's metadata probe
  (`--probe-frames 10 --max-seconds 10`, run by hand) and the 10-second
  recognition check (`camera_recognize`, as the guide writes it, with no
  `--presence-watcher`). Neither displays anything.
- **L-D3**: synthetic boxes, 90 s, three 3 s pauses.
- **L-D2**: the canary picture, 130 s, no pauses, with a camera half of about
  30 s.
- **B4**: alignment targets, 110 s, with pauses and a camera half of about 30 s.
- **L-D4 and L-D5**: camera-derived boxes, 40 s and 100 s.

## Summary

1. **Nothing of ours can hold the tracking service, run ahead of it in
   scheduling, or keep running after a run.** No code asks for realtime
   scheduling, a priority, an affinity or locked memory (code). Nothing of
   ours ran at the two kills (relayed). The one indirect path that cannot be
   ruled out is heat left from earlier runs (inference).
2. **Nothing of ours watches the tracking service.** A run can react to its
   death only indirectly:
   - camera frames stop (the helper);
   - SteamVR sends a standby or quit event, or blocks a call (the presence
     watcher);
   - an overlay call fails, blocks or stays unconfirmed (the bridge).
3. **Camera-derived boxes (L-D4, L-D5) fail closed by code.**
   - The boxes come down at most 1 s after the last camera frame.
   - The run ends about 2 s after frames stop (6 s if the provider hangs) and
     never resumes.
   - **The run reports the end as the planned removal:** `presence_ended`,
     exit code 0, "as planned".
4. **The synthetic displays are not fail-closed.** This covers L-D3, and L-D2
   and B4 once their camera half has ended. Unless SteamVR fails or blocks an
   overlay call, they run to their schedule and can end `completed` with exit
   code 0. Ending them rests on the operator and the wearer.
5. **The operator's single Ctrl-C to the window command ends any step**, and
   the bridge takes the panel down in its paced sequence (code).
6. **Recommendation: no code change before the acceptance runs.** The gap is
   closed by card rules (Q3) and report-reading rules.

## Q1. Can our software hold or load the tracking service, and what stays behind?

### Scheduling and priority (code)

- **No scheduling or memory calls.** No file in `sightcircuit/`, `tools/`,
  `scripts/` or `patches/` calls `sched_setscheduler`, `SCHED_FIFO`/`SCHED_RR`,
  `sched_setaffinity`, `pthread_setschedparam`, `pthread_setaffinity`,
  `mlock`/`mlockall`, `setpriority`, `nice`/`renice`/`ionice`, `os.nice`,
  `os.sched_*`, `chrt`, `taskset`, `RLIMIT_RTTIME` or `RLIMIT_RTPRIO`.
- **The only limit and process flags we change are our own.**
  - The only `setrlimit` is `RLIMIT_CORE` set to 0, on our own processes
    (`tools/overlay_lifecycle.hpp` 51, `tools/camera_helper.cpp` 1877,
    `sightcircuit/runtime/coredump.py` 76).
  - The other `prctl` calls are the dumpable flag off and `PR_SET_PDEATHSIG`,
    each on the process itself.
  - Nothing of ours sets a limit on, or signals, a SteamVR process.
- **Every process of ours is an ordinary time-shared task.** It inherits its
  class and priority from whatever launched it: the bridge through a plain
  `subprocess.Popen` (`sightcircuit/observed_frames.py` 424-426), the watcher
  and the helper in sessions of their own. Ordinary tasks cannot pre-empt a
  SCHED_RR thread.
- **Inference: we cannot have added CPU time to TrackingCamPoll by
  competition.** By Linux's definition, RLIMIT_RTTIME counts CPU time a
  realtime thread uses without blocking, so being made to wait would not count
  against it. What could raise that CPU time is the same work running slower,
  for example under thermal throttling at 95 °C and above. That is an
  inference; nothing in the repository measures it.

### Load while a run is on (code)

- **Bridge**: one thread, one blocking input poll of 20 ms (10 ms while a hide
  settles). It polls the runtime's event queues about 50 times a second. Per
  update it makes one `SetOverlayRaw` of 1 MB (512 x 512 x 4) and one
  `ShowOverlay`, five a second (`tools/overlay_bridge_sensing.cpp` 249-280;
  `sightcircuit/hud/synthetic_rows.py` 51, 205-243).
- **Presence watcher**: one Background `IVRSystem` client. It drains the event
  queue and reads the headset's activity level every 20 ms, with a heartbeat
  every 500 ms (`tools/presence_watcher.cpp` 38-41, 181-217).
- **Camera helper**: one thread.
  - It acquires and releases every frame set at camera rate. That is about 58
    a second on the Frame (relayed, E100).
  - Per exported frame (5 a second) it makes one GPU compute conversion and
    writes 18 MB to a pipe.
  - **One loop has no wait of its own:** after a retryable answer it asks
    again at once, for at most 2 s (`tools/camera_helper.cpp` 1249-1263). Its
    pace then depends on how fast the provider answers.
- **Detection**: CPU only, two threads (`sightcircuit/detection.py`).
- **No busy loops.** Every Python wait sleeps or blocks with a timeout of
  10-50 ms.
- **Relayed temperatures**: one 30 s displayed camera run took the hottest CPU
  zone from 80 to 91 °C (E109). The two camera checks ran at 88-97 °C with
  fan-at-maximum warnings (E113). The repository draws no causal conclusion
  from either.

### SteamVR interfaces (code)

- **The bridge** makes two calls on `IVRSystem`: `IsTrackedDeviceConnected`
  once at connect, and `PollNextEvent`/`AcknowledgeQuit_Exiting`. On the
  overlay interface it creates, shows, hides, clears and destroys one overlay.
  A test pins this call list (`tests/test_overlay_bridge.py` 470-494).
- **The watcher** asks for `IVRSystem` only and creates no overlay.
- **Neither uses** a settings, applications, compositor, chaperone, input or
  tracked-camera interface, and neither reads a pose.
- **The helper** makes no OpenVR call at all.

### What stays behind after a run (code)

No process, socket, shared memory or overlay is left by design. The parts of
the guarantee:

- **Native programs die with their parent.** The bridge, watcher and helper
  each ask for SIGTERM when their parent dies.
- **Every launcher closes its child** in a `finally` block.
- **The bridge takes its overlay down in paced steps** on every end except
  its own watchdog: hide, confirm, clear, destroy, `VR_Shutdown`.

Files that remain:

- the helper's empty lock file `sightcircuit-camera-helper.lock` in
  `$XDG_RUNTIME_DIR` (never unlinked; unlocked once the helper exits);
- the scope-ledger entry `artifacts/scope-ledger/<run_id>.json`;
- the reports the operator named;
- the hold-start release file, if one was used;
- Python bytecode caches.

Two exceptions:

- **A bridge ended by its own watchdog** (a runtime call blocked 5 s in the
  loop, or a retirement step over 3 s) exits with code 124. It skips hide,
  destroy and shutdown, so its overlay is left to the runtime
  (`tools/overlay_lifecycle.hpp` 74-84). The same holds after SIGKILL.
- **SteamVR's own records of our clients**: a per-client log and a generated
  app key with legacy input for the watcher (relayed, E101, E112). Our code
  writes none of them.

## Q2. If the tracking service is killed mid-run, what does our software do by itself?

### Paths common to every run type

- **The bridge.**
  - It acts on three things from SteamVR. A quit, on the system or overlay
    queue, stops it cleanly with status `stopped`. An overlay-closed event
    does the same. An image-failed event is an error. Every other system
    event is read and dropped.
  - It does not repeat its headset check after connect
    (`tools/overlay_bridge_sensing.cpp` 155-181; `tools/overlay_bridge_lifecycle.cpp` 68-76).
  - **Any overlay call that returns an error ends the run** as
    `<call>:<error name>`.
  - **A hide the runtime does not confirm within 250 ms** ends the run as
    `overlay_visible_after_hide`.
  - **A call blocked for 5 s** ends the bridge with exit code 124 and no
    retirement.
- **The watcher.**
  - It ends a run on one SteamVR event only: `VREvent_EnterStandbyMode`
    (status `presence_ended`, reason `standby`).
  - A quit, the watcher's exit, or 3.0 s of silence counts as a lost watch,
    which also ends the run (`presence_watch_lost`). A call blocked for 5 s
    kills the watcher by SIGALRM, and Python then sees the silence.
  - Activity-level changes, leaving standby, interaction and proximity events
    are recorded and end nothing (`tools/presence_signals.hpp`;
    `sightcircuit/camera/presence.py`).
- **The helper's export.**
  - **Retryable answers for more than 2.0 s since the last frame set** end the
    export. Retryable means "no frame" (a server-side timeout), "not ready" or
    "unavailable". The reason is `headset_removed` if frame sets had come and
    the last answer was "no frame", otherwise `standby`. Exit code 0.
  - **Any other answer** (a lost session, which also covers a client-side
    socket timeout) ends it at once as `sdk_error`, exit code 1.
  - **A call that does not return** is ended by the 6 s alarm with an end
    packet `watchdog`, exit code 124 (`tools/camera_helper.cpp` 70-71, 875-879,
    1238-1279, 1528-1554; `tools/camera_status_map.hpp`).
  - It never reconnects or retries.
- **Relayed: which path fires is not in the code.**
  - Which answer the provider gives while its cameras are paused is not in the
    code and has never been observed.
  - On a real removal in E100 the provider kept serving frames, so the 2 s gap
    never came.
  - After an earlier tracking-service crash (E104, 2026-11-25) the provider's
    socket stayed gone for days. On 2026-12-12 it resumed.

### Per run type

The bounds below are counted from the moment frames stop or the overlay
fails.

**Metadata probe (camera check 1)**

- **Who notices**: the helper only. Nothing is displayed and no watch is held.
- **Bound**: at most 10 s (`--max-seconds 10`). Ten sets at 200 ms normally
  end it in about 2 s.
- **Display**: none.
- **End status, reason and exit code**:
  - Retryable answers are recorded and the loop goes on to the 10 s bound:
    outcome `ok`, exit code 0.
  - A lost session ends it with exit code 1.
  - A hang ends it with `watchdog_expired`, exit code 124.
- **Fields that show the outage**: the final record's
  `first_retryable_after_last_frame_set_monotonic_ns` and the per-pass
  outcome records.
- **Verdict**: **fail-closed by code** (bounded, shows nothing). Its exit code
  0 can hide the outage, so reading the result rests on the operator.

**10-second recognition check (camera check 2)**

- **Who notices**: the helper (no watcher, as the guide writes the command).
- **Bound**: about 2 s after frames stop; 6 s on a hang; the supervision
  deadline of 10 s + 10 s.
- **Display**: none.
- **End status, reason and exit code**:
  - A frame gap gives `helper_ended_early` with `headset_removed` or
    `standby`, exit code 1.
  - Otherwise `sdk_error` or `watchdog`, exit code 1.
  - If frames never stop: `recognized`, exit code 0.
- **Fields that show the outage**: `status`, `reason`, `helper_end.reason`,
  and the helper's outcome lines in `capture.diagnostics.lines` (capped at 256
  lines).
- **Verdict**: **fail-closed by code** (shows nothing; frames that stop end
  it). The reason can read like a removal.

**L-D3**

- **Who notices**: nobody of ours, unless an overlay call fails or blocks, a
  pause's hide is not confirmed within 250 ms, or SteamVR sends quit or
  overlay-closed.
- **Bound**: only the schedule (90 s), the client's output bound (seconds +
  10 s) and the window's run clock. A blocked call: a refused late update
  within about 2 s, `overlay_write_timeout` after 2 s, or bridge exit 124 after
  5 s.
- **Display**: the panel stays up while the overlay calls succeed. Each update
  still expires 1 s after its own stamp, but a new one comes every 0.2 s.
  What the wearer sees is the compositor's doing.
- **End status, reason and exit code**:
  - The calls keep working: `completed`/`schedule`, `complete` true, exit
    code 0. **The outage is invisible in the report.**
  - An overlay error: `error`/`<call>:<error>`, exit code 1.
  - An unconfirmed hide: `error`/`overlay_visible_after_hide`, exit code 1.
  - A stall: `complete` false or `error`, exit code 1.
  - Operator's Ctrl-C: `cancelled`/`signal`, exit code 130.
- **Fields that show the outage**: none name it. The indirect ones are
  `updates` (replaced, refused, unacknowledged), `stops.within_bound`,
  `frame_expired`, `bridge.final_report.error`, `cleanup`,
  `window.final_answers` and `window.watch.answer`.
- **Verdict**: **not fail-closed: rests on operator and wearer.** It ends by
  itself only if SteamVR fails, blocks or quits, which is unknown.

**L-D2 while its camera half runs**

The camera half starts once the first update is presented and lasts about
30 s.

- **Who notices**: the camera half's helper (frame gap) or its watch (standby,
  quit, silence). The window then stops the display.
- **Bound**: about 2-3 s after frames stop, then the window's next tick.
- **Display**: stopped, display first. The bridge takes the overlay down in
  its paced sequence.
- **End status, reason and exit code**:
  - Display report: `cancelled`/`camera_half_ended`, exit code 1,
    `window.ended_by` `camera_half_ended`, `paired.ended_pair` `camera_half`.
  - Camera report: `helper_ended_early` (`headset_removed`/`standby`/
    `sdk_error`/`watchdog`), or `presence_ended`/`standby`, or
    `presence_watch_lost`.
- **Fields that show the outage**: `window.paired.camera_report`, the camera
  report's `status`/`reason`, and its `presence_watch` events and
  `signal_counts`.
- **Verdict**: **depends on SteamVR, unknown.** Strictly, it depends on the
  camera provider's answer and on SteamVR's events.

**L-D2 after its camera half has ended `recognized`**

- **Who notices**: nobody of ours, as in L-D3. The picture has no scheduled
  pause, so the unconfirmed-hide check can never catch it.
- **Bound**: up to about 95 s more of an opaque 0.9 m panel at 0.75 m, in the
  middle of the view.
- **Display**: stays up while the overlay calls succeed.
- **End status, reason and exit code**: as L-D3.
- **Fields that show the outage**: as L-D3.
- **Verdict**: **not fail-closed: rests on operator and wearer.**

**B4**

- Same as L-D2 in each phase.
- After the camera half, its scheduled 3 s pauses give one more chance to
  catch a runtime that no longer confirms a hide.
- **Verdict**: during the camera half, **depends on SteamVR, unknown**. After
  it, **not fail-closed: rests on operator and wearer.**

**L-D4 and L-D5**

- **Who notices**:
  - the helper's frame gap (2.0-2.1 s after the last set);
  - the watch: standby at once, quit, or silence after 3 s;
  - the stage, which sees a bridge failure within 20 ms.
- **Bound**:
  - **Boxes come down at most 1 s after the last frame's observation**, by the
    bridge's own clock, provided its hide call returns.
  - The run ends about 2 s after frames stop, or 6 s on a hang.
  - It never resumes.
- **Display**:
  - With no result there is no box: each box's deadline is its camera frame's
    stamp + 1 s, and results older than that are never sent.
  - A hide blocked 5 s ends the bridge with exit code 124 and leaves the
    overlay to the runtime.
- **End status, reason and exit code**:
  - Frame gap: `presence_ended`/`headset_removed` or `standby`, **exit code 0**
    with cleanup ok.
  - Standby event: `presence_ended`/`standby`, exit code 0.
  - Quit or silence: `presence_watch_lost`, exit code 1.
  - Lost session or hang: `error`/`sdk_error` or `watchdog`, exit code 1.
  - **The window says "The run ended when the headset came off, as planned."**
- **Fields that show the outage**:
  - `source.end_reason`, `source.presence_ended`;
  - `presence_watch.ended_run`, `ending_signal`, `lost`, `event_count`;
  - `end.bridge_ended_first`, `frames`, `frame_expired`;
  - `marks.cues_not_reached`, `window.cues_shown`,
    `window.final_answers.panel_gone_after_removal` (`not_asked` before the
    remove cue).
- **Verdict**: **fail-closed by code** for the camera-derived display. The
  hide itself depends on SteamVR answering, and the end status and wording
  look like the planned removal.

### Notes on reading the reports (code)

- **`presence_ended` exits 0 whatever caused it** (`sightcircuit/commands/camera_hud.py` 544-552).
  `planned_removal` is true for any `presence_ended` report
  (`sightcircuit/hud/display_guide.py` 266-270). The window then shows the
  "as planned" sentence and waits for "Headset back on".
- **When the cues help**: the remove cue comes 20 s after the first frame in
  L-D4 and 84 s in L-D5 (`display_guide.py` 109-127). Only an end before that
  cue can be told from the report alone.
- **"standby" has two sources**: the watch's event and the helper's frame gap
  (not ready or unavailable). In a displayed run both read
  `presence_ended`/`standby`. `presence_watch.ended_run` tells them apart.
- **`window.ended_by` is `run`** whenever the worker reported by itself,
  errors included.
- **SV7 checks vrserver and vrcompositor only** (`docs/live-capture.md` 184),
  and both kept their processes in this incident.
- **The device report template has no field for XRService**, and a test pins
  its pid keys (`tests/test_camera_hud_command.py` 731-734).

## Q3. What the wearer and the operator can do

### What the code allows (code)

- **The operator's Ctrl-C.**
  - The window process takes SIGINT, SIGTERM, SIGHUP, SIGQUIT and SIGTSTP as
    "end the run" on its next 50 ms tick (`sightcircuit/hud/display_window.py`
    423-428, 886-894).
  - It stops the display worker first and the camera half next. The report
    reads `cancelled`/`signal`, exit code 128 + n (130 for Ctrl-C).
  - It is written as soon as the run's report is in, **without the panel
    question and without the passthrough watch**, even when the cleanup is
    unconfirmed.
  - On the pages after a run, a signal writes the report and leaves.
  - **One signal is enough.** A second one only sends the worker SIGTERM at
    once.
  - The display worker runs in a session of its own. A terminal's Ctrl-C
    therefore reaches the window only, and the window ends the run in order.
- **The camera checks** take Ctrl-C the same way: the helper exits with code
  130, and the recognition report reads `cancelled`.
- **The wearer's Stop works only with a pointer.** No key does anything
  (`display_window.py` 208-222). Whether the controller pointer works during
  the outage is unknown (Q4). Closing the window counts as Stop.
- **Taking the headset off ends a run by itself only where a watch or a
  helper runs.** That is L-D4, L-D5, and L-D2 and B4 while the camera half
  runs. Even there it depends on SteamVR still sending standby during an
  outage (unknown). In L-D3, and in L-D2 and B4 after the camera half, a
  removal ends nothing.

### Proposed card sentences

These are consistent with three rules:

- a tracking-service exit at any point is rule (b): the sitting ends, and the
  camera and the display stay stopped until the owner reopens them;
- the operator may press Ctrl-C once and restarts nothing;
- the wearer's stops are the window's Stop and taking the headset off.

**Operator card**

1. "A tracking-service exit at any moment of the sitting — the journal line
   'SIGXCPU handler called on thread TrackingCamPoll', vrserver's line that
   XRService was terminated by an external signal, or any other XRService exit
   or restart — falls under rule (b): the sitting ends there, and the camera
   track and every displayed step stay stopped until the owner reopens them."
2. "If a run, its window or its watch is open at that moment, press Ctrl-C
   once in the terminal of that command (the `camera_hud --window` command, or
   the camera check's command), and only there; send no other signal to any
   process, never use kill -9, and restart nothing — not SteamVR, not the
   tracking service, not the run."
3. "Do not wait for the step to end by itself: in L-D3, and in L-D2 and B4
   once the camera run has ended, nothing in our software notices the tracking
   service, and the panel stays until the run's own end."
4. "Wait for the command to exit; expect `cancelled`/`signal` and exit code
   130. If it has not exited after 60 seconds, write down the time and tell
   the coordinator; send nothing more."
5. "After a signal the window asks neither whether the panel is gone nor about
   the passthrough: ask the wearer by voice whether the panel is gone and
   whether the view is back to normal, and write the answers down with their
   times."
6. "Keep the run's reports as written and the journal from the run's Start to
   the tracking service's restart and the camera provider's resume line;
   stage no record and start nothing else."
7. "In L-D4 and L-D5 a run that ended `presence_ended` with exit code 0 and
   the window's words 'as planned' is the planned removal only if the remove
   cue was shown before the end (`window.cues_shown` has `remove`,
   `marks.cues_not_reached` does not); if the tracking service exited during
   the run or its watch, record the end as the tracking-service exit, whatever
   the report says."
8. "A run during which, or during whose watch, the tracking service exited is
   not counted, whatever its status and exit code; note XRService's process id
   and start time before each Start and after each watch on the worksheet."

**Wearer card**

1. "If the view goes black, turns black and white, jumps, or the panel stops
   changing, press Stop in the window if the pointer works, or take the
   headset off; both are always allowed."
2. "Taking the headset off ends the run by itself only in L-D4, L-D5 and the
   first half minute of L-D2 and B4; in the other steps the panel stays until
   the operator ends the run."
3. "Then tell the operator what you saw and when; do not put the headset back
   on for another step — the sitting is over."

## Q4. What cannot be known from the cloud, and what would settle it

| Open point | Why it matters | Read-only device reading | Fake-runtime experiment (what our side does) |
| --- | --- | --- | --- |
| Do overlay calls keep succeeding, fail or block while XRService is dead? | Decides L-D3's case: invisible, error, stall or watchdog | vrserver and vrcompositor text logs for the two windows of 2026-12-12: overlay errors, stalls, or lost pipes other than XRService's. No client of ours was connected, so this is partial | Orchestration draft `exp_outage` and existing tests (below) |
| Does vrserver send standby, quit or activity changes when XRService dies? Does a removal during the outage still give standby? | Decides whether the watch ends or loses the run, or stays silent | The same logs and the journal from the SIGXCPU line to the provider's resume: "entering standby", "leaving standby", quit lines, XRService's `[UserPresence]` lines after restart. The wearer's word on whether the headset came off | Watcher A-D (below) |
| What does the camera provider answer while its cameras are paused, and how fast? | Decides `headset_removed`, `standby`, `sdk_error` or `watchdog`. A fast answer makes the retry loop spin and can push the helper's last record past the 256-line cap | The provider's log at each pause. Any kept report of a camera run that crossed a pause: spacing of outcome records and `diagnostics.dropped_lines` | Helper fake-scenario loop (below) |
| Does the compositor draw our head-fixed panel over black or 3DoF passthrough, and does the recenter affect it? | What the wearer sees in L-D3 and L-D2 | Only the wearer's eye during an outage | None |
| Do the controller pointer and the desktop window work during the outage? | Whether Stop can be pressed | The wearer's account | None |
| Does our load or heat contribute to TrackingCamPoll overrunning? | Q1's residual question | `grep -i realtime /proc/<XRService pid>/limits`; `ps -eLo pid,tid,cls,rtprio,ni,psr,pcpu,comm \| grep -iE 'TrackingCamPoll\|sightcircuit'`; `top -H -b -d 1 -n 20 -p <vrserver>,<vrcompositor>,<XRService>`; thermal zones and fan lines before, after and for ten minutes after each step. Readings during a step need the owner's word (E102) | None |
| Our processes' real class, priority and affinity | Confirms Q1 on the device | `ps -L -o pid,tid,cls,rtprio,ni,psr,pcpu,comm -p <pid>`; `grep -E 'Cpus_allowed_list\|VmLck' /proc/<pid>/status` | None |
| Is anything left after a run? | Q1 residue | `pgrep -af 'sightcircuit\|camera_hud\|camera_guide'`; `ls -l "$XDG_RUNTIME_DIR"/sightcircuit-camera-helper.lock artifacts/scope-ledger`; `lslocks \| grep sightcircuit` | None |
| Does the provider's listener come back after each restart? | Whether any camera step can follow | The listener check the runs already require, before any camera step | None |

Notes on the readings:

- The fake runtime shows only what **our** software does under an assumed
  behaviour. It never shows what SteamVR does.
- One record bears on the standby question. In E101, vrserver's own "entering
  standby" line came 44 ms before XRService's `onEnterStandby`. In E100,
  XRService logs that it *received* the standby from SteamVR. Whether the
  standby event survives XRService's death is still open.

### Experiments

Run these in a prepared cloud checkout, from the repository root. Never run
them on the headset, and not while timing-sensitive rehearsals use the
machine. None were run for this study.

Preparation (CLAUDE.md):

```bash
SIGHTCIRCUIT_PYTHON=python3.12 bash scripts/setup_window.sh
bash scripts/build_overlay_bridge.sh && bash scripts/build_presence_watcher.sh
bash scripts/build_camera_helper.sh --fake
```

**Existing tests** that pin the code-derived ends used above:

```bash
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest -v \
  tests.test_camera_hud_command.FixedHudCommandTests.test_a_headset_removal_ends_the_camera_run_with_the_tile_down_and_exit_zero \
  tests.test_camera_hud_command.FixedHudCommandTests.test_the_presence_watch_ends_a_displayed_camera_run_on_both_layouts_with_the_overlay_hidden_and_retired \
  tests.test_camera_hud_command.FixedHudCommandTests.test_a_lost_watch_ends_the_displayed_run_by_name_and_a_watch_that_is_not_armed_launches_nothing \
  tests.test_camera_hud_command.SignalTests.test_a_bridge_ended_from_outside_that_retired_paced_is_cleaned_up_in_a_run_that_is_still_an_error \
  tests.test_camera_hud_stage.CameraHudStageTests.test_a_bridge_that_dies_ends_the_run_as_an_error_and_the_helper_is_stopped \
  tests.test_paired_window.PairedWindowTests.test_the_camera_half_failing_ends_the_display_and_both_reports_are_saved \
  tests.test_display_window.WindowTests.test_signals_and_closing_end_the_run_by_their_own_names_and_a_signal_leaves_without_close \
  tests.test_presence_watcher_native.FakeRuntimeTests.test_the_runtimes_quit_is_acknowledged_and_ends_the_watch \
  tests.test_presence_watcher_native.FakeRuntimeTests.test_a_blocked_runtime_call_ends_the_watcher_instead_of_leaving_it_silent \
  tests.test_overlay_bridge.OverlayCloseTests.test_full_pipe_write_has_its_own_deadline \
  tests.test_overlay_bridge.OverlayLifecycleFixtureTests.test_watchdog_writes_one_json_error_and_exits
python3 -m unittest -v \
  tests.test_camera_export.CameraExportTests.test_headset_removal_and_standby_end_the_export \
  tests.test_camera_export.CameraExportTests.test_transport_loss_and_bad_metadata_end_with_sdk_error \
  tests.test_camera_export.CameraExportTests.test_the_watchdog_ends_a_hung_acquire_with_an_end_packet \
  tests.test_camera_helper.CameraHelperTests.test_retryable_outcomes_are_counted_and_do_not_end_the_run \
  tests.test_camera_helper.CameraHelperTests.test_standby_gap_resumes
```

**Watcher on the fake runtime (A-D).** Set up the fake runtime first:

```bash
bash scripts/build_presence_watcher.sh && RT="$(mktemp -d)" && eval "$(.venv-replay/bin/python -c 'import sys; sys.path.insert(0, "."); from tests import fake_vrclient; env, _ = fake_vrclient.runtime(sys.argv[1]); print("".join("export %s=%s\n" % item for item in env.items()))' "$RT")" && W="$PWD/artifacts/presence-watcher/sightcircuit-presence-watcher"
```

- **A. Activity level reads standby, no standby event.** Expected: two
  `hmd_activity_changed` lines with `ends_run` false, then `max_seconds`,
  exit 0.

  ```bash
  FAKE_VR_ACTIVITY="3000:3,18000:1" "$W" --watch --seconds 22
  ```

- **B. Standby event 5 s into a 15 s outage.** Expected: one
  `enter_standby_event` line (`ends_run` true) near 8 s.

  ```bash
  FAKE_VR_EVENTS="8000:106,18000:107" FAKE_VR_ACTIVITY="8000:3,18000:1" "$W" --watch --seconds 22
  ```

- **C. Event poll blocked for 15 s.** Expected: heartbeats stop, SIGALRM after
  about 5 s, exit 142 in a shell, no end line.

  ```bash
  FAKE_VR_POLL_BLOCK_MS="3000:15000" "$W" --watch --seconds 30; echo "exit $?"
  ```

- **D. Runtime quit.** Expected: end line `runtime_quit`, exit 0.

  ```bash
  FAKE_VR_EVENTS="3000:700" "$W" --watch --seconds 30; echo "exit $?"
  ```

**Helper fake scenarios.** Shows what the records read after each kind of
end:

```bash
OUT="$(mktemp -d)" && RT="$(mktemp -d)" && bash scripts/build_camera_helper.sh --fake --out "$OUT" && for s in export_removal export_standby export_transport_lost; do XDG_RUNTIME_DIR="$RT" "$OUT/sightcircuit-camera-helper-fake" --export-frames --max-seconds 30 --max-frames 150 --fps 5 --cameras 0 --pixel-path cpu_linear --parent-confirmed --fake-scenario "$s" 2>"$OUT/$s.stderr.ndjson" | wc -c; echo "$s exit ${PIPESTATUS[0]}"; tail -n 1 "$OUT/$s.stderr.ndjson"; done
XDG_RUNTIME_DIR="$RT" "$OUT/sightcircuit-camera-helper-fake" --export-frames --max-seconds 30 --max-frames 150 --fps 5 --cameras 0 --pixel-path cpu_linear --timeout-ms 1 --parent-confirmed --fake-scenario export_hang_in_acquire 2>"$OUT/hang.stderr.ndjson" | wc -c; echo "exit ${PIPESTATUS[0]}"
```

**L-D3-shaped run under overlay faults (orchestration draft `exp_outage`,
untested).** This covers the cases no test drives today:

- `SetOverlayRaw` or `ShowOverlay` refused;
- a pause hide that fails, or never takes effect;
- upload stalls of 1.5 s, 3 s and 7 s;
- in an L-D4-shaped run, a watcher quit or activity-only changes.

The fake-runtime variables it uses exist at `779f0e7`
(`tests/fixtures/fake_vrclient.cpp` 5-33).

```bash
EXP=$(mktemp -d) && cat > "$EXP/exp_outage.py" <<'EOF'
# Untested draft. Fake runtime and stand-ins only: no SteamVR, no device.
import json

from sightcircuit.commands import camera_hud
from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
from sightcircuit.runtime import scope
from tests import test_camera_hud_command as base


class Outage(base.FixedHudCommandTests):
    BRIDGE = {
        'upload_fails': {'FAKE_VR_SetOverlayRaw_FAIL': '12'},
        'show_fails': {'FAKE_VR_ShowOverlay_FAIL': '12'},
        'hide_fails_at_the_pause': {'FAKE_VR_HideOverlay_FAIL': '2'},
        'hide_never_takes_effect': {'FAKE_VR_STICKY_VISIBLE': '1'},
        'upload_stalls_1500_ms': {'FAKE_VR_SetOverlayRaw_DELAY_MS': ','.join(['0'] * 11 + ['1500'])},
        'upload_stalls_3_s': {'FAKE_VR_SetOverlayRaw_DELAY_MS': ','.join(['0'] * 11 + ['3000'])},
        'upload_stalls_7_s': {'FAKE_VR_SetOverlayRaw_DELAY_MS': ','.join(['0'] * 11 + ['7000'])},
    }

    def test_bridge_faults_during_synthetic_boxes(self):
        for name, fake in self.BRIDGE.items():
            with self.subTest(case=name):
                self.log.unlink(missing_ok=True)
                path, _ = self.staged('L-D3', hud_config=PANEL)
                run_scope = scope.RunScope(path, self.path, runner='camera_hud', step='L-D3',
                                           source=scope.SYNTHETIC, seconds=22, hud_config=PANEL)
                report = camera_hud.run_synthetic_rows(12, stops=1, stop_seconds=2.0, run_scope=run_scope,
                                                       confirmed=True, client_env={**self.env, **fake},
                                                       boxes=True, mode='synthetic_boxes')
                final = (report.get('bridge') or {}).get('final_report') or {}
                print(json.dumps({'case': name, 'status': report['status'], 'reason': report['reason'],
                                  'exit_code': report['command']['exit_code'], 'complete': report['complete'],
                                  'updates': report['updates'],
                                  'stops_within_bound': report['stops']['within_bound'],
                                  'cleanup': report['cleanup'], 'bridge_exit_code': final.get('exit_code'),
                                  'bridge_error': final.get('bridge_error'),
                                  'elapsed_ms': report['end']['elapsed_ms']}, default=str))

    def test_watch_signals_during_a_camera_run(self):
        for scenario in ('1200:end=runtime_quit', '1200:hmd_activity_changed', '1200:flap=6'):
            with self.subTest(scenario=scenario):
                self.log.unlink(missing_ok=True)
                self.scripted_watcher(scenario)
                path, _ = self.staged('L-D4')
                report = self.camera(self.camera_scope(path), client_env=self.env, directions=False,
                                     orientation='identity')
                watch = report['presence_watch']
                print(json.dumps({'scenario': scenario, 'status': report['status'], 'reason': report['reason'],
                                  'exit_code': report['command']['exit_code'], 'ended_run': watch['ended_run'],
                                  'lost': watch['lost'], 'event_count': watch['event_count'],
                                  'cleanup': report['cleanup']}, default=str))
EOF
PYTHONPATH="$EXP" QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest -v exp_outage.Outage.test_bridge_faults_during_synthetic_boxes exp_outage.Outage.test_watch_signals_during_a_camera_run
```

## Q5. Is a code change warranted before the acceptance runs?

**Recommendation: no.** Keep `779f0e7` for the acceptance runs and close the
gap with the card sentences in Q3.

1. **Containment needs no change.**
   - Nothing of ours holds realtime priority, affinity, locked memory or an
     exclusive resource beyond a run.
   - Camera-derived boxes come down within 1 s of the last frame and never
     resume.
   - Every display is bounded by its record.
   - The operator's single Ctrl-C ends any step with the paced retirement
     (code).
   - Rule (b) already ends the sitting at any tracking-service exit, so no
     second run follows an outage.
2. **The real gaps are in detection and labelling, not containment.**
   - The synthetic displays cannot see the outage.
   - A frame-gap end is worded and exit-coded as the planned removal.
   - The journal shows the exit lines unambiguously, with times. Operator
     card sentences 1-3 and 7-8 cover both gaps.
3. **A detector cannot be built or validated from the cloud.** It would key
   on whatever vrserver exposes while XRService is dead. That is exactly what
   cannot be known from here (Q4), and it could not be validated without
   provoking a kill on the device.
4. **A change has a cost.** It means a rebuild, a review, new records and a
   new manifest. Under SV7 every counted run must then be on the new build.
5. **Relayed: neither kill coincided with a run of ours.** Both happened with
   nothing of ours running.

**What would change this answer**: device evidence that an overlay call blocks
for more than 5 s during an outage (the bridge would exit 124 without taking
its overlay down), or that the wearer can neither use the pointer nor be
reached by voice while L-D2's opaque picture is up.

**For after acceptance (plans only)**, smallest first:

- (a) Python only: `planned_removal` true only when the remove cue was shown,
  and the result page's sentence adjusted to match.
- (b) An XRService pid field on the device report template, with the test
  that pins its keys, and SV7's wording extended to name the tracking service.
- (c) Keep the watcher's non-ending signal kinds in the displayed run's
  `presence_watch` block.
- (d) A runtime-health watch for the synthetic displays, only once device
  readings show which signal an outage gives.

## Facts table

### Verdicts

- **confirmed**: re-read by hand at `779f0e7` and correct.
- **corrected**: substantially right, with a detail fixed.
- **wrong**: contradicted by the code or the record.
- **quote matched**: the quote is in the cited file; the claim was not
  re-reasoned because nothing here rests on it.

Record facts (E-numbers) are checked only against the evidence text, not
against the device.

### Display and what hides it

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| bridge-01, -06 | Background probe, then Overlay connect; `--fixed-hud` is the only runtime mode | confirmed |
| bridge-04 | Headset-connected check once at connect; one overlay keyed by pid; input none | confirmed |
| bridge-08, -09 | Head-relative placement set once at connect; settings refused afterwards | confirmed |
| bridge-10 | Box panel 0.9 m wide at 0.75 m, centred, opacity 1.0 | confirmed (`tools/hud_contract.hpp` 26-31) |
| bridge-11 | Test pins the OpenVR call list; no pose, compositor, settings or tracked-camera call | quote matched |
| bridge-12 | `SetOverlayRaw` then `ShowOverlay` with every presented frame | confirmed |
| bridge-15, orchestration-14, residue-and-load-11 | Only quit (system or overlay queue), overlay-closed and image-failed act; other system events dropped | confirmed (`overlay_bridge_sensing.cpp` 155-181) |
| bridge-17 | A shown or hidden event that answers no call of ours changes nothing | quote matched |
| bridge-20, orchestration-20, bridge-46 | Deadline at most 1 s after the frame's observation; renewed only by a newer observation; camera results stamped with the camera frame's time | confirmed (`hud_contract.hpp` 104; `camera_stage.py` 1116-1126) |
| bridge-21, -22, -23, orchestration-15 | Bridge hides at the deadline by itself; a failed hide ends the run; unconfirmed after 250 ms gives `overlay_visible_after_hide` | confirmed (`overlay_bridge_sensing.cpp` 300-346) |
| bridge-24 | Any overlay call error ends the run as `call:error` | confirmed |
| bridge-27 | A show request with nothing presented makes a hide call | quote matched |
| bridge-43, orchestration-05, residue-and-load-39 | Synthetic driver: 5 Hz, host-clock stamp + 1 s; checks only the client; nothing reads tracking | confirmed (`synthetic_rows.py` 205-243) |
| bridge-44, orchestration-07, -08 | `complete` needs schedule done, cleanup ok, all presented, none replaced or refused, stops within bound; exit 0 only if complete | confirmed (`synthetic_rows.py` 405-407; `camera_hud.py` 776-780) |
| orchestration-09 | Canary by window takes no `--stops`; synthetic bounds are seconds + 10 s | confirmed (`camera_hud.py` 172-174, 2128-2130) |
| bridge-41 | Record bounds: L-D3 and B4 120 s, L-D2 180 s, L-D4 40 s, L-D5 100 s | confirmed (`scope.py` 102-103) |

### What ends a run

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| bridge-25 | Error gives status `error`, exit 1; stop gives `stopped`, exit 0; end of input gives `closed`, exit 0; one cleanup, then the final report | confirmed (`overlay_bridge.cpp` 153-172) |
| bridge-26 | `stdin_timeout` after 10 s without a packet, 3 s inside one | confirmed (`overlay_bridge_sensing.cpp` 251) |
| bridge-39, -40, orchestration-11 | Client fails on a non-zero exit or missing report; each pipe write bounded to 2 s (`overlay_write_timeout`) | confirmed (`overlay.py` 415-434) |
| bridge-42 | Client close: 13 s wait, SIGTERM, 4 s, SIGKILL | corrected: after SIGKILL the client waits 2 s more and then reports cleanup unconfirmed (`overlay.py` 629-645). The comment at lines 50-54 matches |
| bridge-47, orchestration-21 | Stage checks the client every 20 ms; bridge gone or failed sets stop and ends the display | quote matched |
| orchestration-22, watcher-41 | Outcome order: client error, driver failure, source `presence_ended`, signal, source error, bounds, watch | confirmed (`camera_stage.py` 1448-1480) |
| orchestration-23, watcher-44, helper-49 | `camera_hud` exit 0 for `completed` or `presence_ended` with cleanup ok; 128 + n if cancelled; else 1 | confirmed (`camera_hud.py` 544-552) |
| orchestration-29, helper-43, watcher-47 | Recognition: `recognized` exits 0; everything else 1 (128 + n if cancelled); the watch maps to `presence_ended` or `presence_watch_lost` | confirmed (`camera_recognize.py` 587-631) |
| helper-39 | Export with a non-bound end reason gives `helper_ended_early` with that reason | confirmed (`sources/camera_helper.py` 592-593) |
| helper-47, orchestration-25 | Source: bounds give `completed`; `headset_removed`/`standby` give `presence_ended`; other reasons give `error` | confirmed (`sources/camera_helper.py` 626-658) |
| helper-46, watcher-51 | Source sets the run's stop when the presence end packet arrives | confirmed (`sources/camera_helper.py` 867-874) |
| bridge-51, watcher-49, orchestration-41, -53, residue-and-load-43 | Paired flows: a camera half that did not end well stops the display (`camera_half_ended`) | confirmed (`display_window.py` 763-771) |
| orchestration-39 | A window-made stop gives `cancelled`, exit 1; a signal keeps `signal` | confirmed (`camera_hud.py` 480-495) |
| orchestration-36, watcher-53, residue-and-load-45 | Window takes SIGINT, SIGTERM, SIGHUP, SIGQUIT, SIGTSTP; report written at once; second signal sends the worker SIGTERM | confirmed (`display_window.py` 423-428, 664-694, 886-900) |
| orchestration-43 | After a signal, no panel question and no watch | confirmed (`display_window.py` 664-694) |
| orchestration-34, residue-and-load-45 | Buttons are pointer-only; keys ignored | confirmed (`display_window.py` 208-222) |
| orchestration-44, -45, watcher-52 | `planned_removal` true for any `presence_ended`; "as planned" sentence; remove cue at 20 s (L-D4) and 84 s (L-D5) | confirmed (`display_guide.py` 109-127, 266-270; `display_window.py` 165-166) |
| orchestration-46 | First page "Something else" ends the launch with nothing launched | quote matched |
| orchestration-55 | Template has vrserver and vrcompositor pid keys only, pinned by a test | quote matched |
| orchestration-57, bridge-56, residue-and-load-60 | SV7 names vrserver and vrcompositor only | confirmed (`live-capture.md` 184) |

### Deadlines, expiry and watchdogs

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| bridge-30, residue-and-load-12 | Bridge alarms: connect 6 s, loop step 5 s, retirement step 3 s, cleanup and report 5 s | confirmed (`overlay_bridge.hpp` 43-51; `hud_contract.hpp` 107; `overlay_bridge.cpp` 116-169) |
| bridge-31, orchestration-16 | Watchdog handler writes one line and calls `_exit(124)`: no hide, no destroy, no shutdown | confirmed (`overlay_lifecycle.hpp` 74-84) |
| bridge-32 | One thread: a blocked call delays the hide until it returns or the 5 s alarm fires | confirmed |
| bridge-36, -37, orchestration-13 | Paced retirement: hide, confirm ≤ 250 ms, then 250 ms settles, clear, destroy, `VR_Shutdown`; unconfirmed hide gives `cleanup_ok` false | quote matched (budgets confirmed in `overlay_bridge.hpp` 51-59) |
| helper-14, -16, residue-and-load-27 | Export acquire timeout 100 ms; gap 2.0 s; SDK-call alarm 6 s at the default 2000 ms; conversion 10 s | confirmed (`camera_helper.cpp` 64-77, 875-879, 994-1002) |
| helper-22, -23, orchestration-26, -27, residue-and-load-23, watcher-50 | Gap end: `headset_removed` if sets came and the last answer was "no frame", else `standby`; non-retryable answer gives `sdk_error` at once | confirmed (`camera_helper.cpp` 1238-1279) |
| helper-18, -28 (part), orchestration-28, residue-and-load-25 | Retryable = no frame, not ready, unavailable; client-side timeout or transport loss on a non-connect call is a lost session | confirmed (`camera_status_map.hpp`; `camera_backend.hpp` 72-74) |
| helper-28, residue-and-load-31 | Export exit codes: stop 130; pixel or stall 1; `sdk_error` ≥ 1; bounds, `headset_removed` and `standby` 0 unless cleanup or protocol failed; watchdog 124 | confirmed (`camera_helper.cpp` 747-763, 1528-1554) |
| helper-20, -21 | Probe: retryable answers recorded, run goes on, exit 0 | confirmed (`camera_helper.cpp` 747-752, 1105-1111) |
| helper-36, -37 | Helper supervised with a deadline of max_seconds + 10 s; graces arm 1 s, cooperative 3 s, terminate 1 s, kill 1 s | confirmed (`sources/camera_helper.py` 543-547) |
| helper-53, orchestration-42 | Window bounds on the camera half: stop at seconds + 30 s (+ 15 s armed), SIGTERM 25 s later, give up 25 s after that; never killed | confirmed (`guided_run.py` 36-46) |
| orchestration-37, residue-and-load-46 | Display worker: stop at seconds + 40 s; SIGTERM after 15 s; kill (worker alone) after 15 s more | confirmed (`display_window.py` 94-99, 497-518; `window_worker.py` 276-300) |
| orchestration-10 | Keepalive repeats the visibility request after 2 s; renews no deadline | quote matched |

### What the presence watch keys on

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| watcher-01, residue-and-load-16 | Background `VR_Init`, `IVRSystem` only; 20 ms poll; 500 ms heartbeat; bound 120 s; stall alarm 5 s | confirmed (`presence_watcher.cpp` 38-41, 135-137) |
| bridge-52, orchestration-30, residue-and-load-18 | Only `VREvent_EnterStandbyMode` ends a run; the other six signals are recorded only | confirmed (`presence_signals.hpp` 28-36, 51-64) |
| orchestration-32, residue-and-load-17 | Quit ends the watcher (`runtime_quit`); a blocked call dies by SIGALRM default action; headset checked once at start | confirmed (`presence_watcher.cpp` 156-217) |
| watcher-21, -27, orchestration-31 | Python: 3.0 s of silence is `heartbeat_missed`; watcher bound is seconds + 20, at most 120 | quote matched |
| watcher-24 | Start refused when the headset already reads standby | quote matched |
| watcher-32, -33, -34, bridge-45 | Watch held by L-D4 and L-D5 (always) and the camera half; never by synthetic runs | confirmed (`camera_hud.py` 601-602, 650-651, 715-716) |
| watcher-36 | The guide's 10-second check names no `--presence-watcher` | confirmed (`docs/guides/camera-recognize.md` 142-146) |
| watcher-58 | E101: vrserver's standby line 44 ms before XRService's | confirmed (record, `e101.md` 91-94) |
| orchestration (cannot-be-known 3) | "Standby within 3 ms of XRService's line suggests the standby path involves XRService" | corrected: the 3 ms is the watcher's event against XRService's line (`live-capture.md`, L-D1a). The record also has vrserver's own line first. It does not show the dependence either way |

### What the helper does when frames stop

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| helper-10 | Stop signals blocked and collected only between SDK calls | quote matched |
| helper-17 | After a lost session only the disconnect is called | confirmed (`camera_helper.cpp` 1000) |
| helper-24, -25, residue-and-load-26 | One acquire and release per camera set; at most one set held, only during conversion | quote matched |
| residue-and-load-24 | Retry after a retryable answer has no wait of its own | confirmed (`camera_helper.cpp` 1249-1263) |
| helper-40, -41 | Export `cleanup_ok` is the process tree gone; helper diagnostics capped at 256 lines | quote matched |
| helper-45 | One `run_export` per run; no Python frame-gap timer; never repeated | quote matched |
| helper-57, residue-and-load-55 | E100: frames kept coming after a real removal; about 58 sets a second | confirmed (record, `e100.md` 66, 86-98) |
| helper-59 | E104: provider socket gone after the 2026-11-25 tracking crash, nothing of ours running | confirmed (record, `e104.md` 23-46) |

### Scheduling, realtime, affinity, mlock

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| bridge-33, helper-11, orchestration-60, residue-and-load-1 | No realtime, priority, affinity or memory-lock call anywhere in the code | confirmed (repository search at `779f0e7`) |
| residue-and-load-2 | Only `RLIMIT_CORE` and the dumpable flag, on our own processes | confirmed |
| residue-and-load-3, orchestration-17, helper-9 | Parent-death SIGTERM in bridge, watcher and helper | confirmed (`overlay_bridge.cpp` 89-94; `presence_watcher.cpp` 128-129) |
| bridge-35 | Bridge launched by plain `Popen`: no nice, affinity, class or new session | confirmed (`observed_frames.py` 424-426) |
| residue-and-load-33 | "The client launches the bridge in its own session and process group" | **wrong**: no `start_new_session`; the bridge shares the display worker's group and session (`observed_frames.py` 424-426; `window_worker.py` 279-283) |
| helper-12, residue-and-load-30 | Our native programs start no thread of their own | quote matched |
| orchestration-59, residue-and-load-38 | Detection CPU only, two threads | quote matched |
| residue-and-load-36, -37 | Python waits 10-50 ms slices; window loop sleeps 10 ms (tick 50 ms) | confirmed (`display_window.py` 94, 898-900) |

### Residue after a run

| ID | Fact (short) | Verdict |
| --- | --- | --- |
| helper-8, residue-and-load-21 | Empty lock file in `$XDG_RUNTIME_DIR`, flock while running, never unlinked | quote matched |
| orchestration-58, residue-and-load-47, -48 | Ledger entry, reports, hold-release file remain; bytecode caches | quote matched |
| orchestration-38 | Unresponsive worker killed alone; bridge retires on parent-death signal, waited up to 13 s | confirmed (`window_worker.py` 276-300) |
| watcher-45 | Watch closed in `finally` whatever happened | quote matched |
| bridge-57, residue-and-load-57, watcher-59 | SteamVR logs and app-key lines for our clients | confirmed as records only (E101, E110, E112) |
| residue-and-load-58 | Earlier SteamVR deaths with nothing of ours running (E102 vrcompositor SIGXCPU; E104 XRService abort) | confirmed (record, `e102.md` 48; `e104.md`) |

### Vendor SDK facts

helper-03 and helper-04 describe the vendor's client headers. They were not
re-read for this public study, and nothing here rests on them beyond what
`tools/camera_status_map.hpp` itself shows.

### Facts found wrong or corrected

| ID | Verdict | What the code says |
| --- | --- | --- |
| residue-and-load-33 | **wrong** | The bridge is not in a session or process group of its own. It is an ordinary child in the display worker's group. The worker is killed alone so that the bridge can retire on its parent-death signal (`sightcircuit/runtime/window_worker.py` 279-283) |
| bridge-42 | corrected | After SIGKILL the client waits 2 s and then reports cleanup unconfirmed |
| orchestration reasoning on E101 | corrected | The record shows vrserver's own standby line first, and XRService "received" the standby from SteamVR. It does not show that the standby path depends on XRService |
