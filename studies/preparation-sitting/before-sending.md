# Preparation sitting card: before it is sent (for the coordinator; not part of the card)

Card: S/prep/preparation-sitting-card.md
(final version, 2026-12-06). Nothing below touches the headset or approves a run. The card goes out only after
the owner's answers that its parts depend on; each part can be issued alone, with the one coupling below.

## 1. Which parts, and the couplings to respect

- A part is in force only if the issuing message names it in `<PARTS_ISSUED>` and its owner decision is quoted.
- **With Part A, issue C or D only together with B** (head of the card; C's and D's "When" need the checks on the
  new build). B, C and D without A run on `357b45b` as built on 2026-12-03.
- **D with C**: D waits for your answer naming the region after C's rule line. Answer within 30 minutes of the
  Frame manager's message, or D lapses for the sitting ("How words and answers are given" item 5). Without C,
  `<REGION_D>` comes from the issuing message (default drafted `0.07,0.33,0.93,0.97`).
- **"Not today" in Part A** (your choice, written into the label): Part B does not run (it is for the new build);
  C and D run on `357b45b` if Part 0's platform values are unchanged. If you prefer "no other part runs", change
  that one label text and Part B's "When" parenthesis.
- **A platform change at Part 0** without Part A run to A10: no camera part on this card (the work order's offline
  checks first). Decide whether that is acceptable or whether a separate card for A5/A6 on `357b45b` is wanted.

## 2. The owner's answers each part depends on (ask by dialog in your session; quote word for word with times)

| Part | Answer needed | Goes into |
| --- | --- | --- |
| A | the acceptance sitting runs on a build with L28 (decision 9), and Part A in this sitting | `<OWNER_DECISION_A>` |
| B | the two camera checks on the new build, each once | `<OWNER_DECISION_B>` |
| C | the full-height positions run once, and the rule for the region (15/12/12, F at least 19, complete) as the card states it | `<OWNER_DECISION_C>` |
| D | the check at the monitor once, the page procedure (K) with the page, and one repeat nearer foreseen | `<OWNER_DECISION_D>` |
| all | what counts as the owner's word (the card is written for picked labels, typed equivalents counting the same) | `<OWNER_WORD_RULE>` |

Also, for D: how the page reaches the owner (`<PAGE_DELIVERY>`), and the screen the owner will use (a 24-inch or
27-inch screen cannot meet the distance rule; the owner may need a larger screen). For C: the owner should know
that F (frames placed per interval) must be at least 19 in centre, up and down; this tightens the rule given in the
plan ("15 of the 20 frames") and is your choice (literal-check S14): keep it, change it, or drop it before issue.

## 3. Placeholders to fill (the card's table, with where each value comes from)

Filled by you at issue:
- `<PARTS_ISSUED>`, `<PARTS_ISSUED_IN_WORDS>`; `<SITTING_MINUTES>` (sum of Dialog 0's durations for the parts in
  force: A 15-30, B 10, C 5, D 10 (+10 repeat), plus set-up dialogs); `<NEEDS_FOR_PARTS_ISSUED>` (the card's table
  gives the phrases).
- `<OWNER_DECISION_A>` to `<OWNER_DECISION_D>`, `<OWNER_WORD_RULE>`.
- `<COMMIT>` (full 40 hex) and `<COMMIT_SHORT>` (7): main with L28 merged, CI green on x86_64 and ARM64.
- `<BRIDGE_SOURCES_CHANGED>`: `git diff --stat 357b45b <COMMIT> -- tools/` (read-only, in the cloud). At ca02d42
  it is empty; L28 is in the bridge, so expected "yes, changed".
- `<CONTRACT_DIGEST>`: `grep kContractDigest tools/camera_export_protocol.hpp` at `<COMMIT>` (947f2ce1…083b at
  6589156, ca02d42 and 357b45b).
- `<TEST_COUNTS>`: the seven modules' counts at `<COMMIT>` (at ca02d42: 16, 31, 17, 99, 25, 33, 133).
- `<VALIDATE_SCHEMA>`: 9 at ca02d42.
- `<SCHEMA_COMMIT>`: `SCHEMA_VERSION` in `sightcircuit/camera/recognition_report.py` at `<COMMIT>` (5 at ca02d42).
  The card itself gives 4 for `357b45b`, and the Frame manager types SCHEMA from the build in place.
