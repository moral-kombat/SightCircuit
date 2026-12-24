<a id="documentation-plan-and-ownership"></a>

# How this documentation is kept

For everyone who changes a page: which page owns which fact, how to write, and what to run afterwards.

<a id="authoritative-homes"></a>

## Where each fact lives

Every fact has one home. Other pages give one sentence and a link.

| Fact | Home |
| --- | --- |
| What the project is, how far it is, where to start | [README](../README.md) |
| Which page to read; what a word or a code means | [Index](README.md), [glossary](glossary.md) |
| What works, and the evidence | [Status](status.md), generated from `status-data.json` |
| A result, whole, once | A record in [evidence](evidence/README.md), listed in `evidence/index.json` |
| What comes next, what is stopped, the acceptance rows | [Current work](live-capture.md) |
| What was learned about an item after its merge | [Completion notes](history/work-order-completions.md) |
| Scope and the owner's decisions | [Scope](poc-scope.md) |
| Setup, checks, how to contribute | [Development](development.md), [contributing](../CONTRIBUTING.md) |
| Work on the headset | [Device access](on-device.md) finds the guide. One guide owns each procedure: its commands, its output and how it ends |
| Design and contracts | [Architecture](architecture.md) and the pages in `reference/` |
| What may touch the camera SDK, and how | [Camera helper](reference/camera-helper.md), [building it](reference/camera-helper-build.md), [third-party notices](../THIRD_PARTY.md) |
| The guarded agent on the headset | [Agent design](agent-on-frame.md), [Frame sessions](guides/frame-sessions.md), [agent guard test](guides/agent-enforcement-test.md) |
| Starting a session | [Starting a work session](execution-prompt.md), `AGENTS.md`, `CLAUDE.md`. The last two hold the same text |
| The past | [History](history/README.md) |

- **Change the page with the part.** Whoever changes a component changes its page in the same pull request.
  The reviewer checks that short mentions elsewhere still agree.
- **A pull request writes its own item** in the work order as it will read once merged, with what is next.
- **Some changes also update `current_account` and `status_summary`** in `status-data.json`, in the same pull
  request: a new device report, a step reopened or stopped, a change of a gate. The generator refuses an account
  whose last outcome is not the newest device report, or whose open rows include one that is met. No check
  notices when the summary, the list at the top of the status page, is out of date.
- **The camera SDK's client library** is never committed, downloaded or passed on. Name it only in the build
  script and its tests, the three pages above, the [camera probe guide](guides/camera-probe.md), the
  [camera HUD guide](guides/camera-hud.md), the decision on the scope page and the README beside the SDK's
  headers.

<a id="content-rules"></a>
<a id="write-for-someone-new"></a>
<a id="keep-facts-in-their-proper-context"></a>

## How pages are written

- Say the thing first, the code after it: "the acceptance run (G10)". Explain a term at first use or link the
  glossary.
- Use short sentences, short sections, and links that say where they lead.
- A guide starts with what it is for, what must be ready, where it runs and what comes out. Then come the
  commands, how to read the output, what can go wrong, and how to stop. A restriction stands beside the
  command it limits.
- Keep four kinds of claim apart: built, checked in the cloud or CI, reported from the headset, and said by
  somebody else. A clean exit does not prove that the headset recovered. A review date is not a test date.
- Evidence and history are records. Never rewrite them. Keep measurements, failures, source links and
  "unknown" as they stand, and add later knowledge beside a record, not inside it.
- Options and field names match the code. A planned tool is not a command to run. Paused procedures stay out
  of the normal path.
- Never run anything on the headset to check a page.

## How pages stay short

Pages grow when each change adds a sentence that corrects the last one. So:

1. A page says what is true now.
2. When something changes, replace the sentence. Do not add a second one.
3. The story goes elsewhere: results to an evidence record, plans and reasons to `history/`, notes after a merge
   to the completion notes.
4. Leave out dates, quotes, pull request numbers and review rounds, unless the reader acts on them.
5. A decision takes one or two sentences: what, when, whose. A decision that is replaced moves to the list of
   superseded ones the same day.
