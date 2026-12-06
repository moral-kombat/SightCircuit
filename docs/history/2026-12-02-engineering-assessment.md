# SightCircuit engineering assessment

> Dated record. It preserves an engineering assessment of revision `4daa084`,
> cross-checked at `e4fd035`; its times, links and status describe that date.
> Nothing here is a device result, opens a gate or authorizes a device step.
> Items 1, 3, 4, 5 and 6 became
> [lane T of the work order](../live-capture.md#engineering-assessment-work-order-lane-t-adopted-2026-12-03),
> item 7 was done in #156 and item 2 goes into the evidence write-up; the work
> order holds their state. The teardown check it mentions ran on 2026-12-03
> ([E110](../evidence/e110.md)).

**2 December 2026 · Reviewed revision [`4daa084`][baseline] · Publication cross-check [`e4fd035`][publication]**

SightCircuit has drawn camera-derived boxes on a Steam Frame. The next engineering question is whether the panel can come down and leave SteamVR healthy. In the November 28 diagnostic, the wearer saw a box overlap the bottle above its actual position. The application exited successfully, then the compositor crashed at disconnect. The cause is unresolved. For developer feedback, the clearest opportunity is the replay job. The reviewed revision's x86 replay job took 37m50s, including two consecutive test runs in different environments. [Headset report E109][e109] · [x86 replay job][x86]

## From a camera frame to the wearer's view

| Boundary | What the tests or device demonstrated | What could still fail |
| --- | --- | --- |
| Left SDK camera → helper → Python | The helper supplies bounded, timestamped frames. The displayed path checks the one-run record and arms the presence watcher before starting the helper or bridge. In the recognition-only removal run, the helper ended 19.6 ms after SteamVR's standby signal, with zero more frames received. | SteamVR's signal came 7.8 s after the wearer's removal click, 5.1 s after the headset went idle. The displayed diagnostic ended on its time limit, leaving removal during display unproven. [Command and startup order][command] · [Removal run E106][e106] |
| Frame → detector → mapped box | The stage applies the selected region, rotation and alignment. The replay and public seed tests exercise conversion, inference and label mapping on repeatable inputs. E106 found the bottle in 11 of 13 one-second windows. | A label can be right while its box is misplaced. E109 used an estimated region and neutral alignment. One wearer at one distance tells us little about placement elsewhere or accuracy on other objects. [Stage implementation][stage] · [Seed evaluation][seed] · [E109][e109] |
| Mapped box → overlay bridge → SteamVR | Each update carries its observation time and expiry. The native bridge and fake runtime exercise presentation, hide and shutdown. The E109 report counted 95 presented frames with boxes and a 179.3 ms p95 from acquisition to the bridge's present-call return. | The wearer noticed lag. Physical display latency remains unmeasured. In E108, the real runtime still reported the overlay visible immediately after a successful hide. The synchronous fake had hidden it immediately. [Client protocol][protocol] · [Synthetic run E108][e108] · [E109][e109] |
| Shutdown → platform recovery | E108 ended with an application error and the compositor survived. E109 reported successful application cleanup and SteamVR restarted. The paired observations show why both outcomes matter. | The paced retirement fix has passed cloud checks. Its effect on the physical compositor still needs device evidence. [E108][e108] · [E109 crash timeline][crash] · [Teardown work item][teardown] |

E106, E108 and E109 are headset results reported by the Frame project manager; nothing in them was verified from the cloud.

**Architecture judgment.** Keep the head-fixed panel as the first acceptance target. The head-fixed panel gives the team a measurable first target with a stationary head. Its acceptance run asks the wearer to judge five bottle positions and requires coverage across a contiguous 60 seconds. Rotation compensation then adds capture-time head pose and tracking-space placement. Calibrated projection is conditional. Revisit it if measured placement error warrants camera calibration and stereo depth, and the owner settles permission to use calibration data. The stationary-head measurements give the team the evidence for that decision. The mirror input remains a diagnostic and the edge strip is a fallback. [Adopted design][levels] · [Acceptance rows][gates]

**Device status at publication.** The current work order records G7 (recognition-only removal and coverage) as accepted. G8 (camera/display coexistence), G9 (expiry and sustained display) and G10 (combined camera display) remain open. The owner reopened one 30-second synthetic teardown check, with the camera off. Other displayed steps and camera runs remain on hold. The work-order introduction now states this clearly. The README still says box work has yet to start, and the architecture guide's camera section still presents the mirror as the working live input, though its generated progress summary names the SDK camera. [Current work order][current] · [README][readme] · [Architecture guide][architecture]

## From a local change to acceptance

A contributor can exercise decoding, CPU inference and rendering with the local smoke command. The minimal replay environment adds a real two-track fragmented HEVC fixture. The full window environment exercises the detector, GUI and native bridge, including a fake OpenVR runtime. CI runs x86 checks on pull requests and also exercises ARM64 on main. A skip outside a job's required modules can be expected when dependencies differ. The useful question is whether each job fails when the capability it promises disappears. Device acceptance adds observations only the wearer and SteamVR can supply. [Development guide][dev] · [Decoder fixture][decoder] · [Required replay modules][workflow]

| Recorded run | Decoder-only step | Full-window test step | Replay job elapsed |
| --- | ---: | ---: | ---: |
| x86, reviewed revision | 6m48s | 30m08s | 37m50s |
| ARM64, reviewed revision | 6m47s | 30m40s | 38m18s |
| x86, publication revision | 6m17s | 29m47s | 36m48s |
| ARM64, publication revision | 6m53s | 31m22s | 39m06s |

These are elapsed times from successful Actions jobs. The totals include setup and other steps. PR #146 illustrates a different cost. For a work-order update of two additions and one deletion, the x86 workflow ran for 36m01s. These samples establish comparison points for later changes. [Reviewed x86][x86] · [Reviewed ARM64][arm] · [Publication x86][newx86] · [Publication ARM64][newarm] · [PR #146 diff][pr146] · [PR #146 checks][run146]

## Seven improvements, in priority order

Owner roles and effort are estimates. Small changes fit one component. Medium changes cross a component or CI boundary and need comparison with the existing behavior.

1. **Give contributors one current account of the system.** **Documentation maintainer · Medium.** Extend the existing status generator to project the reviewed capability data into the README and architecture overview. Include the active input, display layout and last device outcome. Link the work order for current approvals. **Verify** that both entry points identify the SDK camera and box panel, point to E109 and the open rows, and fail the generator check if either summary goes stale. [Conflicting architecture text][architecture] · [Existing generator][generator] · [Current work order][current]

2. **Report application cleanup and platform recovery separately.** **Runtime maintainer and Frame coordinator · Small.** Add two verdicts to the session summary, using the existing cleanup fields, timestamped SteamVR journal and wearer observations. Allow an unknown outcome when observations are missing. **Verify** by applying the summary to E108 and E109. It must show an application error with a surviving compositor for E108, and clean application shutdown with a compositor crash for E109. The updated operator guide already requests the journal timeline. [E108][e108] · [E109][crash] · [Operator guide][operator]

3. **Run the minimal decoder contract as a parallel CI job.** **CI and replay maintainers · Medium.** Inventory tests that exercise behavior unique to the minimal environment. Give those tests and the real HEVC track-selection fixture their own job using the existing no-skip runner. Retain full discovery in the annotated environment. **Verify** that both tracks decode at their distinct widths, that a missing PyAV dependency fails the minimal job, and that the inventory still runs. Compare PR elapsed time and total runner minutes separately because parallel jobs can duplicate setup. [Replay workflow][workflow] · [Decoder fixture][decoder] · [No-skip runner][runner]

4. **Test HUD report decisions without rerunning the scenario.** **HUD test maintainer · Medium.** Four subtests change a completed boxes report and rerun validation for each change. Extract the panel report decision and table-test those four inputs. Keep a full-path success case, one failure that verifies propagation to the command, and the real-time expiry and shutdown tests. **Verify** that all four invalid reports fail the panel verdict and the command still returns `camera_panel_path_failed` with exit code 1. Compare module times on the same runner class. [Four report cases][hudtests] · [Panel verdict][validate]

5. **Publish per-module timings on each budgeted CI run.** **CI maintainer · Small.** Pass the runner's existing `--durations` option and upload its JSON with the revision, architecture and job name, including when a completed suite exceeds budget. **Verify** that a reviewer can compare the slowest modules between two runs and see which grew before adjusting a ceiling. PR #152 already measured selected slow modules, and #153 tied several timing-sensitive tests to actual fixture events. Routine artifacts make that investigation cheaper to repeat. [Timing support][runner] · [Budget revision][pr152] · [Event-driven tests][pr153]

6. **Reduce work-order updates that trigger full CI.** **Coordinator and CI maintainer · Medium.** Put progress updates in the implementation PR when their status is already known. For genuinely post-merge bookkeeping, give the work order one stable link to the history index. Subsequent completion notes can then touch only history files and use the existing documentation-only route. Keep procedures, runnable examples and gate changes on full validation. **Verify** routing with an editorial example and a procedure example, then compare standalone status PR count and associated CI minutes over equal periods. [PR #146][pr146] · [Workflow routing][docsci]

7. **Syntax-check every Bash script individually.** **CI maintainer · Small.** The current step passes eight filenames to one `bash -n` invocation. Bash parses the first and treats the rest as arguments. Iterate over the tracked Bash scripts and make the same preflight available locally. **Verify** with two temporary fixtures, the first valid and the second malformed. The combined command returned 0 in this review. Checking the files individually returned 0 and 2. The corrected preflight must fail on the second file. [Current syntax check][shell]

**Suggested sequence.** Start timing collection and fix the shell preflight. In parallel, reconcile the entry-point documents and add the two session outcomes. Use the timing baseline for the decoder and HUD changes, measuring them separately. Evaluate work-order routing against its own PR sample so its savings can be attributed to fewer full runs.

[baseline]: https://github.com/moral-kombat/SightCircuit/commit/4daa08449671b1e3ea38583f3164702a88b85cea
[publication]: https://github.com/moral-kombat/SightCircuit/commit/e4fd0350e925eb68728e29eee39e17ea83ffe7c1
[e106]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/evidence/e106.md
[e108]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/evidence/e108.md#L27-L59
[e109]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/evidence/e109.md
[crash]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/evidence/e109.md#L53-L112
[command]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/sightcircuit/commands/camera_hud.py#L536-L568
[stage]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/sightcircuit/hud/camera_stage.py#L741-L796
[seed]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/reference/detector-evaluation.md#L158-L182
[protocol]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/reference/camera-hud.md#L17-L38
[teardown]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/live-capture.md#L144
[levels]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/live-capture.md#L281-L322
[gates]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/live-capture.md#L743-L746
[current]: https://github.com/moral-kombat/SightCircuit/blob/e4fd0350e925eb68728e29eee39e17ea83ffe7c1/docs/live-capture.md#L14-L29
[readme]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/README.md#L69-L104
[architecture]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/architecture.md#L90-L103
[dev]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/docs/development.md#L40-L54
[decoder]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/tests/test_replay_decode_check.py#L19-L69
[workflow]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/.github/workflows/check-jobs.yml#L196-L257
[x86]: https://github.com/moral-kombat/SightCircuit/actions/runs/46719280184/job/142899938043
[arm]: https://github.com/moral-kombat/SightCircuit/actions/runs/46719280024/job/142899936061
[newx86]: https://github.com/moral-kombat/SightCircuit/actions/runs/46989352961/job/143851756570
[newarm]: https://github.com/moral-kombat/SightCircuit/actions/runs/46989352824/job/143851756276
[pr146]: https://github.com/moral-kombat/SightCircuit/pull/146/files
[run146]: https://github.com/moral-kombat/SightCircuit/actions/runs/46679573836
[generator]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/sightcircuit/commands/generate_status.py
[operator]: https://github.com/moral-kombat/SightCircuit/blob/e4fd0350e925eb68728e29eee39e17ea83ffe7c1/docs/guides/camera-hud.md#L1501-L1519
[runner]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/scripts/run_tests_no_skips.py#L132-L185
[hudtests]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/tests/test_camera_hud_command.py#L967-L999
[validate]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/sightcircuit/commands/camera_hud.py#L892-L920
[pr152]: https://github.com/moral-kombat/SightCircuit/pull/152
[pr153]: https://github.com/moral-kombat/SightCircuit/pull/153
[docsci]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/.github/workflows/docs.yml#L1-L46
[shell]: https://github.com/moral-kombat/SightCircuit/blob/4daa08449671b1e3ea38583f3164702a88b85cea/.github/workflows/check-jobs.yml#L49-L50