- `<CANARY_SUMMARY_SHA256>`: `a86adefb3328b0130307cb273a643bb7f883fc5a1355e82676963075e8638693` (the script is
  unchanged in this round; re-hash the exact copy you send).
- `<PAGE_SHA256>`: `sha256sum canary-monitor.html` of the page the owner receives (as of 20:23 today:
  `3ef54b4f3ae1dea3e17d298664189c98da8dd9222d6f18a39a07466d6df3ffa8`; the page may still change).
- `<PAGE_DELIVERY>`: words completing "the page `canary-monitor.html`, which … , saved there".
- `<CANARY_PROCEDURE_REF>`: the message or document with which the owner received procedure (K).
- `<REGION_D>`, `<REGION_D_IN_WORDS>`: only if C is not in force (issuing message); otherwise your answer after C.

Filled later by the Frame manager (allowed by the head): `<N>`, `<on / off>`, `<D2>`; and `<REGION_D>` /
`<REGION_D_IN_WORDS>` from your answer when C is in force.

Words, not placeholders: `DIR` (A4, the SDK directory of 2026-12-03), SCHEMA (Part B's paragraph), `SINCE` (the
journal line).

Check after filling: `grep -n '<[A-Z]' preparation-sitting-card.md` shows only the five allowed later, in the parts in
force.

## 4. Confirm before issue (facts the card relies on that may have moved)

- Part 0's expected values (boot `ca8b1f76`, SteamOS 20261201.6121205, SteamVR `r26931722+6968e2a5-1`, Mesa
  `27.0.0_devel+git4e819fca-2`, application 27155510, camera service 238694 / 12:25:09 / `f8011c83…`, vrserver 2273,
  vrcompositor 2394, counts IPE 5, colour 1/1, ownership 1, rest 0): name any change the Frame manager has reported
  since 13:30:43 on 2026-12-06 in the issuing message.
- The pinned 2026-12-03 checksums (helper `d92eebc8…37c7`, bridge `f0d4ee72…d39f`, watcher `ebacd7e9…2222`,
  manifest `62ca127f…8025`): from E110/E112; give the full values in the issuing message if the Frame manager needs
  more than the ends.
- The `--query-gpu` record of 2026-11-28 (6,297 bytes, `bf0afb95…7183`) is the Frame manager's own; A5 compares with
  it. If L28 changed the helper's sources (it should not), expect a difference and say so.
- The canary page's tests finished and the owner's set-up note (owner-note.md) agrees with the card's set-up items 1
  to 6 (it does as of 20:25 today: horses on the second "next").
- That the Frame manager still has `~/acceptance-sitting/positions_summary.py` (cfc9e732…bc47) and can receive
  `canary_check_summary.py` with the card.
- `taskset` and `nice` on the Frame (used by the Frame manager on 2026-12-03; read in its report of 2026-12-04).

## 5. Re-rehearse at the final commit (in the cloud, on a copy, before issue)

At `<COMMIT>` once L28 is merged, with the fake helper (as in final-report.md "what was run"):
1. A4's four builds and the checksum block (the bridge's checksum must change if L28 touched its sources).
2. A5 (describe, watcher describe, `--query-gpu` to file with byte count and SHA-256).
3. A6 with `nice -n 10 taskset -c 0,1`, all seven modules (and fill `<TEST_COUNTS>` from it).
4. A7 manifest write and verify (groups and status), A8 fetch, A9 validate (schema and the thirteen parts).
5. B2's report fields (schema, `prime_ms`, `capture.stream.ready.build.build_commit`).
6. One Part C window run with the release and the `pgrep -c -f -- '--export-frames'` line during the hold and the run;
   the summary at the new commit (positions_summary.py unchanged).
7. One Part D window run through each candidate region and `canary_check_summary.py` on its report (exit 0), with
   SCHEMA at the new commit; and the cases of final-report.md section 3 if the report format changed.
8. `git diff --stat ca02d42 <COMMIT> -- sightcircuit/camera/guide.py sightcircuit/commands/camera_guide.py
   sightcircuit/camera/contract.py sightcircuit/camera/confirmation.py tools/camera_helper.cpp` must be empty or
   checked: the quoted notices, window texts and the "Please read" lines must be the card's, word for word.
9. The probe guide's Phase B block at `<COMMIT>` (the card no longer links it; the Frame manager reads its own copy).
