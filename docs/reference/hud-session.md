# HUD session identity

**Mirror route, ended on 16 November 2026. No command reads these session tokens any more; only tests and
synthetic runs use them.**

A session token is a short value that identifies one part of a run's situation. Five of them tied a mask
on the mirror picture to the situation it was made in: the clock, the running SteamVR, its build, the
tracking origin, and how often tracking had changed. If one differed, the mask no longer applied and the
run stopped.

Read this page if you work on `sightcircuit/sources/session.py`, or if you meet a reason such as
`hud_session_id_changed` in a test or an old report. When the mirror route's code is retired, this module is
[to stay](hud-fallback.md#what-is-retired-with-it).

- Nothing was ever read on the headset. The tests use a made-up `/proc` folder and hand-written events
  ([E78](../evidence/e078.md)).
- A token that cannot be observed stays unknown, with a named reason. Nothing puts a default in its place.
- Session tokens identify a run. They qualify nothing and open no gate.

<a id="session_id"></a>
<a id="runtime_id"></a>
<a id="tracking_origin"></a>
<a id="recenter_epoch"></a>

## The five tokens

| Session token | What it identifies | Where it comes from | Value |
| --- | --- | --- | --- |
| `timebase_id` | The clock of the frame times | Boot id, time namespace and clock offset of the program that reads the frames | `clock_monotonic:boot:<boot id>:timens:<inode>:offset:<s>:<ns>` |
| `session_id` | The running SteamVR server | Boot id, process id and start time of the one process named `vrserver` | `steamvr:boot:<boot id>:pid:<pid>:start:<ticks>` |
| `runtime_id` | That server's build | SHA-256 of the program it really runs, read through `/proc/<pid>/exe` | `steamvr:vrserver:sha256:<digest>` |
| `tracking_origin` | The origin of the headset's tracking | SteamVR's universe id and a digest of its zero poses | `openvr:universe:<id>:zero-pose:<32 hex>` |
| `recenter_epoch` | How often tracking changed since its first state was seen | A count of four SteamVR events | `0`, `1`, ... |

### `timebase_id`

**Times from two programs can be compared only if both run in the same time namespace, with the same clock
offset.** Otherwise the comparison is wrong, and nothing reports it. A run that compares such times should
say that both programs ran in one session on the headset.

- The offset is part of the value because Linux reuses namespace numbers. Two namespaces can share a
  number and still have clocks far apart.
- After the program changes the time namespace of its children, the token stays unknown:
  `host_time_namespace_for_children_differs`.
- The clock is `CLOCK_MONOTONIC`. It stands still while the system sleeps, so a sleep changes neither the
  token nor the time a mask has left.
- The files behind it need Linux 5.6 or later.

### What the tokens cannot show

- **`session_id`:** a new SteamVR session without a restart of `vrserver` goes unseen. Whether this code
  finds that process on the headset was never tried.
- **`runtime_id`:** it covers `vrserver` only, not the compositor or the drivers. Reading it needs the same
  user and a process that may be inspected, or `CAP_SYS_PTRACE`. Under an emulator it stays unknown
  (`runtime_executable_unexpected`). The program is hashed once, up to 256 MiB. An installed manifest is
  never used: its version once differed from the running one.
- **`tracking_origin` and `recenter_epoch`:** no program reports the events they need. On a real run both
  would stay unknown, with `tracking_state_not_observed`.

The four events are `chaperone_universe_changed`, `seated_zero_pose_reset`, `standing_zero_pose_reset` and
`chaperone_room_setup_committed`. A change counts only once its event has arrived, so a frame from just
before that still passes. A recentre between two runs would show only in `tracking_origin`.

A native reporter for these events was written and never merged. It is on the branch
`work/native-tracking-reporter-unintegrated`, and nobody is working on it.

<a id="session-tokens-for-the-mirror-source-2026-11-03"></a>

## Session tokens for the mirror source

`MirrorSource(session=MirrorSession(...))` reads the tokens and stamps every frame with them. The rules:

- **Read once before the source opens.** That fixes the set. A token unknown then stays unknown for the
  whole run, even if it could be read later. The owner decided this on 3 November 2026.
- **Read again for every frame.** A known token that can no longer be read becomes empty. It is never left
  out.
- **A change stops the run** with `source_or_session_changed`, and the failure stays. A mask names the
  token: `hud_<token>_changed` if it differs, `hud_<token>_undeclared` if it was never known.
- **Tracking tokens are checked at every step.** So a recentre also refuses the result of a frame that was
  read before it.
- **A broken tracking event is final.** A malformed event, or the end of the events, loses both tracking
  tokens for the rest of the run.
- **One source for each token, and one session for each source.** Anything else is refused:
  `session_token_providers_invalid`, `mirror_session_tokens_declared_twice`, `session_already_declared`.
- **In HUD mode the closed input gate comes first** (`hud_live_mirror_not_approved`). A refused run reads
  nothing from `/proc` for these tokens.

Why a token is unknown or was lost:

| About | Reasons |
| --- | --- |
| The clock | `host_boot_id_unreadable`, `host_boot_id_invalid`, `host_time_namespace_unreadable`, `host_time_namespace_invalid`, `host_time_namespace_for_children_differs`, `host_time_offsets_unreadable`, `host_time_offsets_invalid` |
| The SteamVR server | `runtime_process_not_found`, `runtime_process_ambiguous`, `runtime_process_unreadable`, `runtime_process_scan_limit`, `runtime_process_exited`, `runtime_process_changed` |
| Its program file | `runtime_executable_unreadable`, `runtime_executable_unexpected`, `runtime_executable_too_large` |
| Tracking | `tracking_state_not_observed`, `tracking_event_invalid`, `tracking_observer_ended` |
| Any token | `session_token_provider_missing`, `session_token_lost` |

A run's report has a `session_tokens` block. `declared` holds the values, `undeclared` the reasons, and
`first_change` the frame, token and reason of the first difference. There `token_changed` means that the
value was read and differs.

<a id="observed-session-tokens-for-the-candidate-2026-11-03"></a>

## Observed session tokens for the candidate

The marker observer could once record the tokens of its own run. **`--record-session-tokens` is refused
now**, with `hud_marker_observation_retired`, and no run on the headset ever used it. In tests,
`observe(..., session=...)` still takes a session.

Every observer report must still carry the `session_tokens` field, or it is invalid
(`invalid_observer_session_tokens`). If nothing was recorded, the field says why:

| Reason | Meaning |
| --- | --- |
| `session_tokens_not_requested` | No session was asked for. This is the usual value, and no fault |
| `session_tokens_not_reported` | The worker's report is missing or invalid. The report's `status` and `reason` say more |
| `session_tokens_not_declared` | The run stopped before the first reading, because the bridge was not built |
| `session_tokens_declaration_failed` | The first reading failed |
| `session_tokens_report_invalid` | The session's own report was broken |

A run that was given a session can be rejected for it:

| Reason | Meaning |
| --- | --- |
| `observer_session_tokens_declaration_failed` | The first reading failed |
| `observer_session_tokens_declaration_too_slow` | The first reading took more than 4 seconds. This stops the run before the capture or the marker opens |
| `observer_session_tokens_read_failed` | A later reading failed |
| `observer_session_tokens_report_invalid` | The run was clean, but the session's report was broken |

Turning a report into a [candidate record](hud-candidates.md#observer-report-to-candidate) takes the tokens
from the report only, never from the declared context:

| Refusal | Cause |
| --- | --- |
| `hud_observer_session_tokens_not_recorded` | The report holds no tokens |
| `hud_observer_session_token_unobserved` | A token is unknown. `session_token` names it, `session_token_reason` says why |
| `hud_observer_session_tokens_changed` | A token changed during the run. The same two fields say which and why |
| `hud_observer_session_frames_mismatch` | The tokens were not read once for each frame |
| `hud_observer_session_token_invalid` | A token has a value the record does not allow |
| `hud_observer_context_declares_session_tokens` | The declared context names a token |

So no report of a real run can become a candidate: the two tracking tokens are always unknown there.

The [full rules](../history/hud-qualification-2026-11-07.md#session-tokens-for-the-mirror-source-2026-11-03)
are kept in history.

## Tests

From the checkout, for the providers and the masks:

```bash
.venv-replay/bin/python -m unittest tests.test_mirror_session tests.test_capture_context \
  tests.test_hud_calibration tests.test_hud_mask
```

For the observer's reports and their conversion:

```bash
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest tests.test_hud_marker_observer \
  tests.test_hud_candidate tests.test_mirror_session
```
