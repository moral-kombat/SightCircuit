# Development checks and CI

What each check covers, what a pass proves, and how CI runs them. The commands to run before a push are
in [development](../development.md#run-the-development-checks).

**No result here comes from the headset.** The checks run on a development machine or in CI, with
stand-ins for the camera and SteamVR.

| Check | What it covers | What it does not cover |
| --- | --- | --- |
| Seed run | Every registered detector on the public test pictures, against pinned counts | Speed, and pictures from the headset |
| Test suite | The code, with stand-ins | Real drivers, SteamVR and cameras, and what the wearer sees |
| `ruff`, `bash -n` | Python style and common errors; the syntax of every shell script | Whether the code does the right thing |
| The two header checks | The generated C++ headers match the Python contracts | The programs built from them |
| Smoke check | The small environment, with a generated video | A real recording, a camera, the headset |
| `check_docs.py` | Local links and old section addresses | Web pages, and whether a command in a page works |
| `generate_status.py --check` | The generated pages match their sources | Whether a record is right |

<a id="what-validation-demonstrates"></a>

## The smoke check

`scripts/smoke_check.py` shows that the small environment works:

1. It deletes the last report, so that an old pass is never taken for a new one.
2. It runs a small ONNX graph that comes with ONNX Runtime and checks the numbers.
3. It writes a video of 12 copies of a sample picture, and runs every registered detector once on that
   picture.
4. It reads the 12 frames back through OpenCV's FFmpeg and runs the default detector, MobileNet-SSD, on
   each of them, on the CPU.
5. Qt shows the frames with their boxes and saves a screenshot, which must not be blank.
6. It writes the new report.

A detector must find a bicycle, a dog, and a car or truck, as far as it knows these names. MobileNet-SSD
must find them on every frame. The run over the video fails if it takes longer than 30 seconds.

| Path | Contents |
| --- | --- |
| `artifacts/smoke/readiness.json` | The report. It exists only after a pass |
| `artifacts/smoke/detection-window.png` | The screenshot |
| `artifacts/smoke/sample.avi` | The generated video |
| `.cache/sightcircuit/assets/` | The checked models and the sample picture |
| `.cache/uv/` | Downloaded packages |
| `.venv/` | The environment |

None of these is committed. `scripts/smoke-assets.json` is: it holds the address and the SHA-256 of each
download.

- After a network error or a passing server error, a download is tried again: four times in all, with 2, 4
  and 8 seconds between the tries. Any other failure is final, a wrong checksum included.
- If a file in the cache has a wrong checksum, setup stops and says "Inspect/remove that generated file,
  then rerun setup."
- `UV_CACHE_DIR` and `XDG_CACHE_HOME` move the package cache and the font cache. Set them before setup.
  The models and the picture always stay in the checkout.
- `scripts/fetch_smoke_assets.py --asset-dir DIR` downloads to another folder, to test the downloads
  alone.

<a id="window-rendering-and-hardware"></a>

### Qt and OpenCV

- The smoke check draws offscreen unless `QT_QPA_PLATFORM` is set. A visible window needs a display
  server and Qt's platform libraries.
- OpenCV is installed without windows of its own. Qt shows the pictures.
- OpenCV must stay below version 5, which dropped the reader for MobileNet-SSD's Caffe files.
- OpenCV brings its own FFmpeg. No separate `ffmpeg` program is used.

## Continuous integration

| Workflow | Machine | Runs |
| --- | --- | --- |
| [`checks.yml`](../../.github/workflows/checks.yml) | x86_64 | For every pull request and every push to main |
| [`arm64.yml`](../../.github/workflows/arm64.yml) | ARM64 | For every push to main, and on demand |
| [`docs.yml`](../../.github/workflows/docs.yml) | x86_64 | When a listed documentation page changes. If nothing else changed, the other two do not run |

The headset has an ARM64 processor too. But CI's machine has no headset drivers, no SteamVR and no
camera. **A pass in CI is never a result from the headset.**

`docs.yml` checks links, old addresses and generated pages, and runs the tests of these two checkers. A
page that other tests read is not on its list and gets the full checks. The list stands in all three
files and must be the same there; `tests/test_workflows.py` enforces both rules.

A newer push to a pull request cancels its older run. Runs on main are never cancelled.

To run the ARM64 checks on a branch, open Actions on GitHub, choose "ARM64 checks", then "Run workflow"
and the branch. Tick "pacing" there for the [pacing run](#the-pacing-run).

### The jobs

[`check-jobs.yml`](../../.github/workflows/check-jobs.yml) holds the jobs that `checks.yml` and
`arm64.yml` share.

| Job | In short | Limit |
| --- | --- | --- |
| `native` | Builds every native program, then runs the whole suite without Python packages | 30 minutes |
| `decoder` | Two test modules with only the video decoder installed | 15 minutes |
| `replay` | The seed run and the whole suite, with the full window environment | 60 minutes |
| `replay-pacing` | Times the replay of a generated clip. Only on demand, on ARM64 | 25 minutes |

- **`native`** also checks shell syntax and both C++ headers, and on x86_64 runs `ruff`. The camera
  helper is built with a fake camera, and nothing links the camera SDK. The paused
  [capture reference](capture-provider.md#build-modes-and-their-tests) is built in all six modes and
  never loaded. One test runs alone before the suite: a program that aborts must leave no core file.
- **`decoder`** runs `test_replay_decode_check` and `test_recording_growth_check`, which need only the
  decoder. None of their tests may skip, so a missing decoder fails the job.
- **`replay`** also builds the overlay bridge and the presence watcher, and checks the documentation. On
  x86_64 it ends with the smoke check.

### The test runner

CI starts its tests with `scripts/run_tests_no_skips.py`. It fails if a module that is named on the
command line skips a test, so a broken setup step cannot pass as a row of skips.

| Argument | Effect |
| --- | --- |
| `tests/test_x.py …` | Runs only these modules. None of their tests may skip |
| `--all` | Runs every module once. Name at least one; a module that is not named may skip |
| `--durations FILE` | Writes each module's time and number of tests as JSON, and prints the slowest first |
| `--budget tests/time_budget.json` | Fails the run, after the tests, if a module or the whole run took too long |

**With `--all`, a green run can still hold skips.** Read the lines that count them.

**Time limits.** `tests/time_budget.json` has a limit for each slow module, with the reason. Any other
module gets 30 seconds, and the whole run 2,800. The first limits were about three times what was
measured on 7 November 2026, when the whole suite took 308 seconds. **A limit is never a reason to skip
or shorten a test.** If a module has to grow, raise its limit and write down the measurement there.

**Ctrl-C.** Some shells start background jobs with Ctrl-C ignored, and the programs the tests start
would inherit that. The runner puts the normal handling back and says so. Plain
`python -m unittest discover` does not.

**Do not start the suite under `nohup`.** The agent runner's tests that send SIGHUP then fail.

### Module times from CI

Both runs of the whole suite keep their module times as an artifact,
`test-durations-<runner>-<job>-<commit>`. The runner is `ubuntu-24.04` for x86_64 and `ubuntu-24.04-arm`
for ARM64. The job is `native` or `replay`. For a pull request, the commit is the merge commit that
GitHub tested, not the last commit of the branch.

The artifact is there even if the suite failed or took too long. Only a run that was killed leaves none.
It is on the run's page under "Artifacts", or fetch it:

```bash
gh run download <run id> --name test-durations-<runner>-<job>-<commit>
```

To see which modules grew most from one run (`old.json`) to a later one (`new.json`), use this. The
columns are seconds more, seconds now, and the module. A new module counts with all its time:

```bash
jq -r --slurpfile old old.json '.modules | to_entries | map((.value.seconds - ($old[0].modules[.key].seconds // 0)) as $grew | [$grew, .value.seconds, .key]) | sort_by(-.[0]) | .[:15][] | "\(.[0] * 1000 | round / 1000)\t\(.[1])\t\(.[2])"' new.json
```

### The pacing run

It replays a generated clip in real time: HEVC with seeded noise, 2464 × 2464 at 60 frames a second. It
processes 40 frames, at most five a second, once with two decoder threads and once with four. It then
checks that the report has its [latency numbers](pipeline.md#latency-statistics).

The clip has the size, rate and length of the one in [E62](../evidence/e062.md), but other content. So
the numbers cannot be compared with that record, and they say nothing about the headset. To repeat one
of the two runs:

```bash
mkdir -p artifacts/replay-pacing
.venv-replay/bin/python scripts/replay_standin.py artifacts/replay-pacing/standin.mp4 \
  > artifacts/replay-pacing/standin.json
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python scripts/replay_window.py \
  artifacts/replay-pacing/standin.mp4 --realtime --decode-threads 2 --max-frames 40 --max-fps 5 \
  --report artifacts/replay-pacing/realtime-2-threads.json
```

The first command never overwrites a clip. Delete `standin.mp4` before you run it again.

<a id="cancellation-test-root-cause-2026-11-07"></a>
<a id="held-signal-flake-root-cause-2026-11-08"></a>

## Past flaky failures

These appeared only now and then. New code can bring them back.

**A worker was stopped before its signal handlers were set.** SIGTERM then killed it, and it left no
report ([E84](../evidence/e084.md)). Now a worker says when its handlers are in place ("armed"). A stop
that comes earlier waits for that, for a limited time.

**A signal handler called `Event.set()`.** A handler runs on the main thread. If that thread was just
inside `Event.wait()`, it held the event's lock, and `Event.set()` waited for that lock for ever. In a
second case the handler ran too late. Now the handler only writes to a pipe, and another thread sets the
event ([how a worker is stopped](pipeline.md#the-supervision-primitive)). **Never call `Event.set()` in
a signal handler.**

<a id="the-validation-stand-ins-stop-handler-2026-12-25"></a>

**The validation's stand-in for the presence watcher did the same** (item L41). It was written after
that cure, and without it. At the end of one of the validation's runs it could lock up on its stop
signal and had to be killed. Then that run's cleanup counts as failed, and `camera_hud --validate` can
fail. A run with the real camera never uses the stand-in, and the presence watcher itself does not have
this fault.

- **How often:** very roughly one validation in a thousand, by counts in the cloud. The headset's own
  rate has not been measured.
- **It may be why** main's own check run failed on 25 December, in one test of 2,858, with
  `window_targets_failed`. Its one re-run passed. The log does not prove it, but it fits: no other part
  failed, and the test took almost eight seconds longer than usual, about what a killed stand-in costs
  in the part `window_targets`.
- **In a checkout from before #214** a validation can still fail that way, also on the headset. A second
  validation then very likely passes. On the headset the Frame manager stops first and tells the
  coordinator, who looks at which part failed before asking for it. In the parts `window_canary` and
  `window_targets` of the printed report the sign of it is `camera_status: cleanup_failed`.
- **The next failure says more.** The test of the whole validation now prints what each failed part
  reported. For the camera runs that can fail this way, it also prints how the helper and the watcher
  ended.

`tests/test_supervision.py` searches the checkout for signal handlers that set an event themselves:

- If it shows the file and line of yours, use `supervision.stop_on(event)` instead.
- If it names a handler that it cannot look into, read that handler. Add it to the test's list
  `NOT_LOOKED_INTO`, with its file, only if it sets no event.
- It does not see a handler in a script that is kept as a string, nor what a handler calls. Read those
  yourself.

To hunt a failure like the first two, repeat the test under load:

```bash
python3 tests/stress_supervision.py TEST_ID --runs 50 --probe
```

- `TEST_ID` is the test's name with `tests.` in front, such as
  `tests.test_supervision.SupervisedOwnedTests.test_the_worker_sees_its_cooperative_grace`.
- If the test needs packages, start the loop with `.venv-replay/bin/python` instead of `python3`. Without
  them the test is skipped, and a skipped test counts as passed.
- `--stress` picks the load: `stress-ng` (the default; it must be installed), `python` (eight busy
  loops) or `none`.
- `--probe` records what a worker was doing just before it is killed.
- Failed runs are kept in `artifacts/stress-supervision/`.

The stand-in has a loop of its own. The loop stops it many times at random moments and counts the ones
that never leave:

```bash
python3 tests/stress_standin.py --trials 3000
```

- In a cloud container 3,000 trials take three to four minutes.
- The loop shortens the heartbeat from 100 ms to 0.2 ms, so its count is far above the real rate.
- `--tree` names another checkout to test instead of this one. A busy machine hides the fault. So a
  count of 0 says something only if a stand-in from before #214 locks up in the same session.

The first two fixes had to pass fifty times in a row under load. How each failure was found, with the
traceback and the counts, is in [this page as it
was](https://github.com/moral-kombat/SightCircuit/blob/e81af90b75a6b897a65941604181bf20f0fd1512/docs/reference/development-checks.md#held-signal-flake-root-cause-2026-11-08)
before it was shortened.

## Generated evidence summaries

The records in `docs/evidence/`, their list `docs/evidence/index.json`, and `docs/status-data.json` are
the sources. `scripts/generate_status.py` writes from them:

- the [status page](../status.md);
- the list in the [evidence page](../evidence/README.md#catalog);
- the progress table in the [architecture page](../architecture.md);
- the summary "Where the project stands" in the README and the architecture page.

**Never edit this text by hand.** Change the sources, run `python3 scripts/generate_status.py`, then the
[documentation checks](../documentation-plan.md#verification-and-continuing-maintenance).

`python3 scripts/generate_status.py --check` changes nothing. It fails if a page is out of date. The
generator refuses sources that do not fit together, such as a gap in the numbers or a reference to an
unknown record.

[Maintaining evidence](../evidence/README.md#maintaining-evidence) says how to add a record and who
gives out the numbers. Old record headings stay as they are, and so do the doubts written into E63 to
E71.