6. A table cell has at most about 30 words.
7. A code that is new to the project gets its line in the glossary in the same pull request.
8. As a guide to length, without the commands: about 1,000 words for the README or an entry page, about 5,000
   for any other. Over that, cut or split. No check enforces this.
9. Before a large rewrite, keep the old page as `history/<page>-<date>.md`. Keep its words. Change only its
   links, so that they work from `history/`, and take out the generator's `BEGIN` and `END` marks. Put a notice
   at the top and list the page in the [history index](history/README.md).

<a id="move-content-without-breaking-readers"></a>
<a id="consolidation-checklist"></a>

## Moving and linking

- Keep every file path and every old section address. Put `<a id="old-address"></a>` above the new heading, or a
  line in the page's collapsed list of earlier sections.
- Link the page that owns the fact, not a forwarding line.
- `legacy-anchors.json` lists addresses that must stay. Never remove one to make a check pass.
- When a procedure moves, its test moves too and keeps every check it makes.
- Keep old GitHub links as they are. SightCircuit and the former Framejacker are two repositories.
  `history-rewrite-2026-11-07.txt` maps commit ids that were rewritten.

## Verification and continuing maintenance

Run these from the repository root after a change to the documentation:

```bash
python3 scripts/generate_status.py
python3 scripts/generate_status.py --check
python3 scripts/check_docs.py
python3 -m unittest discover -s tests -p 'test_generate_status.py'
python3 -m unittest discover -s tests -p 'test_check_docs.py'
git diff --check
```

- **Generated text.** The generator owns the whole status page and the marked blocks in the README, the
  architecture page and the evidence catalog. Edit `status-data.json` and `evidence/index.json`, never the
  output. Every capability belongs to exactly one group. The newest evidence number comes first; numbers follow
  the order of recording, not of the runs.
- **Links.** The checker sees local files and section addresses. It opens no web page and runs no command, so
  check a changed command against its program.
- **Tests read some pages.** After changing one of these, run its tests in the
  [full environment](development.md#run-the-development-checks), after its builds. With plain `python3` most of
  them skip and still say OK. For example:

  ```bash
  QT_QPA_PLATFORM=offscreen .venv-replay/bin/python scripts/run_tests_no_skips.py tests/test_camera_guide.py
  ```

| Page | Tests |
| --- | --- |
| `guides/camera-hud.md`, `guides/camera-hud-steps.md` | `test_camera_hud_command`, `test_app_window`, `test_display_window`, `test_paired_window`, `test_synthetic_picture`, `test_synthetic_targets` |
| `guides/camera-guide.md` | `test_camera_guide` |
| `guides/camera-recognize.md`, `guides/camera-probe.md` | `test_camera_recognize` |
| `guides/hud-checkpoint.md` | `test_checkpoint_manifest`, `test_hud_marker_observer` |
| `guides/fallback-measurement.md` | `test_fallback_measure` |
| `guides/frame-sessions.md` | `test_frame_agent` |
| `guides/agent-enforcement-test.md` | `test_agent_enforcement_check` |
| `on-device.md`, `reference/camera-helper-build.md` | `test_camera_hud_command` |
| `reference/hud-development.md` | `test_hud_validation`, `test_hud_candidate`, `test_hud_marker_observer` |
| `reference/hud-candidates.md`, `reference/pipeline.md` | `test_hud_candidate`, `test_hud_validation` |
| `reference/hud-observation.md` | `test_observer_scene` |
| `reference/box-panel.md` | `test_box_neon` |
| `reference/capture-provider.md` | `test_scripts_boundary` |
| `live-capture.md` | `test_gates`, `test_generate_status`, `test_workflows` |
| `templates/` | `test_camera_hud_command`, `test_hud_validation`, `test_latency_statistics` |
| `../third_party/arcturus-camera-sdk/README.md` | `test_arcturus_sdk_headers` |

- **CI.** A change only to pages on the documentation-only list runs the documentation checks alone. Any other
  page runs the full checks: the pages that tests read, and a few that are simply not on the list, such as
  `development.md`. The list stands in three workflow files and must be the same in all three. No test may read
  a page on it. `tests/test_workflows.py` enforces this.

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

- <a id="evidence-migration-wp7"></a>[Evidence migration](evidence/README.md)

</details>
