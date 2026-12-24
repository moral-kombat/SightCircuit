# Project history

These pages show how the project got here: earlier decisions, reviews, plans and handoffs. They are kept
as they were written. **Do not follow their task lists, commands or approvals.** A date in a title says
when the text was written or archived.

For today, read [current work](../live-capture.md), the [scope](../poc-scope.md) and the
[status](../status.md). Test results are not here but in the [evidence records](../evidence/README.md).

## Before the documentation was simplified (December 24, 2026)

The living pages were rewritten to say only what is true now. Their long form, with the reasoning, the
quoted answers and the older plans, is kept word for word:

| Snapshot | What it preserves |
| --- | --- |
| [Current work and acceptance](live-capture-2026-12-24.md) | The running program, stable version 1, and every row of the work orders |
| [Scope](poc-scope-2026-12-24.md) | The full decision table, with each question as it was asked and the owner's words |
| [Camera HUD guide](camera-hud-guide-2026-12-24.md) | The procedure for every displayed step, with the account of each run |
| [Camera HUD reference](camera-hud-reference-2026-12-24.md) | How the display stage, the one-run record and the headset window came to be |
| [Status](status-2026-12-24.md) and [architecture](architecture-2026-12-24.md) | The long current account and the long capability rows |
| [Observing the marker in the mirror](hud-observation-2026-12-24.md) and the [fallback design](hud-fallback-2026-12-24.md) | How each limit was derived, with the measured tables. Both belong to the ended mirror route |

Every other page, as it was just before the rewrite, is in
[commit bb94470](https://github.com/moral-kombat/SightCircuit/tree/bb94470ef5aa5bd8565b623afb02e0ae206f7687),
or locally with `git show bb94470:<path>`.

## Reviews and investigations

| Topic | Short page | Full text |
| --- | --- | --- |
| The code's structure, October 2026 | [Summary](../design-review.md) | [Review and progress notes](2026-11-07-design-review.md) |
| The failed marker run and its cleanup | [Summary](../lifecycle-review.md) | [Investigation](2026-11-07-lifecycle-review.md) |
| Where to get live pictures: the mirror or a capture layer | [Summary](../capture-reference-review.md) | [Source analysis](2026-11-07-capture-reference-review.md) |
| Camera interfaces and what others found out | [Camera reference](../steam-frame-camera.md) | [Research](2026-11-07-camera-research.md) |
| The architecture decisions of 7 November 2026 | [Scope](../poc-scope.md#architecture-decisions-2026-11-07) | [Memo, three code reviews and their resolutions](2026-11-07-architecture-council.md) |
| The Arcturus camera SDK as the picture source | [SDK headers and terms](../../third_party/arcturus-camera-sdk/README.md) | [Review, design panel and owner decisions](2026-11-09-arcturus-sdk-input-review.md) |
| Architecture, tests and how developers work | None | [Assessment, 2 December 2026](2026-12-02-engineering-assessment.md), with measured CI times and seven improvements |

## Earlier plans and handoffs

| Page | What it preserves |
| --- | --- |
| [Work-order completion notes](work-order-completions.md) | What was learned about an item after its pull request was merged. This page still grows |
| [Capture plan, 7 November](live-capture-2026-11-07.md) | The October plan, the finished mirror milestones and the paused provider work |
| [Scope, 7 November](poc-scope-2026-11-07.md) | Earlier work packages, choices of upstream sources and owner decisions |
| [Handoffs for coding sessions](execution-prompt-2026-11-07.md) | Prompts of 31 October and of 1, 3 and 4 November, old branches and lessons |
| [Review of 6 November and handoff of 7 November](coder-handoff-2026-11-07.md) | Follow-ups, and the unfinished native tracking reporter |
| [Device handoffs](device-handoffs.md) | Earlier checklists for the headset |
| [Mirror procedures](mirror-procedures.md) | The step-by-step mirror tests, with what was seen |
| [Capture trials](capture-trials.md) | The paused capture-layer trials and their limits |
| [On-device agent proposal](agent-on-frame-2026-11-01.md) | The original phases, decisions and deployment plan |

<a id="earlier-documentation-and-technical-detail"></a>

## Earlier documentation

- [README of 31 October 2026](2026-10-31-readme.md), and [where its sections went](../project-history.md)
- [Architecture, 7 November 2026](architecture-2026-11-07.md)
- [HUD qualification, 7 November 2026](hud-qualification-2026-11-07.md), with the mask experiments
- [Map of old and new commit IDs](../history-rewrite-2026-11-07.txt) from the rewrite of the Git history
