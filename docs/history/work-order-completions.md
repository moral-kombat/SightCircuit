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
| 2026-12-06 | L12 | The fourth review's document findings are corrected with #177: the camera HUD guide, its reference, the device report template and the template's test, reviewed independently at two heads and checked once more before the merge; nothing under `sightcircuit/`, `tools/` or `scripts/` changed. The sitting's step card, which the item asks for, exists as a draft, rehearsed on the fake runtime and independently reviewed in three rounds; it is kept on the branch `teardown-check-card`, is not sent, and waits for the owner's decisions, the camera provider and the camera checks. Left for the guide's next edit, none of them blocking a step: the reading's bound for L-D5 beside L-D4's in the turn-away paragraph, the sentence on attempts that did not complete once route step 6 is decided, and the owner's word beside `command.remedy`. |
| 2026-12-06 | L12; stable version 1, decision 11 | As merged with #176, row L12's fourth-review finding and decision 11 said that a turn-away leaves no `frame_expired` line. The independent review of #177 found that false: a result with nothing in it takes the tile down at once and, unless a result with an object in it comes first, the line follows at that tile's deadline, for a tile already hidden (six such lines in [E109](../evidence/e109.md)). Corrected in the work order with #179, before the question was put to the owner. |
| 2026-12-06 | L12 | The fourth review's test-only item (`RealWorkerGiveUpTests` proved nothing as written) is done in #178: the test waits until its child ignores SIGTERM, and fails 10 of 10 without that handler where the old one passed 10 of 10. |
