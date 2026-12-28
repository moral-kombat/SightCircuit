"""The approval of one app run, written when the wearer presses Start on the launch screen (work-order item L45).

Until 2026-12-27 the Frame manager staged a one-run scope record for every
start, on the owner's click in its session. On that day the owner decided
that their press on Start in the app is the approval of the run it starts
(``docs/poc-scope.md``). Nothing else about a record changed: it is for one
run, of step LIVE, through one view, for one length, on this checkout and its
verified manifest, and it is spent by the run's own process (``runtime.scope``).

``record`` is called by the app's launch screen command alone
(``camera_hud --app``), and only for a press on Start: never as the app
opens, never ahead for a later run. It opens no gate.
"""
from datetime import datetime, timezone
import math
from pathlib import Path

from . import scope

STEP = "LIVE"  # The one step the app may approve for itself.
SPARE_MINUTES = 5  # A record outlives its run by this much, for the start and the clock rule.


def stamp(now=None):
    """The start's moment, UTC, as its files and its approval are named."""
    return (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")


def record(directory, *, named, seconds, manifest, layout, region, rotation, alignment):
    """Write the record of the run that Start was just pressed for; its path. ``named`` is the start's ``stamp``.
    Whatever a record is refused for is refused here too (``scope.ScopeError``), and then nothing is written."""
    path = Path(directory) / f"run-{named}-record.json"
    scope.write_record(path, step=STEP, approval=f"app-start-{named}", checkpoint_manifest=manifest,
                       valid_minutes=math.ceil(seconds / 60) + SPARE_MINUTES, max_seconds=seconds, hud_config=layout,
                       region=list(region), rotation=rotation, alignment=alignment, presence_watch=True)
    return path
