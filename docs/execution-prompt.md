<a id="contributor-handoff"></a>

# Starting a work session

For a person or an agent who starts work in the cloud. What there is to do stands in
[current work](live-capture.md#current-work-order), not here.

<a id="start-here"></a>

## Before you start

1. Read the [project overview](../README.md), [current work](live-capture.md),
   [scope](poc-scope.md) and [status](status.md).
2. Read [development setup](development.md), then the one [guide or reference](README.md) for the part
   you will change.
3. Look at the working tree, the current branch, and the open and merged pull requests. Keep changes that
   are not yours.
4. Do not take code or a green CI run as proof that something works on the headset.

At the end of a session, hand over through the pages that own the facts: the evidence record, the status
page and current work. Do not write another dated to-do list.

<a id="copy-ready-prompt"></a>

## Prompt to paste

This starts an agent on an agreed task:

```text
Work on the agreed SightCircuit task using the current checkout.
Read AGENTS.md, CONTRIBUTING.md, docs/README.md and the relevant focused guide.
Use docs/live-capture.md for current work and acceptance rows, docs/poc-scope.md
for scope and accepted decisions, and docs/status.md for recorded evidence.
Check current code and merged/open work before reusing a historical handoff.
Preserve unrelated changes and existing production gates. Keep implementation,
offline checks, CI and headset evidence distinct. Update the owning docs with
behavior changes and run the documented relevant checks. Record results with
provenance; do not turn historical one-run approvals into a new device run.
```

<a id="historical-handoffs"></a>
<a id="what-the-old-handoffs-no-longer-describe"></a>
<a id="still-open"></a>

## Old handoffs

The older handoffs explain why the code is as it is. Their tasks, branch names and approvals are history.
Do not carry them out again.

- [7 November 2026](history/coder-handoff-2026-11-07.md), with the
  [review findings](history/coder-handoff-2026-11-07.md#ship-pipeline-follow-ups-2026-11-06) of the day
  before. [E84](evidence/e084.md) says what was merged.
- [31 October to 4 November 2026](history/execution-prompt-2026-11-07.md).

The native tracking reporter from those handoffs was never merged, and its work item is retired. The code
is on the branch `work/native-tracking-reporter-unintegrated`.

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

- <a id="ship-pipeline-follow-ups-2026-11-06"></a>[Ship pipeline follow-ups, 2026-11-06](history/coder-handoff-2026-11-07.md#ship-pipeline-follow-ups-2026-11-06)
- <a id="coder-handoff-2026-11-07-agent-runner-coder-session-closed-after-the-move"></a>[Coder handoff, 2026-11-07](history/coder-handoff-2026-11-07.md#coder-handoff-2026-11-07-agent-runner-coder-session-closed-after-the-move)
- <a id="item-3-the-native-tracking-reporter-carried-over-unfinished"></a>[The native tracking reporter](history/coder-handoff-2026-11-07.md#item-3-the-native-tracking-reporter-carried-over-unfinished)
- <a id="what-that-session-finished"></a>[What that session finished](history/coder-handoff-2026-11-07.md#what-that-session-finished)
- <a id="execution-prompt-complete-the-fixed-edge-hud-work"></a>[Execution prompt: complete the fixed edge HUD work](history/execution-prompt-2026-11-07.md#execution-prompt-complete-the-fixed-edge-hud-work)
- <a id="coder-handoff-2026-11-04"></a>[Coder handoff, 2026-11-04](history/execution-prompt-2026-11-07.md#coder-handoff-2026-11-04)
- <a id="merged-in-this-session"></a>[Merged in this session](history/execution-prompt-2026-11-07.md#merged-in-this-session)
- <a id="open-work"></a>[Open work](history/execution-prompt-2026-11-07.md#open-work)
- <a id="owner-decisions-taken-in-this-session-2026-11-03-and-2026-11-04"></a>[Owner decisions taken in this session (2026-11-03 and 2026-11-04)](history/execution-prompt-2026-11-07.md#owner-decisions-taken-in-this-session-2026-11-03-and-2026-11-04)
- <a id="open-questions-for-the-owner"></a>[Open questions for the owner](history/execution-prompt-2026-11-07.md#open-questions-for-the-owner)
- <a id="follow-ups-found-not-started"></a>[Follow-ups found (not started)](history/execution-prompt-2026-11-07.md#follow-ups-found-not-started)
- <a id="how-this-session-ran-the-work"></a>[How this session ran the work](history/execution-prompt-2026-11-07.md#how-this-session-ran-the-work)
- <a id="coder-handoff-2026-11-03"></a>[Coder handoff, 2026-11-03](history/execution-prompt-2026-11-07.md#coder-handoff-2026-11-03)
- <a id="what-is-done"></a>[What is done](history/execution-prompt-2026-11-07.md#what-is-done)
- <a id="owner-decisions-2026-11-03"></a>[Owner decisions (2026-11-03)](history/execution-prompt-2026-11-07.md#owner-decisions-2026-11-03)
- <a id="open-decisions-for-the-owner"></a>[Open decisions for the owner](history/execution-prompt-2026-11-07.md#open-decisions-for-the-owner)
- <a id="offline-work-that-is-ready-to-pick-up"></a>[Offline work that is ready to pick up](history/execution-prompt-2026-11-07.md#offline-work-that-is-ready-to-pick-up)
- <a id="device-steps-each-needs-the-owners-approval"></a>[Device steps (each needs the owner's approval)](history/execution-prompt-2026-11-07.md#device-steps-each-needs-the-owners-approval)
- <a id="how-the-work-was-run"></a>[How the work was run](history/execution-prompt-2026-11-07.md#how-the-work-was-run)
- <a id="environment-gotchas"></a>[Environment gotchas](history/execution-prompt-2026-11-07.md#environment-gotchas)
- <a id="offline-handoff-2026-11-01"></a>[Offline handoff, 2026-11-01](history/execution-prompt-2026-11-07.md#offline-handoff-2026-11-01)
- <a id="baseline"></a>[Baseline](history/execution-prompt-2026-11-07.md#baseline)
- <a id="blocker-found-in-the-review"></a>[Blocker found in the review](history/execution-prompt-2026-11-07.md#blocker-found-in-the-review)
- <a id="findings"></a>[Findings](history/execution-prompt-2026-11-07.md#findings)
- <a id="packages"></a>[Packages](history/execution-prompt-2026-11-07.md#packages)
- <a id="a-restore-still-capture-and-pin-still-digests-blocker-small"></a>[A. Restore still capture and pin still digests (blocker, small)](history/execution-prompt-2026-11-07.md#a-restore-still-capture-and-pin-still-digests-blocker-small)
- <a id="b-marker-stop-guardian-loss-and-startup-cancel-g2-software-small-to-medium"></a>[B. Marker stop, guardian loss and startup cancel (G2 software, small to medium)](history/execution-prompt-2026-11-07.md#b-marker-stop-guardian-loss-and-startup-cancel-g2-software-small-to-medium)
- <a id="c-device-checkpoint-artifact-manifest-g3-prerequisite-small-to-medium"></a>[C. Device checkpoint artifact manifest (G3 prerequisite, small to medium)](history/execution-prompt-2026-11-07.md#c-device-checkpoint-artifact-manifest-g3-prerequisite-small-to-medium)
- <a id="d-one-hud-and-marker-contract-for-python-and-c-g3g4-medium"></a>[D. One HUD and marker contract for Python and C++ (G3/G4, medium)](history/execution-prompt-2026-11-07.md#d-one-hud-and-marker-contract-for-python-and-c-g3g4-medium)
- <a id="e-wire-qualification-into-the-runtime-g4g5-offline-medium-to-large-after-d"></a>[E. Wire qualification into the runtime (G4/G5 offline, medium to large; after D)](history/execution-prompt-2026-11-07.md#e-wire-qualification-into-the-runtime-g4g5-offline-medium-to-large-after-d)
- <a id="f-one-live-report-runner-and-one-mirror-launcher-structural-medium-after-a-and-b"></a>[F. One live report runner and one mirror launcher (structural, medium; after A and B)](history/execution-prompt-2026-11-07.md#f-one-live-report-runner-and-one-mirror-launcher-structural-medium-after-a-and-b)
- <a id="g-detector-ownership-and-evaluator-diagnostics-medium-after-a"></a>[G. Detector ownership and evaluator diagnostics (medium; after A)](history/execution-prompt-2026-11-07.md#g-detector-ownership-and-evaluator-diagnostics-medium-after-a)
- <a id="h-latency-statistics-for-wp12-small-to-medium-after-e3-because-both-change-pipelinestats"></a>[H. Latency statistics for WP12 (small to medium; after E3, because both change `PipelineStats`)](history/execution-prompt-2026-11-07.md#h-latency-statistics-for-wp12-small-to-medium-after-e3-because-both-change-pipelinestats)
- <a id="lanes-and-order"></a>[Lanes and order](history/execution-prompt-2026-11-07.md#lanes-and-order)
- <a id="rules-for-every-package"></a>[Rules for every package](history/execution-prompt-2026-11-07.md#rules-for-every-package)
- <a id="device-work-these-packages-unlock-for-the-project-manager"></a>[Device work these packages unlock (for the project manager)](history/execution-prompt-2026-11-07.md#device-work-these-packages-unlock-for-the-project-manager)

</details>
