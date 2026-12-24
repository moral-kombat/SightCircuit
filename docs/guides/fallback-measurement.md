<a id="measure-the-fallbacks-device-terms-with-the-calibration-marker"></a>

# Fallback measurement (retired)

**Cancelled and retired. It never ran on the headset, and only the offline check below still runs.**

The mirror route's second plan was to hide the panel, read the SteamVR mirror, and show the panel again.
The [fallback design](../reference/hud-fallback.md) needed four times from the headset first, and
`scripts/fallback_measure.py` was built to measure them on the calibration marker. The mirror route ended
on 16 November 2026, before any run, and the measurement was cancelled with it.

**Device run retired (2026-11-29).** `--measure-fallback` and its device flags are refused with exit 2,
`fallback_measure_device_run_retired`, before the command touches the manifest, the mirror or the bridge.
That is the owner's decision ([scope](../poc-scope.md#architecture-decisions-2026-11-07)): nothing is shown
in the headset outside the camera display's one-run record.

| Section of the report | What it would have measured |
| --- | --- |
| `hide_to_absence` | How long after a hide request the marker is still in the mirror |
| `hidden_event_delivery` | Whether SteamVR reports the panel as hidden, and how soon |
| `loopback_repeats` | How often the mirror repeats a frame, and how fast it really delivers |
| `show_to_visible` | How long after a show request the marker is back in the mirror |

The second question has an answer from later runs: SteamVR reported the panel hidden within about 10 ms
of a hide ([E110](../evidence/e110.md), [E112](../evidence/e112.md)). The other three were never measured.

<a id="before-the-device-run"></a>
<a id="reading-the-result"></a>

## Run the offline check

`--validate` runs the same hide and show cycles on the bridge's validation marker. It starts no VR, reads
no mirror and shows nothing. Use a cloud checkout, and change the path below if yours is elsewhere.

1. Build the bridge and write the checkpoint manifest, as on the
   [checkpoint page](hud-checkpoint.md#check-the-marker-with-nothing-shown).
2. Run the check:

   ```bash
   cd "$HOME/sightcircuit"
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --verify artifacts/hud-calibration/checkpoint-manifest.json &&
     .venv-replay/bin/python scripts/fallback_measure.py --validate --seconds 6 --cycles 2
   ```

3. Compare the report:

   | Field | Expected |
   | --- | --- |
   | `status`, `exit_code`, `cleanup_ok` | `"measured"`, `0`, `true` |
   | `hidden_event_delivery.events_missing` | The number of cycles: nothing is shown, so no event can come |
   | `hide_to_absence`, `loopback_repeats`, `show_to_visible` | `"measured": false` |
   | `visibility_requests_received` in the bridge's report | Twice the number of cycles |

`--seconds` and `--cycles` take 1 to 20; the defaults are 20 and 5. A cycle starts only while the marker
has 2.53 seconds left (`cycle_reserve_ns`). Cycles without room are counted in `cycles_not_started`, and
the run then ends `measurement_incomplete` with exit 1. A failed check ends it with exit 1 too, and `reason`
names the cause, for example `native_marker_bridge_not_built`. Ctrl-C ends it `cancelled` with exit 130.

The tests of this code:

```bash
cd "$HOME/sightcircuit"
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest \
  tests.test_fallback_measure tests.test_overlay_bridge tests.test_hud_marker_check \
  tests.test_visibility_cycle tests.test_checkpoint_manifest
```

<a id="approved-run"></a>
<a id="one-clock-one-host"></a>

## If the route ever comes back

Nobody plans this. These points would hold again:

- A device run needs its own approval by the owner. The retired command was `scripts/fallback_measure.py
  --measure-fallback --allow-mirror-observation --allow-calibration-output --device /dev/video99 --manifest
  artifacts/hud-calibration/checkpoint-manifest.json --seconds 20 --cycles 5`.
- The bridge must be rebuilt on the Frame first, and the manifest written after that. A bridge from before
  8 November 2026 ignores every request without a word, and the report then holds nothing but missing
  events.
- The bridge and the command must run in one session on the headset. Otherwise their times cannot be
  compared, and nothing reports it ([`timebase_id`](../reference/hud-session.md#timebase_id)).
- The wearer holds still, because the marker must be the only change in the mirror. Their own words about
  the marker, passthrough and tracking are recorded apart from the numbers.

The marker did appear in the mirror in two other trials ([E89](../evidence/e089.md),
[E90](../evidence/e090.md)). The old procedure in full, with every field of the report, is at
`git show 4508b5b:docs/guides/fallback-measurement.md`.
