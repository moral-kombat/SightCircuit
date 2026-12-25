# Work-order completion notes

What is learned about a work-order item only after its pull request merged:
a later CI or ARM64 result, or the outcome of a follow-up that needed no
code. Newest first, one line each, naming the item, the pull request and the
date. A note is written only when something worth keeping was learned after
the merge; a merge with nothing learned needs none.

These notes are bookkeeping, not assignments. The item's own row in
[current work and acceptance](../live-capture.md#current-work-order) is
written by its implementation pull request as it will read once merged, with
what is next for the item. An accepted decision is recorded in
[scope](../poc-scope.md); what it changes in a row, a procedure, a runnable
example or a gate is changed in the work order, under the full checks. This
page is on the documentation-only route, so a note here runs the
documentation checks only.

| Date | Item | Note |
| --- | --- | --- |
| 2026-12-25 | L41 | The reviews of #214 found one thing it leaves as it is: a camera window's part of `camera_hud --validate` (`window_l_d4`, `window_l_d5`, `window_live`) stays ok when its presence watcher had to be killed, because that part does not read the run's cleanup. Shown in the cloud with a stand-in that never leaves; the window's own report does say it (`cleanup.ok` false, `forced_kill` true). No item is open for it. |
| 2026-12-25 | L40 | Main's own Development checks run of #212's merge (`8374d02`) failed in one test of 2,858, the whole-path validation with `window_targets_failed`; the documentation checks and ARM64 passed, and the failed job's one re-run passed. A cause found in the code, in the validation's stand-in for the presence watcher, is fixed as item L41 with #214 ([the record](../reference/development-checks.md#the-validation-stand-ins-stop-handler-2026-12-25)); that the run failed in that way is not shown. Session 4's page names `8374d02`, so a validation on the Frame still uses the stand-in as it was and can fail in this rare way: the page stops there and asks the coordinator, who looks at which part failed before asking for a second one. |
| 2026-12-25 | L40 | The follow-up #213 is merged, after an independent look of its own: with `--one-colour`, or with each result drawn once, the app's first page says "all in cyan, sure or not"; a test of #212 that failed by chance in 1 to 10 of 100 runs has the bound that fits what it proves; rule 6 of a session names the second small reader, of the processor cores, and each reader runs only if that session's click names it; and the wording points of #212's checks are in. Nothing else that the app draws or does changed. |
| 2026-12-06 | L12 | The fourth review's document findings are corrected with #177: the camera HUD guide, its reference, the device report template and the template's test, reviewed independently at two heads and checked once more before the merge; nothing under `sightcircuit/`, `tools/` or `scripts/` changed. The sitting's step card, which the item asks for, exists as a draft, rehearsed on the fake runtime and independently reviewed in three rounds; it is kept on the branch `teardown-check-card`, is not sent, and waits for the owner's decisions, the camera provider and the camera checks. Left for the guide's next edit, none of them blocking a step: the reading's bound for L-D5 beside L-D4's in the turn-away paragraph, the sentence on attempts that did not complete once route step 6 is decided, and the owner's word beside `command.remedy`. |
| 2026-12-06 | L12; stable version 1, decision 11 | As merged with #176, row L12's fourth-review finding and decision 11 said that a turn-away leaves no `frame_expired` line. The independent review of #177 found that false: a result with nothing in it takes the tile down at once and, unless a result with an object in it comes first, the line follows at that tile's deadline, for a tile already hidden (six such lines in [E109](../evidence/e109.md)). Corrected in the work order with #179, before the question was put to the owner. |
| 2026-12-06 | L12 | The fourth review's test-only item (`RealWorkerGiveUpTests` proved nothing as written) is done in #178: the test waits until its child ignores SIGTERM, and fails 10 of 10 without that handler where the old one passed 10 of 10. |
