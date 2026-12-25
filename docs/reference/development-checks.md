# Development checks and CI

The [development guide](../development.md) gives the recommended local setup
and check sequence. This reference explains what each check proves, its
artifacts, and the distinction between local tests, CI runners, and Frame results.

## What validation demonstrates

The smoke check generates an MJPEG video from 12 copies of the upstream sample
image, reads all 12 frames with OpenCV's FFmpeg backend, runs the default
detector (MobileNet-SSD) on CPU, and requires bicycle, car and dog detections on
each frame. Every registered detector also runs once on the sample image and
must find each of bicycle, dog and car or truck that its vocabulary has. Qt renders the
annotations and writes a nonblank screenshot. A separate bundled ONNX
multiplication graph executes with checked numerical output.

It invalidates the previous `artifacts/smoke/readiness.json` before importing
`sightcircuit` or any runtime dependency and writes a new report only after
success. The detector fixture is a development check, not a selected production
model.

| Path | Contents | Committed? |
| --- | --- | --- |
| `.venv/` | Dedicated Python environment | No |
| `.cache/uv/` | Default package cache | No |
| `.cache/sightcircuit/assets/` | Verified model, model configuration and sample image | No |
| `artifacts/smoke/readiness.json` | Current passing validation report | No |
| `artifacts/smoke/detection-window.png` | Rendered detection result | No |
| `artifacts/smoke/sample.avi` | Generated repeated-image MJPEG video | No |
| `scripts/smoke-assets.json` | Immutable fixture URLs and SHA-256 checksums; downloads retry transient network errors four times with a 2, 4, 8 s backoff and never retry a wrong digest ([development](../development.md#prerequisites)) | Yes |

Set `UV_CACHE_DIR` or `XDG_CACHE_HOME` before setup to reuse another writable
package/font cache. The fixture directory stays repository-local. The downloader
also accepts `--asset-dir` for isolated download checks; the smoke check uses the
default fixture directory.


## Window rendering and hardware

The default smoke check sets `QT_QPA_PLATFORM=offscreen` when unset. It shows no
visible desktop UI and exits after checking the frames. Visible presentation
needs a working display server and Qt platform libraries. The interactive
prototype is `scripts/replay_window.py`. OpenCV is installed headless; the
replay app uses Qt for presentation.

OpenCV 4.12 is pinned because the Caffe importer needed by this fixture was
removed from OpenCV 5. The wheel includes its own FFmpeg backend; the current
smoke script does not invoke a separately installed `ffmpeg` executable.

Do not copy an x86_64 virtual environment onto the headset. Device dependencies
and camera/runtime capabilities must be installed and verified for the target
architecture. [Status](../status.md) distinguishes device confirmations from cloud
tests and lists unverified capture, geometry and performance capabilities.
See the [camera guide](../steam-frame-camera.md) and
[implementation milestones](../architecture.md) for their technical constraints.


## Continuous integration

[Development checks](../../.github/workflows/checks.yml) run on x86_64 for
pull requests and main pushes. [ARM64 checks](../../.github/workflows/arm64.yml)
run on main pushes and on demand, with an optional pacing run. ARM64 is the
headset's architecture, but a runner has no Frame drivers, SteamVR, or cameras.
Local checks and GitHub Actions results remain separate evidence.

The [shared workflow](../../.github/workflows/check-jobs.yml) has four jobs:

| Job | Work and limits |
| --- | --- |
| `native` | Lint on x86_64, check generated HUD headers, build native helpers (including the camera helper's fake backend; its SDK unit is compiled to an object by the tests and never linked) and all capture-reference fixtures, then run the system-Python suite once with native modules pinned against skips. Probe checks use explicit missing-runtime paths; no headset is involved. |
| `decoder` | Install `requirements-replay.lock` alone (PyAV) and run, under the no-skip runner, the minimal environment's own contract: `test_replay_decode_check` (the fragmented two-track HEVC recording, each track decoded at its own width) and `test_recording_growth_check` (real encoded fragments). These are the only tests that pass with PyAV and not without it, so a missing PyAV fails the job (work-order lane T, T3). It runs beside the other jobs. |
| `replay` | Install window dependencies (which first sets up the decoder environment), build the bridge, fetch seed images, and run the full suite with the relevant modules pinned against skips. Check generated documentation and links; run the smoke environment on x86_64. |
| `replay-pacing` | On-demand ARM64 replay of the synthetic stand-in; publishes runner-CPU latency reports, never Frame measurements. |

A newer push cancels superseded pull-request runs. Changes limited to the
listed documentation paths run [Documentation checks](../../.github/workflows/docs.yml):
local links, preserved anchors, generated summaries, and the checker/generator
unit tests. Documents used by procedure-contract tests stay on the full run.
`tests/test_workflows.py` keeps path lists aligned and checks that the modules
pinned against skips exist. The documentation checker never executes code blocks.

The native suite validates mirror discovery, Linux interfaces, synthetic
shared-memory publication, and bounded worker failures. The replay suite adds
decoding, inference, offscreen rendering, HUD, agent, and seed-regression tests.
`scripts/run_tests_no_skips.py --all` runs the full suite once and fails if a
module named on the command line skips a test; dependency-specific skips in
other modules remain allowed. Read the results rather than inferring coverage
from a successful process exit alone.

The runner is the suite's entry point and does two more things there:

- `--durations FILE` writes each test module's wall time and test count as
  JSON and prints the modules slowest first. A module's time runs from the end
  of the previous test (or the start of the run) to the end of each of its
  tests, so class and module fixtures count with the tests they serve; what
  follows the last test goes to the last module. These are runner-CPU numbers
  for the planned suite time budget, never Frame measurements.
- `--budget tests/time_budget.json` enforces the suite time budget (work-order
  item B7): every module's wall time, measured as for `--durations`, against
  its ceiling in the file (or the file's `default_seconds` for a module it
  does not list), and the run against `total_seconds`. A violation fails the
  run after the tests have finished, naming each module, its time and its
  ceiling; the tests themselves still report their own result. CI passes the
  option in both no-skip runs. The ceilings come from the cloud runner's
  durations of 2026-11-07 (`test_frame_agent` 54 s, `test_bounded_worker`
  48 s, the next nine between 8 and 18 s, everything else under 7 s, 308 s in
  all) with about three times margin for a loaded runner: 180 s and 150 s for
  the two largest, 30 to 60 s for the listed middle, a 30 s default and a
  900 s total. The total was raised to 1200 s on 2026-11-25: with
  `tests/test_box_panel_bridge.py` added (about 40 s), the replay job's
  whole-suite run took 861 s and then 932 s on the cloud runner for the same
  2064 tests, so the old total no longer covered a slower runner. A ceiling bounds runner time and is never a reason to skip or
  shorten a test: raise it, with the measurement that needs it, when a module
  legitimately grows. `tests/test_run_tests_no_skips.py` checks that every
  listed ceiling names an existing module and that CI enforces the file.
  Added 2026-11-08 (F3b): `test_fallback_measure` 60 s, from 21 to 28 s
  measured on the x86 cloud container over ten runs (the real validation
  bridge end to end, a fake marker bridge driven for several seconds of
  cycles, and the marker decode on fixture frames), with about twice the
  margin; the ceiling is a cloud measurement, not a Frame one. Added
  2026-11-09 (S7): `test_camera_helper_source` 90 s and
  `test_camera_recognize` 90 s, from 22 s and 35 s measured on the x86 cloud
  container (one launch of the stand-in helper through the supervision
  primitive per invalid stream of the fake catalogue, the deadline and
  escalation cases, and the end-to-end runs with a slow stand-in detector), with about
  three times and about two and a half times the margin. Added 2026-11-16 (L9):
  `test_camera_hud_command` 240 s, from 73 s measured on the x86 cloud
  container (one build of the helper's fake backend and two of the fake
  OpenVR runtime, the validate mode, the bounded and the signalled runs on
  the fake runtime, and a run behind a bridge that takes six seconds to
  start), with about three times the margin. Added 2026-11-19:
  `test_camera_guide` 150 s, from 55 s measured on the x86 cloud container
  over three runs (one build of the helper's fake backend, the guided window
  clicked through offscreen against the stand-in helper and, in `--validate`,
  against the fake backend, each screen waiting out its guard interval in
  real time), with a little under three times the margin.
- Before the tests run it normalises SIGINT for the suite's children. A test
  process started with SIGINT ignored (a background job of a shell without job
  control) passes that ignore to every subprocess the tests signal, so the
  subtests that send SIGINT would depend on how the suite was started. An
  ignored SIGINT is replaced by Python's default handler, which a child does
  not inherit, and the runner says so on its error stream. A plain
  `python -m unittest discover` run does not normalise anything; use the
  runner when the suite is started from such a shell. SIGHUP is left as it is:
  the agent runner honours an inherited ignore by design (see its
  `Interruption` class), and a suite started under `nohup` would see its
  SIGHUP subtests fail for that reason.
- CI keeps both budgeted runs' module times (work-order lane T, T1). Each
  writes its `--durations` file (`test-durations/native.json` in the native
  job, `test-durations/replay.json` in the replay job) and uploads it as an
  artifact named `test-durations-<runner>-<job>-<commit>`, for example
  `test-durations-ubuntu-24.04-arm-replay-<full commit hash>`: the runner
  label names the architecture (`ubuntu-24.04` is x86_64,
  `ubuntu-24.04-arm` ARM64), the job which run it was, and the commit the
  revision GitHub ran (`github.sha`: the pushed commit on a main push; on a
  pull request, the merge commit GitHub tested, not the branch head, which
  the run's page names). The upload runs also when the suite failed or went over budget
  (`if: always()`): the runner writes the file after the tests and before
  it decides the exit code, so a failing or over-budget run still has it
  (`tests/test_run_tests_no_skips.py` checks both cases, and
  `tests/test_workflows.py` that both runs write and upload it). Only a run
  killed outright (a crash of the interpreter, the job's timeout) leaves
  none. The artifacts are on the workflow run's page under "Artifacts", or
  `gh run download <run id> --name test-durations-<runner>-<job>-<commit>`
  fetches one. To see which modules grew most from one run (`old.json`) to
  another (`new.json`), largest growth first, as seconds more, seconds now
  and the module (a module new in the later run counts all its time as
  growth):

  ```bash
  jq -r --slurpfile old old.json '.modules | to_entries | map((.value.seconds - ($old[0].modules[.key].seconds // 0)) as $grew | [$grew, .value.seconds, .key]) | sort_by(-.[0]) | .[:15][] | "\(.[0] * 1000 | round / 1000)\t\(.[1])\t\(.[2])"' new.json
  ```

### Cancellation test root cause (2026-11-07)

`test_bounded_worker.test_pipeline_cli_parent_cancellation` failed on loaded
runners with `cleanup_ok` false after SIGTERM ([E84](../evidence/e084.md)).
Reproduced on the cloud runner (x86_64, 4 cores) with
`stress-ng --cpu 8 --cpu-method matrixprod` running throughout and a loop that
replays the test's exact command and readiness probe: 5 red runs in 200 (3 of
50, 0 of 50, 2 of 100), 0 of 3 unloaded. None of the three paths the
[architecture council](../history/2026-11-07-architecture-council.md#the-cancellation-race)
suspected was involved in any of the 200 runs: `source_cleanup_ok` (the
worker's capture-thread join), `report_reader_stopped` (the guardian's reader
join) and `guardian_report_reader_stopped` (the outer join) were never false.
Every red run had the worker killed by SIGTERM's default disposition
(`worker_exit_code` -15, forced termination, no report) 10 to 24 ms after it
was spawned. The cause was the probe: it read the guardian's kernel children
list and the candidate's caught signals from `/proc`, and a forked child that
has not yet exec'd is already listed there with its parent's caught signals
and command line (the two instrumented batches recorded the guardian's own
`--guard` command line in both red runs). Under CPU oversubscription that
window lasted long enough for the probe to fire, and the SIGTERM then reached
a worker that had exec'd but not yet run `stop_on_signals()`. The guard
reported that truthfully as a forced termination. The fix is work-order item
B3, the supervision primitive (`sightcircuit/runtime/supervision.py`): a
worker arms its handlers through an inherited descriptor and a cancellation
that arrives earlier waits, bounded, for the arm; the test's probe also
requires the exec'd worker. Its acceptance is fifty consecutive green runs of
the test under the same stress command.

### Held-signal flake root cause (2026-11-08)

Two runner failures on commits that touched no runtime code, both in the
replay job, both ending a cooperative worker by force after it had armed:

- Checks run 90, attempt 1 (pull request #29, `1be5eefe`):
  `test_supervision.SupervisedOwnedTests.test_a_signal_during_process_start_is_held_and_raised_once_the_worker_can_be_ended`
  reported `cancelled`, exit 143, `cleanup_ok` false, `worker_exit_code` -9,
  `worker_forced_termination` true, an empty report ("Expecting value: line 1
  column 1") and 6.113 s elapsed: the arm, the whole 5 s cooperative grace, a
  group SIGTERM the worker also survived for the 1 s terminate grace, then
  SIGKILL. The re-run and five local runs passed.
- Checks run 93 (main, `1889e56e`), the decoder-only `unittest discover` step:
  `test_bounded_worker.BoundedWorkerTests.test_a_cancellation_before_the_worker_arms_waits_for_its_handler`
  reported `worker_armed` true, `worker_exit_code` 130 and
  `worker_forced_termination` true after 1.464 s: the fixture's 0.4 s arm, its
  1.0 s cooperative grace with no reaction to SIGTERM, then the group SIGTERM,
  to which the worker *did* react and exited cooperatively.

Reproduced on the cloud container (x86_64, 4 cores, Python 3.12.3) with
`stress-ng --cpu 8 --cpu-method matrixprod` running throughout and the test
alone in a loop (`python3.12 -m unittest <test id>`), with an import hook
that, before the primitive's group termination, read the still-living worker's
`/proc` signal state and made it dump its Python traceback through
`faulthandler` on SIGUSR1. The loop and the hook are `tests/stress_supervision.py`
(not a test; `unittest discover` ignores it), which takes the test ids, the
run count, the load (`--stress stress-ng`, the default; `--stress python`,
eight busy loops, when `stress-ng` is not installed, as it is not in the cloud
container by default; `--stress none`) and `--probe` for the hook, and keeps
red runs and probe output under `artifacts/stress-supervision/`. The result:
1 red run in 1600 (one in the first 400, none in the next 1200) for
the supervision test and 0 in 900 for the bounded-worker test, whose face
of the race did not recur under this load. The one red run matched run 90
exactly (exit 143, `worker_exit_code` -9, empty report, 6.5 s), and its
worker's traceback was the cause:

```text
File "threading.py", line 300 in __enter__     # Condition.__enter__: acquiring the event's lock
File "threading.py", line 623 in set           # Event.set
File "sightcircuit/runtime/guard.py", line 103 in <lambda>   # the stop handler
File "threading.py", line 350 in wait          # Condition.wait, the lock still held
File "threading.py", line 655 in wait          # Event.wait
```

The worker was sleeping in a futex with no signal pending and SIGTERM caught.
Its stop handler, `lambda *_: stop.set()`, ran on the main thread between two
bytecodes of `Event.wait()`, inside the region where `wait` holds the event's
condition lock (from its entry until `Condition.wait` releases the lock
around the waiter acquire). `Event.set()` then blocked on that non-reentrant
lock, held by the very thread running the handler: a deadlock the group
SIGTERM could not break (its handler ran nested, into the same acquire), so
only SIGKILL ended the worker. None of the three candidates in the work order
was involved: the worker had armed before the SIGTERM, the empty report was
the consequence of the kill, not a reader fault, and there was no window
between the arm and the grace.

Run 93 is the second face of the same handler. A Python-level handler runs
only when the main thread next executes Python code; a signal whose C-level
delivery lands after the eval loop's last check and before the main thread
blocks in the waiter's lock acquire is not handled until that acquire returns
(only a signal arriving *during* the acquire interrupts it). The slow-arm
worker therefore sat in `stop.wait(10)` with its SIGTERM already delivered,
and the group SIGTERM, which did arrive during the acquire, ran the handler
and let it exit 130. Both are deterministic in `tests/test_supervision.py`
(`StopRelayTests`): holding the event's lock while the signal arrives
reproduces the deadlock, and delivering the signal to another thread, which
never interrupts the main thread's acquire, reproduces the deferral; on the
old handler the first hangs and the second waits the whole timeout.

The fix is in the primitive, not in a budget: `supervision.stop_on`, which
`guard.stop_on_signals` now uses, installs a handler that takes no lock (one
non-blocking write to a pipe) and makes that pipe the process's wakeup
descriptor (`signal.set_wakeup_fd`), so the C-level delivery of a stop signal
writes its number at once, from whichever thread received it, whatever the
main thread is doing. A daemon relay thread reads the pipe and sets every
registered stop event on its own thread, where a lock the main thread holds
is contention, not a deadlock; it drains the pipe before setting, so one
signal's two bytes (the descriptor's and the handler's) cannot set an event
registered later, and a forked child's copy of the relay is inert (closed
descriptors forgotten, the handler a no-op) until the child installs its own.
`test_mirror_launcher`'s check that a raised
signal sets the event now waits for the relay instead of asserting
synchronously. Acceptance, as for the cancellation race above: the same
stress loop on the fixed checkout (`tests/stress_supervision.py` with the
same load), 0 red runs in 1600 for the supervision test and 0 in 600 for the
bounded-worker test, fifty consecutive green runs being the bar. These are runner-CPU observations on x86_64; nothing here
ran on the Frame.

The optional pacing run uses a generated 2464 × 2464 HEVC clip at 60 fps with
seeded noise. It replays 40 processed frames at a 5 fps cap with two and four
decoder threads, and checks the [latency statistics](pipeline.md#latency-statistics).
Its content differs from the original E62 clip, so timings and bitrate are not
reproductions of that device input. To reproduce one runner configuration:

```bash
mkdir -p artifacts/replay-pacing
.venv-replay/bin/python scripts/replay_standin.py artifacts/replay-pacing/standin.mp4 \
  > artifacts/replay-pacing/standin.json
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python scripts/replay_window.py \
  artifacts/replay-pacing/standin.mp4 --realtime --decode-threads 2 --max-frames 40 --max-fps 5 \
  --report artifacts/replay-pacing/realtime-2-threads.json
```

### The validation stand-in's stop handler (2026-12-25)

One runner failure on main at `8374d02`, the push run after #212 was merged
(Development checks, job `x86_64 / replay`, attempt 1), in one test of 2,858:
`test_camera_hud_command.ValidateTests.test_validate_runs_the_whole_path_with_nothing_real_in_it`
reported `validation_failed` with `window_targets_failed`, every other part
ok. Its message named the part and gave none of the part's fields. The same
tree had passed on the pull request's head (`b36a354`, x86_64 and ARM64) and
passed main's ARM64 run, and the failed job's one re-run passed. What the log
does give is the test's time: 127.45 s. Eight passing runs of the same test
on GitHub's x86_64 runners, from 2026-12-22 to that re-run, took 119.51 to
120.50 s, and the five of them on runners as fast as this one (the test
before it took 69.41 to 69.53 s there, 69.46 s here) took 119.51 to 120.02 s:
this run took 7.4 to 7.9 s more.

Close on eight seconds is what one thing costs. A paired flow's camera half whose report
does not confirm its cleanup makes the window hold the pages after the run
until the helper's own bound has certainly passed, 28 s after the half's
start (`CameraHalf.helper_gone_ns`: the run's 3 s, the helper's launch margin
and the watch's arming), so the part takes 31.2 s on the cloud container
where it takes 23.2 s: eight seconds more, measured with the half's report
spoiled both ways (its cleanup not confirmed; no report at all). A half that
fails with its cleanup confirmed ends the part early instead, and a worker
that answers nothing takes far longer.

One way to such a report was found in the code as it was: the handler of the
held-signal flake above, in a module written after that fix (2026-11-25, item
B5) without it. The presence watcher's stand-in
(`sightcircuit/camera/presence_standin.py`) set its stop event from its
signal handler, `lambda *_: stop.set()`. A SIGTERM that lands while the
stand-in is inside its own `stop.wait()` between two heartbeats, holding the
event's lock, leaves the handler waiting for that lock on the very thread
that holds it. The stand-in never leaves, the watch kills it after
`STOP_WAIT_SECONDS` (`forced_kill`, exit -9), the camera report reads
`cleanup_failed`, and the part is not ok.

Shown on the cloud container (x86_64, 4 cores, Python 3.12.3):

- **The stand-in alone.** `tests/stress_standin.py` (not a test; `unittest
  discover` ignores it) starts the stand-in of the checkout that `--tree`
  names with its heartbeat period set to 0.2 ms, so that it is inside the
  wait far more often, sends it SIGTERM after a random 0 to 10 ms, and counts
  the ones that never leave. With main's stand-in, 3,000 times: 66 never
  left, every one of them inside `Event.wait` with the handler waiting in
  `Event.set` (each read with `faulthandler` on SIGUSR1; one is below), and
  2,934 left with exit 0 and their `stop_signal` line. With the fix:
  0 of 3,000. A first loop of the same kind had given 38 of 3,000 and 0 of
  3,000; other work was running on the machine both times, and the count
  moves with it, so a count of none means something only beside a run of
  main's stand-in in the same session.

  ```text
  File "threading.py", line 300 in __enter__     # Condition.__enter__: acquiring the event's lock
  File "threading.py", line 623 in set           # Event.set
  File "sightcircuit/camera/presence_standin.py", line 59 in <lambda>   # the stop handler
  File "threading.py", line 302 in __exit__      # Condition.__exit__, the lock not yet given back
  File "threading.py", line 652 in wait          # Event.wait
  File "sightcircuit/camera/presence_standin.py", line 84 in main
  ```
- **At the place itself** (`tests/test_presence_watch.py`, `StandInTests`):
  SIGTERM raised inside the stand-in's first wait with the event's lock held.
  The old handler never returns and the test fails after its 10 s; the fixed
  stand-in writes `end` with `stop_signal` and exits 0.
- **The part.** The validation's `window_targets` part with main's stand-in
  made to lock up on its stop (its `Event.set` finds the event's lock taken
  by its own thread, as the handler does in the wait): `cancelled`,
  `camera_half_ended`, `camera_status` `cleanup_failed`, `ended_pair`
  `camera_half`, no alignment status; the watcher `forced_kill` true with
  exit -9; 31.2 s.

Not shown: that the run on main failed in this way, since its log has no
field of the part. This way fits its reason, its other parts and its time.
Its rate neither singles it out nor rules it out, and it is known to an
order of magnitude only. The loop's count moves with what else the machine
does: 29, 38 and 66 of 3,000 in three runs beside other work, and in a
reviewer's runs 2 of 2,500 with the loop's cores kept busy and 72 of 1,500
with two free cores to itself. One cycle of the shortened stand-in is
0.34 ms, so that is of the order of 1 to 10 µs of each heartbeat in which a
signal locks it up, which at its real period of 100 ms would be 1 to 10
stops in 100,000. After a sleep of 100 ms the wait holds its lock for
longer than between sleeps of 0.2 ms: an independent check aimed the signal
within half a millisecond of the unchanged stand-in's waking at its real
period, and 29 of 1,244 never left (none of 667 with the fix), about 14 µs
of each heartbeat, 14 stops in 100,000. The whole-path test stops a stand-in
nine times, and six of those stops can fail it: the four camera passes and
the two paired halves (a camera window's part does not read how its watcher
ended). The paired halves do not stop theirs at a random moment: the
stand-in helper's run of 2.8 s ends beside the stand-in's 29th heartbeat, and
a second independent check found 21 of 44 such stops within 7 ms of a waking.
By these counts the test fails in this way of the order of once in a
thousand runs, between some hundreds and some thousands, so in the few
hundred runs since the stand-in exists a sighting was possible and no more
than that. No other way to an unconfirmed cleanup was seen: 24 runs
of the part beside six busy loops and 360 of the camera half alone beside
four all passed. Four independent reads of the code, each given the failed
run's evidence and none the cause (the helper's end, the watch, the worker
and the window, what #212 changed), named this handler first. The other ways
that they found need a trigger that nothing in the run supplies: the helper
killed by a signal, a worker that ends without its report, or a process held
for three to five seconds at one moment. All but one of them leave other
fields behind (`camera_status` `error`, `stopped` or `presence_watch_lost`
with the watch clean, or no report at all), which the test's message now prints; a stand-in merely held
for three seconds on its stop would read as one locked up does. #212's
changes lie outside this part, whose camera half runs the scripted detector
and whose display draws plain targets.

The fix is the primitive's, as then: the stand-in takes its stop from the
stop relay (`supervision.stop_on`), whose handler takes no lock. The marker
observer's test worker (`tests/test_hud_marker_observer.py`,
`native_synthetic_worker`) set an event that `observe` waits on in the same
way and takes the relay too. `tests/test_supervision.py`
(`HandlersSetNoEventTests`) now reads the `signal.signal` calls of the
checkout's Python files and looks into each handler that is a lambda, a
function or a method of the same file, or either arm of a conditional, for a
call of a `set` method: one is left, the fallback for a host without a wakeup
pipe, inside that branch of `stop_on`. A handler it cannot look into (a saved
one given back, one of another module) is on a list in the test, so that a
new shape is read by a person first; scripts kept as strings are not read.
And the whole-path test says more when a validation fails: its message
carries each failed part as the validation reports it, for each camera pass
its cleanup and how its watcher ended (a pass fails on a watcher that had to
be killed, which the parts of the first three do not say), and each paired
flow's camera half
(`kept_camera_halves`: the window's `paired` block, the camera report's
status and counts, the helper's supervision block, and of the watcher its
exit code, `forced_kill` and `cleanup_ok`), so the next sighting of a camera
pass or a paired part shows how its helper and its watcher ended. The
validation's own report is unchanged.

These are runner-CPU observations on x86_64; nothing here ran on the Frame.
A validation on the Frame uses the same stand-in, so until its checkout has
this change one there can fail the same way: by the cloud's counts of the
order of once in a thousand validations (the Frame's own rate is not measured). A
second validation would then very likely pass; a session's page stops on a
failed validation and asks the coordinator, who asks for the second one.

## Generated evidence summaries

Detailed records live under [evidence](../evidence/README.md); the coordinator
allocates IDs and updates `docs/evidence/index.json`. Reviewed capability rows
in `docs/status-data.json` generate the grouped status matrix and the marked architecture
progress summary. The same generator builds the evidence catalog from the index.
Preserve all historical evidence headings and E63–E71's
reconstructed uncertainty. From the checkout:

```bash
python3 scripts/generate_status.py
python3 scripts/generate_status.py --check
python3 scripts/check_docs.py
python3 -m unittest tests.test_generate_status
python3 -m unittest tests.test_check_docs
```

The generator checks identities, provenance, missing history and evidence
references before writing. The root README keeps short entry points; its older
narrative and links remain in [README history](../project-history.md). The
[qualification design](../hud-qualification.md) owns the proposed G4 method and
separately scoped device-validation evidence path. These offline documents and
schemas do not qualify a mapping or open production output.
