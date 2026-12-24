# Frame sessions

How to run a set of checks on the headset, and how to write down what the wearer saw. There are three tools:

- [The guided shell session](#run-a-guided-shell-session): you run it on the headset, stage by stage.
- [The observation page](#record-headset-observations-for-a-run): a form that the wearer fills in.
- [The agent runner](#run-automated-checks-with-an-on-device-agent): a fixed list of checks that Claude Code on the
  headset may run.

None of them opens the camera, shows the box panel, restarts SteamVR or activates a capture layer.

**This page approves nothing.** What may run now is in [current work](../live-capture.md). First
[check that you are on the headset](../on-device.md#confirm-where-commands-run). These commands do not belong in a
cloud session.

**Stop when** a stage fails, when the wearer is not ready, or when the view or tracking is not normal.

## Run a guided shell session

Run it from the headset's normal desktop session. In a checkout that follows `main`:

```bash
cd "$HOME/sightcircuit"
git switch main
bash scripts/frame_session.sh setup regression pacing
```

The reports and a `summary.md` go to `artifacts/frame-session/<local time>/`.

`setup` changes the checkout: it pulls the current branch and builds the overlay bridge. **On the project's headset
every pull and every build needs the owner's word.** It never switches branches. To stay on a chosen revision,
leave out `git switch main` and run `SKIP_UPDATE=1 bash scripts/frame_session.sh setup regression pacing`.

**Never run `setup` in a checkout that was prepared for a headset session.** The
[headset guide](../on-device.md#obtain-the-repository) says why.

Name the stages you need:

| Stage | What it does |
| --- | --- |
| `setup` | Pulls with `git pull --ff-only`, sets up `.venv-replay` and builds the overlay bridge |
| `regression` | Replays 30 frames without a display |
| `pacing` | Replays 200 frames without a display: at the recording's speed with 2 and then 4 decoder threads, then without keeping that speed |
| `mirror` | Recognises objects in the SteamVR mirror for 10 seconds, at most 5 frames a second. Saves a report and a picture with boxes |
| `stills` | Saves one plain picture from 5 seconds of the mirror for each scene, with a report and an entry in `evaluation/local/frame.json` |
| `evaluate` | Compares the detectors on `evaluation/local/frame.json`. Skipped when that file is missing |
| `window-mirror` | Opens a replay window on the desktop and reads the mirror meanwhile, to see whether the window is in it |
| `overlay` | Retired. If you name it, nothing runs at all: `replay_window_overlay_retired`, exit code 2 |

Without any name it runs `setup regression pacing mirror stills evaluate`. **`mirror`, `stills` and `window-mirror`
need a person in the headset** who aims and then says what they saw.

A short mirror run after `setup`:

```bash
SKIP_UPDATE=1 COUNTDOWN=15 STEP_TIMEOUT=90 \
  bash scripts/frame_session.sh mirror
```

**A failed stage stops the ones after it.** Keep its reports, and check that passthrough and tracking are normal. An
exit code cannot show that.

### Session options and observations

| Variable | Meaning |
| --- | --- |
| `DEVICE` | The mirror's device. Default `/dev/video99` |
| `RECORDING` | The recording to replay. Default: the newest one |
| `SKIP_UPDATE=1` | `setup` does not pull. Its other commands still run |
| `STEP_TIMEOUT` | Seconds allowed for one command. Default 300. A command that runs out has exit code 124 |
| `YES=1` | Asks nothing. Answers are recorded as `unanswered`, and `stills` needs `SCENES` |
| `COUNTDOWN=15` | Before each step that needs the wearer, waits 15 seconds with a bell in the terminal. Answers are recorded as `unanswered` |
| `SCENES` | The pictures that `stills` takes, in the form below |

- **A countdown is not the wearer's agreement.** Ask them before every capture. The terminal's bell cannot be heard in
  the headset, and a first attempt failed because of that ([E81](../evidence/e081.md)). Write down their answers
  yourself, or use the [observation page](#record-headset-observations-for-a-run).
- **`SCENES`** has an entry `id|present,labels|absent,labels` for each picture, with semicolons between them. For
  example `SCENES="rug|chair|couch;tv|tv|"`. Use the names of the COCO list in `sightcircuit/labels.py`, and only for
  things you have checked. Without it, `stills` asks for the names.
- **Pictures stay on the headset**, in `evaluation/local/`, which Git ignores. Never put a picture of a room into Git or
  a transcript.

### Read and record the results

For `pacing`, `realtime_ratio` near 1.0 means that the replay kept up with the recording. The report also has
`processed_fps`, `decode_fps`, `catch_ups`, `frames_dropped`, `mean_processing_ms` and `max_input_age_ms`. None of them
says how a replay looks in the headset.

`stills` writes each picture's checksum into its entry, and `evaluate` checks it. An entry without a checksum is
accepted, here and in the agent's `tier-a/evaluate-local`. To demand one for every entry:

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --manifest evaluation/local/frame.json \
  --require-input-digests --report "evaluation/local/report-$(date +%Y%m%d-%H%M%S).json"
```

Do not choose the default detector from a few pictures. The
[evaluation reference](../reference/detector-evaluation.md#read-the-report) explains the report.

To record a result, follow [maintaining evidence](../evidence/README.md#maintaining-evidence). Give the revision, the
SteamVR version, the command and what was not tested. Keep command results, the wearer's words, cloud checks and CI apart.

## Record headset observations for a run

`scripts/observation_page.py` shows a short form with fixed questions. The wearer opens it in the headset's browser or
on a phone in the same network. It needs only the checkout.

1. Start it before the test and leave it running:

   ```bash
   cd "$HOME/sightcircuit"
   sightcircuit_observations="artifacts/observations/$(date +%Y%m%d-%H%M%S)"
   python3 scripts/observation_page.py --run-dir "$sightcircuit_observations" --minutes 20
   ```

2. It first prints a block of JSON. Open the `url` in it, which contains a random token.
3. Each answer is added to `$sightcircuit_observations/observations.json` with a UTC `submitted_at` time.
4. Stop it with Ctrl-C. It also stops by itself after `--minutes`, and prints how many answers it saved.

| Option | Meaning |
| --- | --- |
| `--run-dir` | Required. The folder for the answers. It can be the folder of a run that has already started |
| `--run-id` | The name shown on the page. Default: the folder's name |
| `--minutes` | Default 20, at most 120 |
| `--port` | Default 8765 |
| `--host` | Default `0.0.0.0`: the whole local network can reach it. `127.0.0.1` keeps it on the headset |

- **Do not leave it running after the session.** The connection is plain HTTP, and the token is its only protection.
- It approves nothing, and the other two tools do not know about it. Write the answers' folder into the session's
  summary, and keep the run's name and revision with them.
- **The answers are the wearer's words.** Record them as such, not as a check of the device.
- Whether the headset's browser can open the address has never been tested. If it cannot, record the address, the error
  and the network setup.

## Run automated checks with an on-device agent

`scripts/frame_agent_run.py` runs checks from a fixed list, by name. It is the only command that the guarded agent,
Claude Code in the headset's checkout, may run. [Claude Code on the headset](../agent-on-frame.md) explains why.

**Only the owner starts that agent.** Its own test has a [guide](agent-enforcement-test.md) and needs an approval.

```bash
cd "$HOME/sightcircuit"
python3 scripts/frame_agent_run.py list
python3 scripts/frame_agent_run.py run tier-a/inventory
python3 scripts/frame_agent_run.py run-tier tier-a
python3 scripts/frame_agent_run.py report latest
```

Only Tier A can run. These checks show nothing in the headset, read no camera frame and change no service. They read
the state of services, build into `artifacts/`, and may update the replay environment. Names from Tier B and Tier C are
refused.

**In a checkout that was prepared for a headset session, leave out `tier-a/build-bridge`, and so `run-tier tier-a`.** It
builds the overlay bridge again, in the place of the one that the session's manifest lists. `run` takes several names:
give it the others. On the project's headset every build needs the owner's word, `tier-a/build-shm-reader` too.

Each run has a folder, `artifacts/agent-runs/<UTC time>-<label>/`. Its `result.json` has the revision, whether the
checkout was clean, the host, and for each task the command, exit code, status and time. It is written again before
and after each task. Every task has its own `stdout.txt` and `stderr.txt`. If a signal stops the run before its first
task, the revision, clean flag and branch are `null`. A run does not look for a leftover `.git/index.lock` then, so
look yourself.

| Status | Meaning |
| --- | --- |
| `passed` | Exit code 0 |
| `failed` | Another exit code. Or programs that the task left behind were still running half a second later; these were then stopped |
| `failed_to_start` | The command could not be started |
| `timed_out` | The task ran past its limit. All its programs are stopped, by force after 10 seconds |
| `skipped_precondition` | Something is missing, for example `.venv-replay` |
| `running` | Still at work |
| `interrupted` | A signal stopped it |
| `not_started` | The run ended before it: `tier-a/setup` failed, the 90 minutes for a run were used up, or a signal came |

| Exit code | Meaning |
| --- | --- |
| 0 | All tasks passed |
| 1 | Not all passed |
| 2 | Refused |
| 3 | Another run is in progress |
| 128 + the signal's number | Stopped by SIGINT, SIGTERM or SIGHUP, for example when the SSH connection dropped |

If the connection may drop, start the run inside `tmux`. `nohup` works too. How tasks are stopped is in the
[pipeline reference](../reference/pipeline.md#the-supervision-primitive).

**A healthy headset does not pass every task.** Read each task's status and reason, not the exit code of the whole run:

- `tier-a/service-preflight` ends with exit code 1 and `steamvr_stop_propagates_to_graphical_session`. That is
  [the expected answer](../history/capture-trials.md#service-only-recovery-rehearsal-result).
- `tier-a/service-report` fails, because there is no successful rehearsal to report.
- `tier-a/evaluate-local` is skipped when `evaluation/local/frame.json` is missing.
- `tier-a/unit-tests` ran into its limit of 1,800 seconds on 22 December 2026 ([E118](../evidence/e118.md)). That is an
  [open item](../live-capture.md#open-items). For tests started by hand, see the
  [rule for offline tests on the headset](camera-hud.md#the-operators-rebuild).

**What the agent hands over** is output from the headset, not the wearer's words, and an exit code does not say what
could be seen. Give `result.json` and the agent's draft summary to the
[coordinator](../glossary.md#people-and-sessions). Pictures of a room stay on the headset; the settings and the guard
keep the agent from reading them.

### Updates and checkout state

`python3 scripts/frame_agent_run.py update <full 40-character commit>` moves the checkout to a merged commit. It first
fetches `origin/main`, and refuses unless:

- the commit is given in full, in lowercase;
- the checkout has no local changes;
- the commit is in the history of `origin/main`;
- it contains the agent's files, and its `GUARD_VERSION` is not lower than the running guard's.

**On the project's headset an update needs the owner's word,** as every pull there does. Never use it in a checkout
that was prepared for a headset session. The Frame manager moves that one, and only when the
[plan](../live-capture.md#what-comes-next) says so.

**This is not a review.** An older commit is accepted if it meets these conditions. The version number does not prove
that its guard is as strict.

**After a refusal or an interruption, run `git status` before you use the checkout.** It may already have moved. A
refusal then says "switched to <commit>, but recording the checkout failed".

- A git command that fails or runs out of time refuses the update, with exit code 2. The fetch has 3 minutes.
- git cannot ask for a password here. A configured credential helper can still run, within the fetch's 3 minutes.
- A git command that runs out of time, or that a signal interrupts, gets SIGTERM first, so that it can remove its lock
  files, and SIGKILL 5 seconds later; ending git takes at most 25 seconds.
- **`.git/index.lock` may be left behind.** The message then names it. Nothing deletes it for you: check that no git
  command is running, then remove it.
- Other lock files are not looked for. The next git command that needs one fails, and `update` refuses with git's error.

After an update the checkout is on a detached `HEAD`. Before you use the shell session's `setup` stage, switch to `main`,
or keep the revision with `SKIP_UPDATE=1`.

### Guarded Claude Code settings

These settings hold Claude Code to the runner. They have been in place on the headset since 3 November 2026
([E82](../evidence/e082.md)). In a checkout that is set up new and has the approval for it, install them once. **Never
install them outside the headset's checkout.**

```bash
cd "$HOME/sightcircuit"
mkdir -p .claude
cp sightcircuit/agent/frame-settings.json .claude/settings.local.json
```

Git ignores the file. Without it, the checkout is back to normal use. With it, Claude Code in this folder:

- refuses what is not allowed, instead of asking;
- runs Bash only for the runner;
- cannot read private stills, recordings, pictures or credentials;
- writes only a run's `summary.md`;
- asks the guard, `scripts/frame_agent_guard.py`, before every command, file, search and web call. The guard blocks
  shell syntax, other commands, web calls, every other write, and reads of pictures, private folders or anything
  outside the checkout.

The guard refuses a `Glob` pattern with a backslash, with `..`, or with a trailing `/`. With one of these, Claude Code
could search a different folder from the one that was checked. Give the folder as `path` instead (`GUARD_VERSION` 4).

**Check that the folder is trusted.** In a folder that is not, Claude Code ignores the list of allowed calls, and
`claude doctor` says:

```text
Ignoring 3 permissions.allow entries from .claude/settings.local.json: this workspace has not been trusted
```

The owner trusted this folder on 8 November ([E92](../evidence/e092.md)). A test without trust would show refusals that
do not come from the guard. So the [guard test](agent-enforcement-test.md) starts with this check.

### Installing Claude Code

`scripts/frame_claude_install.sh` installs and checks Claude Code on the headset. It waits for a key press before each
stage, unless you set `YES=1`. The [first
plan](../history/agent-on-frame-2026-11-01.md#phase-0-install-and-verify-manual-owner) has the procedure.

- **The channel in its summary is the one you asked for** (`CHANNEL`, default `stable`). The installed one is what
  `claude doctor` reports, and the two can differ ([E86](../evidence/e086.md)).
- **The optional `signature` stage** checks the installed program against the signed list of its release. It uses a
  temporary keyring and removes it on every way out.
- Each cleanup call of that stage has a time limit. The `timeout` command's SIGTERM at 20 seconds does not end a hung
  call and its SIGKILL 5 seconds later does. This is not reported, and the keyring's agent may then still be running.

<a id="preflight-advice-from-another-frame-project-upstream-not-our-evidence"></a>

## Advice from another Frame project

This comes from the [development guide][framecorder] of coah80/framecorder (MIT). It is their experience, not a result
of ours.

- **The headset does not answer ping.** Check port 22 instead, for example `nc -z -w 3 <frame-host> 22`. If that does not
  answer either, the headset may be asleep ([L231][framecorder-231]).
- **Desktop Mode has a session of its own.** In a terminal there, use `/run/user/<uid>` for user services instead of
  `$XDG_RUNTIME_DIR` ([L225][framecorder-225]).
- **A game that starts can restart PipeWire.** Whatever holds a stream must notice and connect again
  ([L229][framecorder-229]).
- **Never start a unit that is bound to SteamVR** (`BindsTo=steamvr.service`) while SteamVR is off. It starts SteamVR
  too, and a SteamVR started that way can leave the headset stuck in passthrough ([L62][framecorder-62]).

Our own rule beside it: no task of the runner touches `dsp_service`, `/dev/cdsp`, `/dev/adsp` or SteamVR's
`drivers/cv/bin`. `tests/test_frame_agent.py` checks the list of tasks for these names.

[framecorder]: https://github.com/coah80/framecorder/blob/0c624afb008e0f2e1e467eacae9a9206480943ba/AGENTS.md
[framecorder-231]: https://github.com/coah80/framecorder/blob/0c624afb008e0f2e1e467eacae9a9206480943ba/AGENTS.md#L231
[framecorder-225]: https://github.com/coah80/framecorder/blob/0c624afb008e0f2e1e467eacae9a9206480943ba/AGENTS.md#L225
[framecorder-229]: https://github.com/coah80/framecorder/blob/0c624afb008e0f2e1e467eacae9a9206480943ba/AGENTS.md#L229
[framecorder-62]: https://github.com/coah80/framecorder/blob/0c624afb008e0f2e1e467eacae9a9206480943ba/AGENTS.md#L62
