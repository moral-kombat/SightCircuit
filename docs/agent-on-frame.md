<a id="plan-run-claude-code-on-frame-for-automated-testing"></a>
<a id="goal"></a>

# Claude Code on the headset

What the guarded agent on the headset may do, what holds it to that, and how far the work is. To run it,
use [Frame sessions](guides/frame-sessions.md#run-automated-checks-with-an-on-device-agent).

The guarded agent is Claude Code, started in the project's folder on the headset. It runs a fixed list of
checks and drafts a summary. It cannot use the camera, show anything in the headset or restart anything.
What can be seen, and whether passthrough and tracking are normal, only the wearer can say.

This agent is a tool beside the program, outside the [gates](live-capture.md#edge-hud-acceptance-gates). The
[checkpoint manifest](reference/hud-development.md#checkpoint-artifact-manifest) lists its files in a group
of their own, `agent`.

**The Frame manager is a different agent session.** It starts outside this folder, so this guard does not
limit it ([E82](evidence/e082.md), [E118](evidence/e118.md)). It works on the owner's clicks
([who is who](glossary.md#people-and-sessions)).

<a id="safety-model"></a>
<a id="1-a-fixed-task-runner-is-the-only-command-the-agent-may-run"></a>
<a id="2-claude-code-permissions-allow-only-the-runner"></a>
<a id="3-a-pretooluse-hook-re-checks-every-bash-call"></a>
<a id="4-operating-limits"></a>

## What holds it to the list

1. **One command.** The agent may run only the task runner, `scripts/frame_agent_run.py`. The runner takes
   the name of a task, never a command. The list is in `sightcircuit/agent/tasks.py`.
2. **Permissions.** The settings installed in that folder allow the runner and the summary file. They keep
   private pictures, recordings and credentials unread. What they allow counts only once the folder is trusted
   in Claude Code ([setup](guides/frame-sessions.md#guarded-claude-code-settings)).
3. **A guard.** A hook checks every command, file, search and web call before it happens: the exact command,
   and where a path really leads. If the guard itself fails, the call is blocked.
4. **Limits.** The tasks read the state of services and change none. They write to the local environments,
   `.cache/` and `artifacts/`. An [update of the checkout](guides/frame-sessions.md#updates-and-checkout-state)
   has conditions of its own.

The [first design](history/agent-on-frame-2026-11-01.md#safety-model) explains each part and its limits.

## Test tiers

| Tier | What is in it | May the agent run it? |
| --- | --- | --- |
| A | Setup, inventory, service states, builds, offline tests, replay without a display, detector comparison on existing stills | Yes: fourteen tasks |
| B | Recognition in the SteamVR mirror, new stills | No. It needs a wearer and their approval (Phase 4 below) |
| C | The public camera probe, restarts of SteamVR or of the session, trials of the capture layer | Never. A person runs them [over SSH](on-device.md#verify-independent-ssh-access), after a separate review and approval |

The runner refuses every Tier B and Tier C task by name. Two of them, `tier-b/overlay` and
`tier-c/hud-calibration`, are refused as retired.

<a id="phases"></a>
<a id="phase-0-install-and-verify-manual-owner"></a>
<a id="phase-1-runner-guard-and-settings-cloud-work"></a>
<a id="phase-2-first-agent-driven-tier-a-run-approval-needed"></a>
<a id="phase-3-on-demand-runs-from-the-app-or-cloud"></a>
<a id="phase-4-wearer-assisted-runs"></a>

## How far it is

| Phase | What | State |
| --- | --- | --- |
| Phase 0 | Install and verify Claude Code on the headset | Done on 3 November 2026 ([E82](evidence/e082.md)). The signature check was repeated for version 2.1.319 ([E86](evidence/e086.md)) |
| Phase 1 | The runner, the guard and the settings | Built and tested in the cloud ([E77](evidence/e077.md), [E84](evidence/e084.md)) |
| Phase 2 | The guard tested on the headset | Done on 8 November, with fewer cases than planned ([E92](evidence/e092.md)) |
| Phase 3 | Runs started from the app or the cloud, or on a schedule | Not built |
| Phase 4 | Runs with a wearer (Tier B) | Not built. A refusal that says "until Phase 4" means this |

- **In the guard test** seven forbidden attempts were made. All were refused and none ran, and the one allowed
  task passed. The [guide](guides/agent-enforcement-test.md) says how to repeat it. That needs a new approval.
- **In use** on 22 December the agent updated the checkout and ran twelve tasks ([E118](evidence/e118.md)).
  Eight passed, three ended with exit code 1, and the unit tests hit their 1,800-second limit. The guard also
  blocked another agent session that had been started in the same folder.
- **Not measured:** how much the agent itself slows down what it measures. Compare speeds only between runs
  made the same way.

## Where Claude Code runs

- **Option A: on the headset, in the project's folder.** This is what the guard covers.
- **Option B: Remote Control**, a way to drive that same session from elsewhere. Proposed only.
- **Option C: Claude Code on a PC, sending commands over SSH.** The guard does not cover this. Do not use it as
  it is. It first needs a check of its own on the headset, for example a forced command that accepts only task
  names, and a separate review. A rule on the PC that only compares the start of a command is not enough.

The install script names option C when Claude Code cannot start on the headset. The
[old comparison](history/agent-on-frame-2026-11-01.md#where-claude-code-runs) has the reasons.

## Evidence handling

Keep what the agent ran apart from what the wearer said, from cloud checks and from CI. The agent only drafts
its summary. The coordinator reviews it and writes the [evidence record](evidence/README.md#maintaining-evidence).
Private pictures stay on the headset. A program that ended cleanly does not prove that the view came back.

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

- <a id="prior-work"></a>[Prior work](history/agent-on-frame-2026-11-01.md#prior-work)
- <a id="open-questions-and-risks"></a>[Open questions and
  risks](history/agent-on-frame-2026-11-01.md#open-questions-and-risks)

</details>
