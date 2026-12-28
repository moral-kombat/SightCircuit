# Contributing

Questions, small fixes and larger changes are welcome. Start with the
[documentation index](docs/README.md), [what works today](docs/status.md) and the
[architecture](docs/architecture.md).

## Development checks

You need no headset. Use the checkout you have; make a separate Git worktree only if somebody asks for
one. Install the [Linux prerequisites](docs/development.md#prerequisites), then:

```bash
bash scripts/setup.sh
.venv/bin/python scripts/smoke_check.py
```

The report must say `"status": "passed"`.

Before a pull request, run the [full list of checks](docs/development.md#run-the-development-checks).
A change to documentation only needs the
[documentation checks](docs/documentation-plan.md#verification-and-continuing-maintenance).

The tests use no camera and no SteamVR, so they say nothing about how something looks in the headset.
Say only what you ran.

## Changes and pull requests

- Keep input, detection and display separate. Replaying a file must keep working without a camera.
- Put reusable code into `sightcircuit/`; `scripts/` holds commands. A new input is a `FrameSource`, a
  new output a `Sink`, a new model a `Detector`.
- A new camera source keeps the timestamps, where they come from, the image layout and the
  calibration data.
- A new part comes with tests of its behavior.
- Keep three things apart, with links to sources: official interfaces, what others report, and what
  you measured.
- For a change on the headset, report the SteamOS and SteamVR versions, the camera, the frame format,
  what you checked and what is still open. Opening a camera device does not prove live capture.
- Never commit recordings, personal calibration, credentials, model files, or anything from `artifacts/`
  and `.cache/`. The pages that `generate_status.py` writes and the generated C++ headers do belong in the
  commit.
- Change a dependency in its `requirements-*.txt` file and
  [regenerate the lock](docs/development.md#change-a-pinned-package). Keep the checksum checks, and say
  where a sample file comes from.

In the pull request, say what changes for the user and which checks ran. Keep cloud results and headset
results apart. Link large files with their checksums instead of committing them. If the change belongs
to an item in [current work](docs/live-capture.md#open-items), update that item as it will read once
merged.

## Documentation maintenance

- Change the page that owns the subject, in the same pull request. The
  [ownership table and writing rules](docs/documentation-plan.md) say which page that is.
- Write what is true now and replace the old sentence. The story of how it came about belongs in the
  evidence record or in history.
- Keep file paths and heading addresses working. If a procedure moves, leave a link behind and move its
  test too, with every check it makes.
- Do not run anything on the headset just to check a document.

**A report from the headset came in?**

1. Ask for an evidence number in the pull request. The [coordinator](docs/glossary.md#people-and-sessions)
   gives it out. Do not pick the next free one yourself.
2. Add the [record](docs/evidence/README.md#maintaining-evidence) with date, platform, revision, steps, result and limits.
   Write "unknown" where something is unknown. Add its line to `docs/evidence/index.json`.
3. Update the affected rows, `current_account` and `status_summary` in `docs/status-data.json`.
4. Run `python3 scripts/generate_status.py`, and read the top of `docs/status.md`. Do not edit the
   generated text by hand.
5. Update what is written by hand, such as the README's first table
   ([the list](docs/evidence/README.md#maintaining-evidence), step 9).

## License

Contributions are under the repository's [MIT license](LICENSE). Dependencies, models and samples keep
their own licenses; see [THIRD_PARTY.md](THIRD_PARTY.md).
