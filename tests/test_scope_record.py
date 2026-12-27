"""The one-run scope record (work-order items L10 and B5): what it permits, and everything it refuses.

Every case builds its own temporary git checkout with a checkpoint manifest
(the fixture of ``tests/test_checkpoint_manifest.py``) and points
``scope.ROOT`` at it; the repository's own files are only read. A record that
verifies here is a test fixture record: nothing in these tests is SteamVR, the
SDK, a display or a device, and no gate is open before, during or after.
"""
import ast
import contextlib
import dataclasses
import functools
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from types import SimpleNamespace
import unittest
from unittest import mock

from sightcircuit import gates, observed_frames
from sightcircuit.camera.presence import PresenceWatch
from sightcircuit.errors import SightCircuitError
from sightcircuit.hud.contract import BOX_PANEL_CONFIG, FIXED_LAYOUTS, HUD_CONFIG, config_digest
from sightcircuit.observed_frames import ObservedFrameClient
from sightcircuit.runtime import manifest, scope
from sightcircuit.sources import camera_helper
from sightcircuit.sources.camera_helper import CameraHelperSource
from tests import test_checkpoint_manifest as checkpoint

ROOT = Path(__file__).resolve().parents[1]
# The stage and the live runner need NumPy and OpenCV; the record, the writer and the output site do not.
NUMPY_CV2 = bool(importlib.util.find_spec("numpy") and importlib.util.find_spec("cv2"))
if NUMPY_CV2:
    from sightcircuit.hud import camera_stage
    from sightcircuit.runtime import live, synthetic
LIMITS = {"fps": 5, "max_seconds": 5, "max_frames": 8}
ALL_CLOSED = {"production_live_input_enabled": False, "production_camera_input_enabled": False,
              "mapping_qualified": False, "production_hud_enabled": False}
STRIP, PANEL = HUD_CONFIG, BOX_PANEL_CONFIG
VIEW_FIELDS = ("region", "rotation", "alignment", "presence_watch")
# What a record of schema 1 held (work-order item L10, #91): no view, and the strip as the only geometry.
V1_FIELDS = ("report_kind", "schema_version", "step", "runner", "source", "hud_config_id", "hud_config_sha256",
             "revision", "manifest_sha256", "run_id", "created_utc", "deadline_utc", "max_seconds", "approval",
             "statement")
NEUTRAL = {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}
ALIGNED = {"scale_x": 1.25, "scale_y": 0.8, "offset_x": 0.1, "offset_y": -0.2, "turn": 90}
WHOLE, CENTRE = [0.0, 0.0, 1.0, 1.0], [0.25, 0.25, 0.75, 0.75]  # The centre half is E103's region.


class ScopeCase(checkpoint.CheckoutCase):
    """A clean checkout with a verified manifest; ``scope.ROOT`` is that checkout for the test alone."""

    def setUp(self):
        super().setUp()
        self.install_binaries()
        self.write()  # The checkpoint manifest, at self.path.
        root = mock.patch.object(scope, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)
        self.records = 0

    def install_binaries(self):
        """The bridge, the helper and the watcher the manifest pins: here stand-in bytes that no test executes."""
        for binary in (self.bridge, self.helper, self.watcher):
            binary.chmod(0o755)

    def staged(self, step="L-D4", **options):
        """A record the writer made, as the Frame manager's tool would: ``(path, record)``."""
        self.records += 1
        path = self.out / f"record-{self.records}.json"
        options.setdefault("valid_minutes", 30)
        options.setdefault("hud_config", HUD_CONFIG)
        if scope.STEPS.get(step, (None,))[0] == scope.CAMERA_LEFT:
            options.setdefault("presence_watch", True)  # A camera step's record requires it; the writer has no default.
        record = scope.write_record(path, step=step, approval="owner-2026-11-16-a1",
                                    checkpoint_manifest=self.path, **options)
        return path, record

    def forged(self, base="L-D4", **changes):
        """A record with ``changes`` written by hand, as a mistake or an edit would leave it."""
        path, record = self.staged(base)
        record.update(changes)
        path.write_bytes(manifest.encode(record))
        return path

    def edited(self, step, staged=None, **changes):
        """A record staged with ``staged``'s options, then edited by hand: ``changes`` replace fields and a value
        of ``...`` removes one."""
        path, record = self.staged(step, **(staged or {}))
        record.update(changes)
        record = {name: value for name, value in record.items() if value is not ...}
        path.write_bytes(manifest.encode(record))
        return path

    def run_scope(self, path, *, source=scope.CAMERA_LEFT, seconds=20, runner="camera_hud", step=None, **options):
        """A run's request. Without ``step`` it names the record's own step when the record states a known one
        (so a case isolates the check it is about), else the first step of ``source``."""
        if step is None:
            try:
                step = json.loads(Path(path).read_text())["step"]
            except (OSError, ValueError, KeyError, TypeError):
                step = None
            if type(step) is not str or step not in scope.STEPS:
                step = {scope.SYNTHETIC: "L-D3"}.get(source, "L-D4") if type(source) is str else "L-D4"
        if source == scope.CAMERA_LEFT:
            options.setdefault("presence_watch", True)  # What every camera run asks: it holds the watch.
        return scope.RunScope(path, options.pop("checkpoint_manifest", self.path), runner=runner, step=step,
                              source=source, seconds=seconds, **options)

    @contextlib.contextmanager
    def launches(self, stop=None):
        """Every process started inside, except the verification's own read-only git queries: ``[(argv, ledger)]``.

        With ``stop`` the launch raises ``RuntimeError(stop)`` instead of starting anything.
        """
        real, seen = subprocess.Popen, []

        def launch(arguments, *more, **options):
            if arguments[0] == "git":
                return real(arguments, *more, **options)
            seen.append((list(map(str, arguments)), self.ledger()))
            if str(arguments[0]) == str(self.watcher) and getattr(self, "WATCHER_RUNS", False):
                return real(arguments, *more, **options)  # Recorded like any launch, and really started.
            raise RuntimeError(stop or "a process was launched")
        with mock.patch.object(subprocess, "Popen", side_effect=launch):
            yield seen

    def ledger(self):
        folder = self.root / scope.LEDGER
        return sorted(entry.name for entry in folder.iterdir()) if folder.is_dir() else []

    def assert_refused(self, run, reason, *, consumed=False):
        self.assertIs(run.permit(scope.HUD_OUTPUT), False)
        self.assertIs(run.permit(scope.CAMERA_INPUT), False)
        self.assertEqual((run.status, run.refusal, run.consumed), ("refused", reason, consumed))
        self.assertEqual(gates.claims(), ALL_CLOSED)


class WriterTests(ScopeCase):
    def test_a_record_names_the_step_the_run_and_what_is_on_disk(self):
        before = int(time.time())
        path, record = self.staged("L-D5", valid_minutes=45)
        self.assertEqual(json.loads(path.read_text()), record)
        self.assertEqual(path.read_bytes(), manifest.encode(record))
        self.assertEqual(set(record), set(scope.FIELDS))
        self.assertEqual((record["report_kind"], record["schema_version"], record["step"], record["runner"],
                          record["source"], record["hud_config_id"], record["max_seconds"], record["approval"]),
                         ("one_run_scope_record", 2, "L-D5", "camera_hud", "arcturus_camera_left",
                          "fixed-edge-hud-v1", 100, "owner-2026-11-16-a1"))
        # Schema 2: the layout by id and digest, and the view. A camera step's record always states its region
        # and rotation (here the whole frame, unturned); the strip takes no alignment.
        self.assertEqual((record["hud_config_sha256"], record["region"], record["rotation"], record["alignment"],
                          record["presence_watch"]), (config_digest(HUD_CONFIG), [0.0, 0.0, 1.0, 1.0], 0, None, True))
        self.assertEqual(record["revision"], self.git("rev-parse", "HEAD").strip())
        self.assertEqual(record["manifest_sha256"], scope._file_digest(self.path))
        self.assertRegex(record["run_id"], r"\A[0-9a-f]{32}\Z")
        created, deadline = scope._utc(record["created_utc"]), scope._utc(record["deadline_utc"])
        self.assertEqual(deadline - created, 45 * 60)
        self.assertLessEqual(before, created)
        self.assertIn("not a cryptographic one", record["statement"])
        self.assertIn("opens no gate", record["statement"])
        self.assertIsNone(scope.check_record(record))
        self.assertEqual(self.ledger(), [])  # Writing consumes nothing.
        self.assertNotEqual(self.staged("L-D5")[1]["run_id"], record["run_id"])

    def test_the_steps_sources_and_bounds_are_the_work_orders(self):
        self.assertEqual(scope.STEPS, {"L-D3": ("synthetic", 120), "L-D4": ("arcturus_camera_left", 40),
                                       "L-D5": ("arcturus_camera_left", 100), "B4": ("synthetic", 120),
                                       "L-D2": ("synthetic", 180),
                                       "LIVE": ("arcturus_camera_left", 1800)})  # Item L32: until Stop, 30 min.
        self.assertEqual(scope.USES, {"synthetic": ("hud_output",), "arcturus_camera_left": ("hud_output", "camera_input")})
        self.assertEqual((scope.RUNNER, scope.MAX_VALID_MINUTES), ("camera_hud", 240))
        self.assertEqual(self.staged("L-D3")[1]["source"], "synthetic")
        self.assertEqual(self.staged("L-D4", max_seconds=10)[1]["max_seconds"], 10)

    def test_the_writer_refuses_what_it_must_not_record(self):
        target = self.out / "refused.json"
        cases = (
            ("scope_step_unknown", dict(step="L-D1")),
            ("scope_step_unknown", dict(step="L-D6")),
            ("scope_approval_invalid", dict(approval="the owner said yes on the phone")),
            ("scope_approval_invalid", dict(approval="")),
            ("scope_approval_invalid", dict(approval=True)),
            ("scope_duration_over_bound", dict(step="L-D4", max_seconds=41)),  # 40 s since 2026-11-29.
            ("scope_duration_over_bound", dict(step="L-D5", max_seconds=101)),
            ("scope_duration_over_bound", dict(step="L-D3", max_seconds=0)),
            ("scope_duration_over_bound", dict(max_seconds=True)),
            ("scope_validity_invalid", dict(valid_minutes=0)),
            ("scope_validity_invalid", dict(valid_minutes=241)),
            ("scope_validity_invalid", dict(valid_minutes=30.0)),
            ("scope_record_path_invalid", dict(path=self.out / "record.txt")),
            ("scope_record_path_invalid", dict(path=self.path)),  # An existing file is never replaced.
            ("scope_record_path_invalid", dict(path=self.out / "missing" / "record.json")),
            ("scope_record_would_dirty_tree", dict(path=self.root / "record.json")),
            ("scope_manifest_not_verified", dict(checkpoint_manifest=self.out / "absent.json")),
        )
        for reason, changes in cases:
            options = {"path": target, "step": "L-D4", "approval": "owner-2026-11-16-a1", "hud_config": HUD_CONFIG,
                       "presence_watch": True, "checkpoint_manifest": self.path, "valid_minutes": 30, **changes}
            with self.subTest(reason=reason, changes=sorted(changes)):
                with self.assertRaises(scope.ScopeError) as caught:
                    scope.write_record(options.pop("path"), **options)
                self.assertEqual(caught.exception.reason, reason)
        self.assertFalse(target.exists())
        self.assertFalse((self.root / "record.json").exists())
        self.assertEqual(self.path.read_bytes(), manifest.encode(json.loads(self.path.read_text())))

    def test_the_writer_refuses_a_checkout_the_manifest_does_not_verify(self):
        (self.root / "README.md").write_text("Edited\n")  # A dirty tree.
        with self.assertRaises(scope.ScopeError) as caught:
            self.staged()
        self.assertEqual(caught.exception.reason, "scope_manifest_not_verified")
        self.git("checkout", "--", "README.md")
        self.helper.write_bytes(b"camera helper rebuilt")  # Not the helper the manifest pinned.
        with self.assertRaises(scope.ScopeError) as caught:
            self.staged()
        self.assertEqual(caught.exception.reason, "scope_manifest_not_verified")

    def test_the_staging_tool_writes_through_the_library_and_is_not_a_command(self):
        from sightcircuit.commands import COMMANDS
        import tomllib
        self.assertNotIn("stage_scope_record", COMMANDS)
        self.assertFalse((ROOT / "sightcircuit/commands/stage_scope_record.py").exists())
        entry_points = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["scripts"]
        self.assertFalse([name for name, target in entry_points.items() if "scope" in name or "scope" in target])
        self.assertIn("scripts/stage_scope_record.py", manifest.CAMERA_HUD_FILES)
        target = self.out / "tool.json"
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts/stage_scope_record.py"), "--step", "L-D3", "--approval", "a1",
             "--layout", HUD_CONFIG.layout_id,
             "--checkpoint-manifest", str(self.path), "--valid-minutes", "10", "--out", str(target)],
            capture_output=True, text=True, timeout=60)
        # The tool is bound to its own checkout (the repository under development), where this fixture's
        # manifest does not verify: nothing is written, and it says why.
        self.assertEqual((completed.returncode, target.exists()), (1, False), completed.stderr)
        self.assertIn("scope_manifest_not_verified", completed.stderr)
        from scripts import stage_scope_record
        with mock.patch("sys.stdout"):
            code = stage_scope_record.main(["--step", "L-D3", "--approval", "a1", "--checkpoint-manifest",
                                            str(self.path), "--valid-minutes", "10", "--out", str(target),
                                            "--layout", HUD_CONFIG.layout_id])
        self.assertEqual(code, 0)
        self.assertIsNone(scope.check_record(json.loads(target.read_text())))

    def test_the_staging_tool_names_the_layout_and_the_view_and_has_no_default_for_what_matters(self):
        from scripts import stage_scope_record
        import io

        def tool(*arguments):
            target = self.out / f"tool-{len(list(self.out.iterdir()))}.json"
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = stage_scope_record.main(["--approval", "a1", "--checkpoint-manifest", str(self.path),
                                                    "--valid-minutes", "10", "--out", str(target), *arguments])
                except SystemExit as error:  # The parser's own refusal.
                    code = error.code
            return code, json.loads(target.read_text()) if target.exists() else None, err.getvalue()

        # E103's view on the panel, as the next runs would be staged: the centre half turned a quarter turn.
        code, record, _ = tool("--step", "L-D5", "--layout", PANEL.layout_id, "--region", "0.25,0.25,0.75,0.75",
                               "--rotation", "90", "--alignment", "1,1,0,0,0", "--presence-watch", "required")
        self.assertEqual(code, 0)
        self.assertEqual((record["hud_config_id"], record["hud_config_sha256"], record["region"], record["rotation"],
                          record["alignment"], record["presence_watch"]),
                         (PANEL.layout_id, config_digest(PANEL), CENTRE, 90, NEUTRAL, True))
        self.assertIsNone(scope.check_record(record))
        code, record, _ = tool("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "required")
        self.assertEqual((code, record["region"], record["rotation"], record["alignment"], record["presence_watch"]),
                         (0, WHOLE, 0, None, True))
        code, record, _ = tool("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                               "--alignment", "1.25,0.8,0.1,-0.2,90")
        self.assertEqual((code, record["alignment"]), (0, ALIGNED))
        code, record, _ = tool("--step", "L-D3", "--layout", PANEL.layout_id)
        self.assertEqual((code, record["region"], record["rotation"], record["alignment"], record["presence_watch"]),
                         (0, None, None, None, False))
        refused = (
            (2, "--layout", ("--step", "L-D3")),  # No default layout.
            (2, "--layout", ("--step", "L-D3", "--layout", "head-fixed-box-panel-v2")),
            (2, "--layout", ("--step", "L-D3", "--layout", "validation-layout-v1")),
            (1, "scope_presence_watch_invalid", ("--step", "L-D4", "--layout", STRIP.layout_id)),  # Nor for the watch.
            # A camera step's record that does not require the watch is never written, for either layout (owner
            # decision of 2026-11-25): the option still has no default, and "none" is refused by name.
            (1, "scope_presence_watch_required", ("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "none")),
            (1, "scope_presence_watch_required", ("--step", "L-D5", "--layout", PANEL.layout_id, "--presence-watch", "none",
                                                  "--alignment", "1,1,0,0,0", "--region", "0.25,0.25,0.75,0.75")),
            (1, "scope_alignment_not_for_layout", ("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required")),
            (1, "scope_alignment_not_for_layout", ("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch",
                                                   "required", "--alignment", "1,1,0,0,0")),
            (1, "scope_alignment_invalid", ("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                                            "--alignment", "5,1,0,0,0")),
            (1, "scope_alignment_invalid", ("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                                            "--alignment", "1,1,0,0,45")),
            (2, "--alignment", ("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                                "--alignment", "1,1,0,0")),
            (2, "--alignment", ("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                                "--alignment", "1,1,0,0,90.5")),
            (2, "--alignment", ("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                                "--alignment", "neutral")),
            (1, "scope_region_invalid", ("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "required",
                                         "--region", "0.5,0.5,0.52,0.9")),
            (2, "--region", ("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "required", "--region", "0,0,1")),
            (2, "--rotation", ("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "required", "--rotation", "45")),
            (2, "--presence-watch", ("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "yes")),
            (1, "scope_region_not_for_source", ("--step", "L-D3", "--layout", STRIP.layout_id, "--rotation", "90")),
            (1, "scope_region_not_for_source", ("--step", "L-D3", "--layout", STRIP.layout_id, "--region", "0,0,1,1")),
            (1, "scope_alignment_not_for_layout", ("--step", "L-D3", "--layout", PANEL.layout_id, "--alignment", "1,1,0,0,0")),
            (1, "scope_presence_watch_not_for_source", ("--step", "L-D3", "--layout", STRIP.layout_id,
                                                        "--presence-watch", "required")),
        )
        for index, (expected, said, arguments) in enumerate(refused):
            with self.subTest(case=index, arguments=arguments):
                code, record, shown = tool(*arguments)
                self.assertEqual((code, record), (expected, None))
                self.assertIn(said, shown)
        # A number that is not finite, in any of the alignment's five places or the region's four: refused by
        # the option's name, as nan is, never a traceback (an infinite turn used to reach ``int``).
        for literal in ("inf", "-inf", "1e999", "-1e999", "nan", "Infinity"):
            for place in range(5):
                numbers = ["1", "1", "0", "0", "0"]
                numbers[place] = literal
                with self.subTest(alignment=place, literal=literal):
                    code, record, shown = tool("--step", "L-D4", "--layout", PANEL.layout_id, "--presence-watch", "required",
                                               f"--alignment={','.join(numbers)}")
                    self.assertEqual((code, record), (2, None))
                    self.assertIn("--alignment", shown)
                    self.assertNotIn("Traceback", shown)
            for place in range(4):
                numbers = ["0.25", "0.25", "0.75", "0.75"]
                numbers[place] = literal
                with self.subTest(region=place, literal=literal):
                    code, record, shown = tool("--step", "L-D4", "--layout", STRIP.layout_id, "--presence-watch", "required",
                                               f"--region={','.join(numbers)}")
                    self.assertEqual((code, record), (2, None))
                    self.assertIn("--region", shown)
                    self.assertNotIn("Traceback", shown)
        self.assertEqual(self.ledger(), [])

    def test_nothing_but_the_staging_tool_and_the_apps_start_calls_the_writer(self):
        """Since item L45 the wearer's press on Start in the app approves its one run (the owner's decision of
        2026-12-27): ``runtime/app_start.py`` writes that record, and the app's command alone uses it."""
        callers, starters = [], []
        for path in sorted([*(ROOT / "sightcircuit").rglob("*.py"), *(ROOT / "scripts").glob("*.py")]):
            nodes = list(ast.walk(ast.parse(path.read_text(), str(path))))
            names = {node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", None) for node in nodes}
            imported = {name for node in nodes if isinstance(node, (ast.Import, ast.ImportFrom))
                        for name in (getattr(node, "module", None) or "", *(alias.name for alias in node.names))}
            if "write_record" in names:
                callers.append(path.relative_to(ROOT).as_posix())
            if "app_start" in names or any(name.split(".")[-1] == "app_start" for name in imported):
                starters.append(path.relative_to(ROOT).as_posix())
        # The definition itself is in scope.py.
        self.assertEqual(callers, ["scripts/stage_scope_record.py", "sightcircuit/runtime/app_start.py"])
        self.assertEqual(starters, ["sightcircuit/commands/camera_hud.py"])

    def test_the_scope_reads_no_environment_and_no_terminal(self):
        for name in ("sightcircuit/runtime/scope.py", "sightcircuit/gates.py"):
            tree = ast.parse((ROOT / name).read_text())
            used = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
            used |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            with self.subTest(module=name):
                self.assertEqual(used & {"environ", "getenv", "environb", "input", "stdin", "argv", "isatty"}, set())


class GrantTests(ScopeCase):
    def test_a_start_in_the_last_seconds_a_record_allows_is_judged_by_one_rule_at_the_check_and_at_the_grant(self):
        """Review of item L32, B6. The clock rule ("the whole run ends before the deadline") is applied once, at the
        instant the check samples the clock, and the run's seconds count from that instant. Before, they counted
        from after the verification and the ledger write: with a verification of 2 s and 1 s of slack the check
        passed, the record was spent, and the granting ask was refused with no name."""
        path, record = self.staged("L-D4", valid_minutes=5)
        deadline = scope._utc(record["deadline_utc"])
        clock = {"wall": deadline - 21.0, "monotonic": 1000.0}  # A 20-second run with one second of slack.
        verify = manifest.verify_manifest

        def slow_verification(*arguments, **options):  # The verification takes two seconds of both clocks.
            clock["wall"] += 2.0
            clock["monotonic"] += 2.0
            return verify(*arguments, **options)
        run, holder = self.run_scope(path, seconds=20), object()
        with mock.patch.object(scope.time, "time", lambda: clock["wall"]), \
                mock.patch.object(scope.time, "monotonic", lambda: clock["monotonic"]), \
                mock.patch.object(scope.manifest, "verify_manifest", slow_verification):
            self.assertIsNone(run.check())
            clock.update(wall=deadline - 21.0, monotonic=1000.0)  # The same instant again, for the run itself.
            self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)  # The check said yes, and so does the grant.
            self.assertEqual((run.status, run.refusal, run.consumed), ("granted", None, True))
            self.assertAlmostEqual(run.remaining_seconds(), 18.0)  # Two of the run's twenty seconds are gone.
            self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
            # One second more of slack used up before the check, and the check itself refuses, the record unspent.
            late = self.run_scope(self.staged("L-D4", valid_minutes=5)[0], seconds=20)
            clock["wall"] = scope._utc(json.loads(Path(late.record_path).read_text())["deadline_utc"]) - 19.5
            self.assertEqual(late.check(), "scope_run_would_pass_deadline")
            self.assertIs(late.permit(scope.HUD_OUTPUT, holder), False)
            self.assertEqual((late.status, late.refusal, late.consumed), ("refused", "scope_run_would_pass_deadline",
                                                                          False))
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_a_granted_scope_whose_run_would_now_pass_the_deadline_is_refused_by_name(self):
        """What is left for the later ask to find: the wall clock stepped forward after the grant. The refusal has
        the clock rule's own name in the scope's report; the scope stays granted and its run id spent, and an ask
        with the clock back is judged afresh (``test_a_granted_scope_is_checked_again_each_time_its_holder_asks``)."""
        path, record = self.staged("L-D4", valid_minutes=5)
        run, holder = self.run_scope(path, seconds=20), object()
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        real = time.time
        with mock.patch.object(scope.time, "time", lambda: real() + 600):  # Ten minutes ahead: past the deadline.
            self.assertIs(run.permit(scope.HUD_OUTPUT, holder), False)
            self.assertEqual((run.status, run.refusal, run.consumed, run.report()["refusal"]),
                             ("granted", "scope_run_would_pass_deadline", True, "scope_run_would_pass_deadline"))
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)  # With the clock back the ask passes again,
        self.assertEqual((run.status, run.refusal), ("granted", None))  # and the name is gone with its cause.
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_the_staging_tool_refuses_a_record_that_is_not_valid_for_longer_than_its_run(self):
        from scripts import stage_scope_record
        import io

        def tool(*arguments):
            target = self.out / f"validity-{len(list(self.out.iterdir()))}.json"
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                code = stage_scope_record.main(["--approval", "a1", "--checkpoint-manifest", str(self.path), "--layout",
                                                HUD_CONFIG.layout_id, "--out", str(target), *arguments])
            return code, target.exists(), err.getvalue()
        live = ("--step", "LIVE", "--presence-watch", "required")
        # LIVE's own bound is 1800 s: a record valid for 30 minutes can never serve it, and 31 can.
        code, written, said = tool(*live, "--valid-minutes", "30")
        self.assertEqual((code, written), (1, False))
        self.assertIn("scope_validity_not_longer_than_run", said)
        self.assertIn("a record valid for 30 minutes cannot serve a run of 1800 seconds", said)
        self.assertEqual(tool(*live, "--valid-minutes", "31")[:2], (0, True))
        # With its own, lower bound the same validity serves; a bound equal to the validity does not.
        self.assertEqual(tool(*live, "--valid-minutes", "30", "--max-seconds", "600")[:2], (0, True))
        self.assertEqual(tool(*live, "--valid-minutes", "10", "--max-seconds", "600")[:2], (1, False))
        self.assertEqual(tool("--step", "L-D3", "--valid-minutes", "2")[:2], (1, False))  # 120 s against 120 s.
        self.assertEqual(tool("--step", "L-D3", "--valid-minutes", "3")[:2], (0, True))
        # A value outside the writer's own ranges keeps the writer's name for it, as before this rule: the rule
        # speaks only of values the writer would take.
        for arguments, name in ((("--valid-minutes", "0"), "scope_validity_invalid"),
                                (("--valid-minutes", "-5"), "scope_validity_invalid"),
                                (("--valid-minutes", "241"), "scope_validity_invalid"),
                                (("--valid-minutes", "60", "--max-seconds", "5000"), "scope_duration_over_bound"),
                                (("--valid-minutes", "60", "--max-seconds", "0"), "scope_duration_over_bound"),
                                (("--valid-minutes", "1", "--max-seconds", "1801"), "scope_duration_over_bound")):
            with self.subTest(arguments=arguments):
                code, written, said = tool(*live, *arguments)
                self.assertEqual((code, written), (1, False))
                self.assertIn(f"Scope record not written: {name}:", said)
                self.assertNotIn("scope_validity_not_longer_than_run", said)

    def test_a_verifying_record_permits_each_use_to_one_holder_and_spends_the_run_id(self):
        path, record = self.staged("L-D4")
        run = self.run_scope(path)
        client, stage, other = object(), object(), object()
        self.assertEqual((run.status, self.ledger(), run.remaining_seconds()), ("not_consulted", [], None))
        self.assertIs(run.permit(scope.HUD_OUTPUT, client), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        entry = json.loads((self.root / scope.LEDGER / f"{record['run_id']}.json").read_text())
        self.assertEqual((entry["run_id"], entry["step"], entry["process_id"]), (record["run_id"], "L-D4", os.getpid()))
        self.assertIs(run.permit(scope.CAMERA_INPUT, stage), True)
        # The holder may ask again (the start after the check); nobody else may, and nothing else is a use.
        self.assertIs(run.permit(scope.HUD_OUTPUT, client), True)
        self.assertIs(run.permit(scope.CAMERA_INPUT, stage), True)
        for use, holder in ((scope.HUD_OUTPUT, other), (scope.HUD_OUTPUT, stage), (scope.CAMERA_INPUT, client),
                            (scope.CAMERA_INPUT, None), ("anything", client), (None, client)):
            self.assertIs(run.permit(use, holder), False)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])  # Asking again consumed nothing.
        self.assertEqual(run.pins, {manifest.BRIDGE: scope._file_digest(self.bridge),
                                    manifest.CAMERA_HELPER: scope._file_digest(self.helper),
                                    manifest.PRESENCE_WATCHER: scope._file_digest(self.watcher)})
        self.assertLessEqual(run.remaining_seconds(), 20)
        report = run.report()
        self.assertEqual((report["status"], report["refusal"], report["consumed"], report["step"], report["run_id"],
                          report["approval"], report["requested_source"], report["requested_step"]),
                         ("granted", None, True, "L-D4", record["run_id"], "owner-2026-11-16-a1", "arcturus_camera_left",
                          "L-D4"))
        self.assertEqual(gates.claims(), ALL_CLOSED)  # A granted scope is not an open gate.
        self.assertEqual(self.git("status", "--porcelain"), "")  # The ledger is ignored: the tree stays clean.

    def test_the_synthetic_step_permits_output_and_never_camera_input(self):
        path, _ = self.staged("L-D3")
        run = self.run_scope(path, source=scope.SYNTHETIC, seconds=100)
        holder = object()
        self.assertIs(run.permit(scope.CAMERA_INPUT, holder), False)
        self.assertEqual(run.status, "granted")
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        self.assertIs(run.permit(scope.CAMERA_INPUT, holder), False)

    def test_a_granted_scope_is_checked_again_each_time_its_holder_asks(self):
        path, record = self.staged()
        deadline = scope._utc(record["deadline_utc"])
        run, holder = self.run_scope(path), object()
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        # The clock: an hour past the deadline, and a moment before it with the run's seconds still to go.
        for now in (deadline + 3600, deadline, deadline - 1):
            with mock.patch.object(scope.time, "time", return_value=now):
                self.assertIs(run.permit(scope.HUD_OUTPUT, holder), False)
                self.assertIs(run.permit(scope.CAMERA_INPUT, holder), False)
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        # The binary each use launches: rewritten after the grant, it is no longer what the manifest recorded.
        original = self.bridge.read_bytes()
        self.bridge.write_bytes(b"bridge rewritten after the check")
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), False)
        self.assertIs(run.permit(scope.CAMERA_INPUT, holder), True)  # The helper is untouched.
        self.bridge.write_bytes(original)
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        self.helper.write_bytes(b"helper rewritten after the check")
        self.assertIs(run.permit(scope.CAMERA_INPUT, holder), False)
        self.bridge.unlink()
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), False)
        self.assertEqual(len(self.ledger()), 1)

    def test_a_revoked_scope_permits_nothing_and_its_run_id_stays_spent(self):
        path, record = self.staged()
        run, holder = self.run_scope(path), object()
        self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        run.revoke()
        self.assertEqual((run.status, run.refusal, run.consumed), ("revoked", "scope_revoked", True))
        for use in (scope.HUD_OUTPUT, scope.CAMERA_INPUT):
            self.assertIs(run.permit(use, holder), False)
        self.assert_refused(self.run_scope(path), "scope_run_id_used")
        unused = self.run_scope(self.staged()[0])
        unused.revoke()  # Revoked before it was ever consulted: it never verifies and spends nothing.
        self.assertIs(unused.permit(scope.HUD_OUTPUT, holder), False)
        self.assertEqual((unused.status, unused.consumed, self.ledger()), ("revoked", False, [f"{record['run_id']}.json"]))


class RefusalTests(ScopeCase):
    def test_no_record(self):
        for path in (self.out / "absent.json", self.out, None, ""):
            with self.subTest(path=path):
                self.assert_refused(self.run_scope(path), "scope_record_missing")
        self.assertEqual(self.ledger(), [])

    def test_an_expired_record_and_a_run_that_would_pass_the_deadline(self):
        past = scope._stamp(int(time.time()) - 60)
        self.assert_refused(self.run_scope(self.forged(created_utc=scope._stamp(int(time.time()) - 600),
                                                       deadline_utc=past)), "scope_record_expired")
        soon = scope._stamp(int(time.time()) + 10)
        self.assert_refused(self.run_scope(self.forged(deadline_utc=soon), seconds=20), "scope_run_would_pass_deadline")
        path, record = self.staged()
        with mock.patch.object(scope.time, "time", return_value=scope._utc(record["deadline_utc"])):
            self.assert_refused(self.run_scope(path), "scope_record_expired")
        self.assertEqual(self.ledger(), [])

    def test_a_wrong_revision(self):
        self.assert_refused(self.run_scope(self.forged(revision="0" * 40)), "scope_revision_mismatch")
        path, _ = self.staged()
        (self.root / "README.md").write_text("Another commit\n")
        self.git("commit", "-q", "-am", "the checkout moved after staging")
        self.assert_refused(self.run_scope(path), "scope_revision_mismatch")
        self.assertEqual(self.ledger(), [])

    def test_a_wrong_manifest_digest_and_a_manifest_that_no_longer_verifies(self):
        self.assert_refused(self.run_scope(self.forged(manifest_sha256="0" * 64)), "scope_manifest_digest_mismatch")
        path, _ = self.staged()
        other = self.out / "other-manifest.json"
        other.write_bytes(self.path.read_bytes() + b"\n")
        self.assert_refused(self.run_scope(path, checkpoint_manifest=other), "scope_manifest_digest_mismatch")
        self.assert_refused(self.run_scope(path, checkpoint_manifest=self.out / "absent.json"),
                            "scope_manifest_digest_mismatch")
        for name, change in (("helper", lambda: self.helper.write_bytes(b"camera helper rebuilt")),
                             ("bridge", lambda: self.bridge.write_bytes(b"bridge rebuilt")),
                             ("model", lambda: self.asset.write_bytes(b"another model")),
                             ("dirty", lambda: (self.root / "untracked.txt").write_text("left behind\n"))):
            with self.subTest(changed=name):
                change()
                self.assert_refused(self.run_scope(path), "scope_manifest_not_verified")
        self.assertEqual(self.ledger(), [])

    def test_a_reused_run_id(self):
        path, record = self.staged()
        self.assertIs(self.run_scope(path).permit(scope.HUD_OUTPUT), True)
        again = self.run_scope(path)
        self.assert_refused(again, "scope_run_id_used")
        copy = self.out / "copy.json"
        copy.write_bytes(path.read_bytes())
        self.assert_refused(self.run_scope(copy), "scope_run_id_used")
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_two_scopes_racing_for_one_record_grant_once(self):
        path, _ = self.staged()
        runs = [self.run_scope(path) for _ in range(4)]
        answers = []
        threads = [threading.Thread(target=lambda run=run: answers.append(run.permit(scope.HUD_OUTPUT))) for run in runs]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(60)
        self.assertEqual(sorted(answers, key=bool), [False, False, False, True])
        self.assertEqual(len(self.ledger()), 1)

    def test_a_ledger_that_cannot_be_written_refuses(self):
        path, _ = self.staged()
        (self.root / "artifacts").mkdir(exist_ok=True)
        (self.root / scope.LEDGER).write_text("not a directory\n")
        self.assert_refused(self.run_scope(path), "scope_ledger_unavailable")

    def test_the_mirror_both_cameras_and_any_other_source(self):
        for source in ("steamvr_mirror", "mirror:observed", "arcturus_camera_both", "arcturus_camera_right",
                       "arcturus_camera", "replay", "", None, ["arcturus_camera_left"]):
            with self.subTest(recorded=source):
                self.assert_refused(self.run_scope(self.forged(source=source)), "scope_source_not_permitted")
            with self.subTest(requested=source):
                self.assert_refused(self.run_scope(self.staged()[0], source=source), "scope_source_not_permitted")
        self.assertEqual(self.ledger(), [])

    def test_a_record_for_another_step_or_another_steps_source(self):
        # The run names its step, and the record must be for that step: an L-D5 record (100 s) never serves an
        # L-D4-shaped run, though both read the left camera, nor an L-D4 record an L-D5 run.
        self.assert_refused(self.run_scope(self.staged("L-D5")[0], step="L-D4", seconds=30), "scope_step_mismatch")
        self.assert_refused(self.run_scope(self.staged("L-D4")[0], step="L-D5", seconds=30), "scope_step_mismatch")
        # The synthetic step's record never serves a camera run, nor a camera step's record the synthetic run.
        self.assert_refused(self.run_scope(self.staged("L-D3")[0], step="L-D4"), "scope_step_mismatch")
        self.assert_refused(self.run_scope(self.staged("L-D5")[0], step="L-D3", source=scope.SYNTHETIC),
                            "scope_step_mismatch")
        # A request whose step and source do not belong together is refused before any record is read.
        for step, source in (("L-D3", scope.CAMERA_LEFT), ("L-D4", scope.SYNTHETIC), ("L-D5", scope.SYNTHETIC)):
            with self.subTest(requested=step):
                run = self.run_scope(self.out / "never-read.json", step=step, source=source)
                self.assert_refused(run, "scope_step_source_mismatch")
        for step in ("L-D1", "L-D6", "", None, 4, ["L-D4"]):
            with self.subTest(requested=step):
                run = scope.RunScope(self.staged()[0], self.path, runner="camera_hud", step=step,
                                     source=scope.CAMERA_LEFT, seconds=20)
                self.assert_refused(run, "scope_step_unknown")
        # A record whose own step and source disagree is refused whatever the run asks for.
        for step, source in (("L-D3", scope.CAMERA_LEFT), ("L-D4", scope.SYNTHETIC), ("L-D5", scope.SYNTHETIC)):
            with self.subTest(recorded=step):
                run = self.run_scope(self.forged(step, source=source), step=step, source=scope.STEPS[step][0])
                self.assert_refused(run, "scope_step_source_mismatch")
        self.assert_refused(self.run_scope(self.forged(step="L-D1"), step="L-D4"), "scope_step_unknown")
        self.assertEqual(self.ledger(), [])

    def test_a_record_from_the_future_and_a_deadline_too_far_ahead(self):
        # Staged while the clock read 200 days ahead; the clock was then corrected.
        ahead = int(time.time()) + 200 * 86400
        path = self.forged(created_utc=scope._stamp(ahead), deadline_utc=scope._stamp(ahead + 1800))
        self.assert_refused(self.run_scope(path), "scope_record_from_the_future")
        with mock.patch.object(scope.time, "time", return_value=ahead + 10):  # Where it was staged, it verifies.
            self.assertIs(self.run_scope(path).permit(scope.HUD_OUTPUT, self), True)
        (self.root / scope.LEDGER).rename(self.out / "ledger-aside")
        now = int(time.time())
        within = self.forged(created_utc=scope._stamp(now + scope.CLOCK_TOLERANCE_SECONDS - 5),
                             deadline_utc=scope._stamp(now + 1800))
        self.assertIs(self.run_scope(within).permit(scope.HUD_OUTPUT, self), True)  # Inside the clock tolerance.
        beyond = self.forged(created_utc=scope._stamp(now + scope.CLOCK_TOLERANCE_SECONDS + 30),
                             deadline_utc=scope._stamp(now + 1800))
        self.assert_refused(self.run_scope(beyond), "scope_record_from_the_future")
        # A deadline further ahead than the longest validity: the clock went back after staging.
        path, record = self.staged(valid_minutes=scope.MAX_VALID_MINUTES)
        with mock.patch.object(scope.time, "time", return_value=scope._utc(record["created_utc"]) - 3600):
            self.assert_refused(self.run_scope(path), "scope_record_from_the_future")
        path = self.forged(created_utc=scope._stamp(now - 100), deadline_utc=scope._stamp(now - 100 + 240 * 60))
        with mock.patch.object(scope.time, "time", return_value=now - 100 - 30):
            self.assert_refused(self.run_scope(path), "scope_deadline_too_far")

    def test_a_manifest_without_the_camera_group_is_refused_for_every_step(self):
        self.helper.unlink()  # A machine without the SDK helper: the manifest is written without the group.
        self.path = self.out / "no-camera-manifest.json"
        result = self.write()
        self.assertEqual((result["problems"], result["groups"]), ([], sorted(manifest.BASE_GROUPS)))
        self.assertVerifies()
        for step in scope.STEPS:
            with self.subTest(step=step), self.assertRaises(scope.ScopeError) as caught:
                self.staged(step)
            self.assertEqual(caught.exception.reason, "scope_manifest_lacks_camera_group")
        # A record that names that manifest's digest all the same is refused at the check, for every step.
        self.helper.write_bytes(b"camera helper built on this machine")
        self.helper.chmod(0o755)
        self.assertVerifies()  # Still verified with the groups it carries, though the helper now exists.
        with_camera = self.out / "with-camera.json"
        self.run_command("--write", str(with_camera), "--camera-hud")
        digest = scope._file_digest(self.path)
        for step, (source, _) in scope.STEPS.items():
            self.path, original = with_camera, self.path
            forged = self.forged(step, manifest_sha256=digest)
            self.path = original
            with self.subTest(step=step):
                self.assert_refused(self.run_scope(forged, source=source), "scope_manifest_lacks_camera_group")
        self.assertEqual(self.ledger(), [])

    def test_another_geometry(self):
        self.assert_refused(self.run_scope(self.forged(hud_config_id="validation-layout-v1")), "scope_geometry_mismatch")
        self.assert_refused(self.run_scope(self.forged(hud_config_sha256="0" * 64)), "scope_geometry_mismatch")
        other = dataclasses.replace(HUD_CONFIG, width_px=HUD_CONFIG.width_px * 2)
        self.assert_refused(self.run_scope(self.staged()[0], hud_config=other), "scope_geometry_mismatch")
        self.assert_refused(self.run_scope(self.staged()[0], hud_config=None), "scope_geometry_mismatch")
        self.assertEqual(self.ledger(), [])

    def test_another_runner(self):
        for runner in ("mirror_recognize", "live_pipeline", "camera_recognize", "replay_window", "hud_marker_observer",
                       "", None, True):
            with self.subTest(requested=runner):
                self.assert_refused(self.run_scope(self.staged()[0], runner=runner), "scope_runner_not_permitted")
            with self.subTest(recorded=runner):
                self.assert_refused(self.run_scope(self.forged(runner=runner)), "scope_runner_not_permitted")
        self.assertEqual(self.ledger(), [])

    def test_a_duration_over_the_bound(self):
        for step, source, over in (("L-D3", scope.SYNTHETIC, 121), ("L-D4", scope.CAMERA_LEFT, 41),
                                   ("L-D5", scope.CAMERA_LEFT, 101)):
            with self.subTest(step=step):
                self.assert_refused(self.run_scope(self.forged(step, max_seconds=over), source=source, seconds=1),
                                    "scope_duration_over_bound")
        self.assert_refused(self.run_scope(self.staged("L-D4")[0], seconds=40.5), "scope_duration_over_record")
        self.assert_refused(self.run_scope(self.staged("L-D4", max_seconds=10)[0], seconds=11), "scope_duration_over_record")
        for seconds in (0, -1, float("inf"), float("nan"), True, "20", None):
            with self.subTest(seconds=seconds):
                self.assert_refused(self.run_scope(self.staged()[0], seconds=seconds), "scope_duration_invalid")
        self.assertEqual(self.ledger(), [])

    def test_a_live_record_bounds_its_run_within_the_steps_1800_seconds(self):
        """Step LIVE (item L32): the record's own ``max_seconds`` bounds a run below the step's 1800 s, so one build
        serves runs of 100 seconds, 10 minutes and 30 minutes, and every run keeps a finite bound."""
        from scripts import stage_scope_record
        target = self.out / "live-600.json"
        with mock.patch("sys.stdout"):  # Staged as the Frame manager stages it, with --max-seconds.
            code = stage_scope_record.main(["--step", "LIVE", "--approval", "a1", "--checkpoint-manifest",
                                            str(self.path), "--valid-minutes", "30", "--max-seconds", "600",
                                            "--layout", HUD_CONFIG.layout_id, "--presence-watch", "required",
                                            "--out", str(target)])
        record = json.loads(target.read_text())
        self.assertEqual((code, record["step"], record["source"], record["max_seconds"], record["presence_watch"]),
                         (0, "LIVE", "arcturus_camera_left", 600, True))
        self.assertIsNone(scope.check_record(record))
        self.assertIsNone(self.run_scope(target, seconds=600).check())
        self.assertIsNone(self.run_scope(target, seconds=100).check())
        self.assert_refused(self.run_scope(target, seconds=601), "scope_duration_over_record")
        # The step's own bound: 1800 s is accepted (the record must then be valid longer than the run), 1801 is not,
        # neither by the writer nor in a record edited by hand, nor as a run under the full record.
        full, record = self.staged("LIVE", valid_minutes=45)
        self.assertEqual(record["max_seconds"], 1800)  # The default is the step's bound, as for every step.
        self.assertIsNone(self.run_scope(full, seconds=1800).check())
        self.assert_refused(self.run_scope(full, seconds=1801), "scope_duration_over_record")
        with self.assertRaises(scope.ScopeError) as caught:
            self.staged("LIVE", max_seconds=1801)
        self.assertEqual(caught.exception.reason, "scope_duration_over_bound")
        self.assert_refused(self.run_scope(self.forged("LIVE", max_seconds=1801), seconds=1),
                            "scope_duration_over_bound")
        # A run that would pass the record's deadline is refused whatever its bound: 30 minutes under a 30-minute record.
        self.assert_refused(self.run_scope(self.staged("LIVE", valid_minutes=30)[0], seconds=1800),
                            "scope_run_would_pass_deadline")
        # LIVE is its own step: a record for L-D5 never runs it, and a LIVE record runs no other step.
        self.assert_refused(self.run_scope(self.staged("L-D5")[0], step="LIVE", seconds=20), "scope_step_mismatch")
        self.assert_refused(self.run_scope(self.staged("LIVE")[0], step="L-D5", seconds=20), "scope_step_mismatch")
        # The other camera steps keep their bounds.
        self.assertEqual((scope.STEPS["L-D4"][1], scope.STEPS["L-D5"][1]), (40, 100))
        self.assertEqual(self.ledger(), [])  # Nothing here consumed a record.

    def test_a_malformed_record(self):
        path, record = self.staged()
        cases = [{**record, "extra": True}, {name: value for name, value in record.items() if name != "approval"},
                 {**record, "approval": "free text is not a reference"}, {**record, "approval": 7},
                 {**record, "run_id": "A" * 32}, {**record, "run_id": "../" + "a" * 29},
                 {**record, "schema_version": "2"}, {**record, "schema_version": True},
                 {**record, "report_kind": "checkpoint_artifact_manifest"}, {**record, "statement": "approved"},
                 {**record, "max_seconds": 20.0}, {**record, "max_seconds": True}, {**record, "max_seconds": 0},
                 {**record, "deadline_utc": "tomorrow"}, {**record, "deadline_utc": 1 << 40},
                 {**record, "deadline_utc": record["created_utc"]},
                 {**record, "deadline_utc": scope._stamp(scope._utc(record["created_utc"]) + 241 * 60)},
                 {**record, "created_utc": None}, {**record, "revision": "main"}, {**record, "manifest_sha256": None},
                 [record], "yes", True, 1, None]
        for index, case in enumerate(cases):
            with self.subTest(case=index):
                path.write_text(json.dumps(case))
                self.assert_refused(self.run_scope(path), "scope_record_invalid")
        doubled = json.dumps(record)[:-1] + ', "max_seconds": 5, "step": "L-D4", "step": "L-D5"}'  # A key twice.
        for text in ("", "{", "true" * 2000, doubled, json.dumps(record)[:-1] + ', "approval": "a"}'):
            path.write_text(text)
            self.assert_refused(self.run_scope(path, step="L-D4"), "scope_record_invalid")
        self.assertEqual(self.ledger(), [])

    def test_an_error_inside_the_verification_is_a_refusal(self):
        path, _ = self.staged()
        with mock.patch.object(manifest, "verify_manifest", side_effect=RuntimeError("boom")):
            self.assert_refused(self.run_scope(path), "scope_verification_failed")
        self.assertEqual(self.ledger(), [])


class CheckWithoutConsumingTests(RefusalTests):
    """Review of #150, F1 and G1: ``RunScope.check`` runs every check ``_verify`` runs before ``_consume`` (the same code)
    and then looks at the ledger as ``_consume`` would find it, and gives the same refusal, writing and consuming
    nothing. Every case of ``RefusalTests`` runs again here, the check first: its answer is the refusal the permit then
    gives, by name (a spent run id and a ledger that is a file included), and the record and the ledger are byte for
    byte as they were, with nothing created."""

    def snapshot(self, run):
        ledger = Path(scope.ROOT) / scope.LEDGER
        entries = ({entry.name: entry.read_bytes() for entry in ledger.iterdir()} if ledger.is_dir()
                   else ledger.read_bytes() if ledger.exists() else None)
        try:
            record = Path(run.record_path).read_bytes()
        except (OSError, TypeError, ValueError):
            record = None
        return entries, record

    def assert_refused(self, run, reason, *, consumed=False):
        before = self.snapshot(run)
        self.assertEqual(run.check(), reason)
        self.assertEqual(run.check(), reason)  # Asked twice, the same.
        self.assertEqual((run.status, run.refusal, run.consumed), ("not_consulted", None, False))
        self.assertEqual(self.snapshot(run), before)
        super().assert_refused(run, reason, consumed=consumed)

    def test_a_check_on_a_fresh_checkout_creates_no_ledger_and_the_first_run_is_then_permitted(self):
        ledger = Path(scope.ROOT) / scope.LEDGER
        self.assertFalse(os.path.lexists(ledger))
        path, record = self.staged()
        run = self.run_scope(path)
        self.assertIsNone(run.check())
        self.assertFalse(os.path.lexists(ledger))  # Looked at, not made.
        self.assertIs(run.permit(scope.HUD_OUTPUT), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_the_ledgers_answers_by_looking(self):
        # The spent run id (an entry, or a dangling link where the entry would be) and a ledger the process may not
        # write to; what only a write can show is left to the permit.
        path, record = self.staged()
        ledger = Path(scope.ROOT) / scope.LEDGER
        ledger.mkdir(parents=True)
        (ledger / f"{record['run_id']}.json").symlink_to(ledger / "nowhere")
        self.assertEqual(self.run_scope(path).check(), "scope_run_id_used")
        (ledger / f"{record['run_id']}.json").unlink()
        self.assertIsNone(self.run_scope(path).check())
        with mock.patch.object(scope.os, "access", return_value=False):
            self.assertEqual(self.run_scope(path).check(), "scope_ledger_unavailable")
        ledger.rmdir()
        with mock.patch.object(scope.os, "access", return_value=False):  # The ancestor it would be made under.
            self.assertEqual(self.run_scope(path).check(), "scope_ledger_unavailable")
        self.assertFalse(os.path.lexists(ledger))

    def test_a_check_then_the_permit_consumes_exactly_once(self):
        path, record = self.staged()
        run = self.run_scope(path)
        self.assertIsNone(run.check())
        self.assertEqual((self.ledger(), run.status), ([], "not_consulted"))
        self.assertIs(run.permit(scope.HUD_OUTPUT, run), True)
        self.assertEqual((self.ledger(), run.consumed), ([f"{record['run_id']}.json"], True))

    def test_a_check_alone_leaves_the_record_to_the_run_that_asks(self):
        path, record = self.staged()
        for _ in range(3):
            self.assertIsNone(self.run_scope(path).check())
        self.assertEqual(self.ledger(), [])
        self.assertIs(self.run_scope(path).permit(scope.HUD_OUTPUT), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_a_check_never_grants_and_the_permit_verifies_in_full_after_it(self):
        # A passing check, then the checkout moves: the permit on the same scope verifies again and refuses.
        path, _ = self.staged()
        run = self.run_scope(path)
        self.assertIsNone(run.check())
        (self.root / "untracked.txt").write_text("left behind\n")
        self.assertIs(run.permit(scope.HUD_OUTPUT), False)
        self.assertEqual((run.refusal, run.consumed, self.ledger()), ("scope_manifest_not_verified", False, []))
        (self.root / "untracked.txt").unlink()
        # A refusing check, then the cause goes: the permit on the same scope verifies again and grants.
        path, record = self.staged()
        run = self.run_scope(path)
        (self.root / "untracked.txt").write_text("left behind\n")
        self.assertEqual(run.check(), "scope_manifest_not_verified")
        (self.root / "untracked.txt").unlink()
        self.assertIs(run.permit(scope.HUD_OUTPUT), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_check_and_verify_share_one_implementation(self):
        import inspect
        source = inspect.getsource(scope.RunScope)
        self.assertEqual(source.count("def _checks("), 1)
        self.assertIn("refusal = self._checks()", inspect.getsource(scope.RunScope._verify))
        self.assertIn("._checks()", inspect.getsource(scope.RunScope.check))
        self.assertNotIn("_consume(", inspect.getsource(scope.RunScope._checks))
        self.assertNotIn("_consume(", inspect.getsource(scope.RunScope.check))

class OutputSiteTests(ScopeCase):
    """The output site: only the literal True of a verifying record's scope permits, and before any launch."""

    def client(self, run=None, binary=None, **options):
        seconds = getattr(run, "seconds", None)
        options.setdefault("max_output_seconds", seconds if type(seconds) in (int, float) and seconds > 0 else 5)
        return ObservedFrameClient(binary or self.bridge, validation_only=False, scope=run, **options)

    def test_real_output_is_permitted_only_by_a_verifying_scope_and_the_id_is_spent_before_the_launch(self):
        path, record = self.staged("L-D3")
        client = self.client(self.run_scope(path, source=scope.SYNTHETIC, seconds=100))
        with self.launches("the test stops at the launch") as seen, \
                mock.patch.object(gates.Gate, "require", autospec=True, side_effect=gates.Gate.require) as required:
            client.check_start()
            with self.assertRaisesRegex(RuntimeError, "the test stops at the launch"):
                client.start()
        self.assertEqual(seen, [([str(self.bridge), "--fixed-hud"], [f"{record['run_id']}.json"])])
        self.assertEqual([(call.args[0], call.args[1]) for call in required.call_args_list],
                         [(gates.LIVE_HUD_OUTPUT, True)] * 2)
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "observed_frame_client_already_started"):
            client.start()  # One permitted start per client.
        self.assertEqual(seen, [])
        # The same scope on another client, and the same record in another scope: both refused, nothing launched.
        for other in (self.client(client.scope), self.client(self.run_scope(path, source=scope.SYNTHETIC, seconds=100))):
            with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                other.start()
            self.assertEqual(seen, [])
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def test_a_start_after_the_deadline_or_with_a_rewritten_bridge_is_refused_though_the_check_passed(self):
        for name in ("an hour past the deadline", "the bridge rewritten", "the scope withdrawn"):
            path, record = self.staged("L-D3")
            client = self.client(self.run_scope(path, source=scope.SYNTHETIC))
            original = self.bridge.read_bytes()
            with self.subTest(case=name), self.launches() as seen:
                client.check_start()  # Permitted, and the run id is spent.
                self.assertEqual(client.scope.status, "granted")
                if name == "an hour past the deadline":
                    clock = mock.patch.object(scope.time, "time", return_value=scope._utc(record["deadline_utc"]) + 3600)
                    with clock, self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                        client.start()
                elif name == "the bridge rewritten":
                    self.bridge.write_bytes(b"#!/bin/sh\nexit 0\n")
                    with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                        client.start()
                    self.bridge.write_bytes(original)
                else:
                    client.withdraw()  # What a refused or failed run does before its bridge started.
                    self.assertEqual(client.scope.status, "revoked")
                    for start in (client.check_start, client.start):
                        with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                            start()
                self.assertEqual((seen, client.process), ([], None))

    def test_the_duration_is_the_clients_own_bound_and_a_client_without_one_is_refused(self):
        path, _ = self.staged("L-D3")
        for bound in (None, 21, 20.5, 1e9):
            run = self.run_scope(path, source=scope.SYNTHETIC, seconds=20)
            client = ObservedFrameClient(self.bridge, validation_only=False, scope=run, max_output_seconds=bound)
            with self.subTest(bound=bound), self.launches() as seen:
                self.assertIs(observed_frames.output_preconditions(client), False)
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    client.start()
                self.assertEqual((seen, run.status, self.ledger()), ([], "not_consulted", []))  # Unspent.
        for bound in (0, -1, float("inf"), float("nan"), "20", True):
            with self.subTest(bound=bound), self.assertRaisesRegex(ValueError, "observed_frame_output_bound_invalid"):
                ObservedFrameClient(self.bridge, validation_only=False, max_output_seconds=bound)
        client = self.client(self.run_scope(path, source=scope.SYNTHETIC, seconds=20), max_output_seconds=20)
        self.assertIs(observed_frames.output_preconditions(client), True)
        # A prerequisite that does not answer the literal True refuses, with the record unspent.
        for answer in (False, None, 1, "yes"):
            client.prerequisites = (lambda answer=answer: answer,)
            self.assertIs(observed_frames.fixed_hud_output_permitted(client), False)
        client.prerequisites = (mock.Mock(side_effect=RuntimeError("boom")),)
        self.assertIs(observed_frames.fixed_hud_output_permitted(client), False)
        self.assertEqual((client.scope.status, self.ledger()), ("not_consulted", []))

    def test_the_mode_is_fixed_at_construction(self):
        path, _ = self.staged("L-D4")
        client = ObservedFrameClient(self.bridge, scope=self.run_scope(path), max_output_seconds=5)
        for mode in (False, True, None):
            with self.assertRaisesRegex(AttributeError, "observed_frame_client_mode_is_fixed"):
                client.validation_only = mode
        self.assertEqual((client.validation_only, client.bridge_mode()), (True, "--validate-stdin"))
        self.assertIs(observed_frames.output_preconditions(client), False)  # A validation client is never permitted.
        self.assertIs(observed_frames.fixed_hud_output_permitted(client), False)
        self.assertEqual(client.scope.status, "not_consulted")

    def test_real_output_refuses_a_bridge_the_manifest_does_not_pin(self):
        elsewhere = self.out / "sightcircuit-overlay-bridge"
        elsewhere.write_bytes(self.bridge.read_bytes())  # The same bytes at another path are still another binary.
        elsewhere.chmod(0o755)
        link = self.out / "link-to-the-pinned-bridge"
        link.symlink_to(self.bridge)
        path, record = self.staged("L-D3")
        for binary in (elsewhere, Path(sys.executable), self.helper):
            run = self.run_scope(path, source=scope.SYNTHETIC)
            client = self.client(run, binary=binary)
            with self.subTest(binary=binary.name), self.launches() as seen:
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    client.start()
                self.assertEqual((seen, run.status, self.ledger()), ([], "not_consulted", []))
        client = self.client(self.run_scope(path, source=scope.SYNTHETIC), binary=link)  # A link to it is it.
        with self.launches("stop") as seen, self.assertRaisesRegex(RuntimeError, "stop"):
            client.start()
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        self.assertIs(scope.pinned_binary(None, manifest.BRIDGE), False)
        self.assertIs(scope.pinned_binary(self.bridge, manifest.CAMERA_HELPER), False)

    def test_real_output_refuses_everything_that_is_not_a_verifying_scope(self):
        path, _ = self.staged("L-D3")
        granted = self.run_scope(path, source=scope.SYNTHETIC)

        class Agreeable(scope.RunScope):
            def permit(self, use, holder=None):
                return True
        truthy = mock.Mock()
        truthy.permit.return_value = True
        truthy.seconds = 20
        stand_ins = (None, True, 1, "yes", str(path), {"record": str(path)}, truthy,
                     SimpleNamespace(permit=lambda use, holder=None: True, seconds=20),
                     Agreeable(path, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC, seconds=20),
                     self.run_scope(self.out / "absent.json", source=scope.SYNTHETIC),
                     self.run_scope(path, step="L-D4", source=scope.CAMERA_LEFT))
        for stand_in in stand_ins:
            client = self.client(stand_in)
            with self.subTest(scope=type(stand_in).__name__), self.launches() as seen:
                self.assertIs(observed_frames.fixed_hud_output_permitted(client), False)
                for start in (client.check_start, client.start):
                    with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                        start()
                self.assertEqual(seen, [])
        self.assertIs(observed_frames.fixed_hud_output_permitted(SimpleNamespace(scope=granted)), False)  # Not a client.
        self.assertEqual((granted.status, self.ledger()), ("not_consulted", []))

    def test_the_output_gate_has_one_require_call_and_one_permission_function(self):
        self.assertEqual(require_calls("sightcircuit/observed_frames.py"), {"LIVE_HUD_OUTPUT": ["fixed_hud_output_permitted"]})
        self.assertEqual(users_of("fixed_hud_output_permitted("), ["sightcircuit/observed_frames.py"])
        self.assertEqual(users_of(".permit("), ["sightcircuit/hud/camera_stage.py", "sightcircuit/observed_frames.py"])
        self.assertEqual(users_of("RunScope("), ["sightcircuit/commands/camera_hud.py"])  # Only the command (L9).


@unittest.skipUnless(NUMPY_CV2, "The camera HUD stage needs NumPy and OpenCV")
class CameraSiteTests(ScopeCase):
    """The camera-input site and the stage's order: both checks, then the first launch.

    Every displayed camera run holds a presence watch (owner decision of 2026-11-25), and a stage runs only on
    a real one, armed with a running watcher. So the fixture's pinned watcher is here the scripted fake
    (``tests/fake_presence_watcher.py``, never SteamVR), and ``launches`` lets that one file start while it
    records it: a run that reaches the arming shows the watcher's launch, after the record was spent, and
    nothing else.
    """
    WATCHER_RUNS = True

    def install_binaries(self):
        from tests import fake_presence_watcher
        self.watcher.write_text(fake_presence_watcher.SHEBANG_INSTALL.format(
            python=sys.executable, root=str(Path(__file__).resolve().parents[1])))
        super().install_binaries()

    def setUp(self):
        super().setUp()
        scenario = mock.patch.dict(os.environ)
        scenario.start()
        self.addCleanup(scenario.stop)
        for name in ("FAKE_PRESENCE_SCENARIO", "FAKE_PRESENCE_PID_FILE"):
            os.environ.pop(name, None)

    def watch(self, binary=None, seconds=5):
        watch = PresenceWatch(binary or self.watcher, seconds, threading.Event())
        self.addCleanup(watch.close)
        return watch

    def assert_only_the_watcher_ran(self, seen, record):
        """The processes a run launched: the pinned helper's ``--describe`` (its contract digest, asked once its file
        digest matched the manifest's), then the pinned watcher, each with the record already in the ledger, in
        that order and nothing else."""
        spent = [f"{record['run_id']}.json"]
        self.assertEqual(seen, [([str(self.helper), "--describe"], spent),
                                ([str(self.watcher), "--watch", "--seconds", mock.ANY], spent)])

    def source(self, binary=None):
        return CameraHelperSource(binary or self.helper, LIMITS, confirmed=True)

    def client(self, run=None, binary=None, **options):
        seconds = getattr(run, "seconds", None)
        options.setdefault("max_output_seconds", seconds if type(seconds) in (int, float) and seconds > 0 else 5)
        return ObservedFrameClient(binary or self.bridge, validation_only=False, scope=run, **options)

    def stage(self, client, **options):
        options.setdefault("seconds", LIMITS["max_seconds"])
        # The stage holds a watch on the checkout's pinned watcher unless a test says otherwise (``watch=None``).
        options.setdefault("watch", self.watch(seconds=options["seconds"]))
        return camera_stage.CameraHudStage(self.source(), synthetic.FixtureDetector(), client, **options)

    def test_a_prime_that_fails_spends_no_record_and_launches_nothing(self):
        # The path's first-use payment (``prime``) comes before the record check: a prime that fails ends the run by
        # name with the record unspent, nothing in the ledger, nothing launched (not even the helper's describe or
        # the watcher) and a clean cleanup block. The same record then still permits.
        path, record = self.staged("L-D4")
        run = self.run_scope(path, seconds=5)
        stage = self.stage(self.client(run), seconds=5)
        with self.launches() as seen, mock.patch.object(stage, "prime", side_effect=RuntimeError("prime_broken")), \
                mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
            report = stage.run()
        self.assertEqual((report["status"], report["reason"]), ("error", "camera_path_prime_failed"))
        self.assertEqual((seen, self.ledger(), run.consumed), ([], [], False))
        self.assertEqual(report["cleanup"], {"source_ok": True, "bridge_ok": True, "sinks_ok": True, "ok": True})
        # The control spends the record: it was still there to spend.
        self.assertIs(observed_frames.fixed_hud_output_permitted(self.client(self.run_scope(path, seconds=5))), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_a_truthy_answer_that_is_not_true_is_refused_at_both_sites(self):
        path, _ = self.staged("L-D4")
        for answer in (1, "true", [True], mock.Mock(), object()):
            client = self.client(self.run_scope(path))
            stage = self.stage(client)
            with self.subTest(answer=repr(answer)[:20]), self.launches() as seen, \
                    mock.patch.object(camera_helper, "run_export") as exported:
                with mock.patch.object(observed_frames, "fixed_hud_output_permitted", return_value=answer), \
                        self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    client.check_start()
                with mock.patch.object(observed_frames, "fixed_hud_output_permitted", return_value=True), \
                        mock.patch.object(camera_stage, "camera_display_input_permitted", return_value=answer), \
                        self.assertRaisesRegex(ValueError, "^camera_display_input_not_approved$"):
                    stage.run()
                self.assertEqual(seen, [])
                exported.assert_not_called()
        self.assertEqual(self.ledger(), [])

    def test_a_valid_record_named_only_by_environment_variables_permits_nothing(self):
        # A record that would verify is on disk, the manifest and the ledger are where they belong, and every
        # variable a wrong implementation might read names them. The client carries no RunScope: nothing is
        # permitted, nothing is launched, and the record is still unspent afterwards.
        path, record = self.staged("L-D4")
        values = {}
        for prefix in ("SIGHTCIRCUIT", "SIGHTCIRCUIT_CAMERA_HUD", "CAMERA_HUD"):
            values.update({f"{prefix}_SCOPE_RECORD": str(path), f"{prefix}_SCOPE": str(path),
                           f"{prefix}_RECORD": str(path), f"{prefix}_MANIFEST": str(self.path),
                           f"{prefix}_CHECKPOINT_MANIFEST": str(self.path), f"{prefix}_RUN_ID": record["run_id"],
                           f"{prefix}_LEDGER": str(self.root / scope.LEDGER), f"{prefix}_STEP": "L-D4",
                           f"{prefix}_SOURCE": scope.CAMERA_LEFT, f"{prefix}_APPROVAL": record["approval"],
                           f"{prefix}_ALLOW_FIXED_HUD": "1", f"{prefix}_ALLOW_CAMERA_DISPLAY": "1",
                           f"{prefix}_DIAGNOSTIC_TIER": "1", f"{prefix}_GATES_OPEN": "1"})
        with mock.patch.dict(os.environ, values):
            client = self.client(env={**os.environ}, max_output_seconds=5)
            stage = self.stage(client)
            with self.launches() as seen, mock.patch.object(camera_helper, "run_export") as exported:
                self.assertIs(observed_frames.fixed_hud_output_permitted(client), False)
                self.assertIs(camera_stage.camera_display_input_permitted(stage), False)
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    stage.run()
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    client.start()
                self.assertEqual(seen, [])
                exported.assert_not_called()
            self.assertEqual(gates.claims(), ALL_CLOSED)
            self.assertEqual(self.ledger(), [])
            # The control: the same record, held as a RunScope by a client, does permit, with the variables set
            # or not. So the refusal above is the missing scope and nothing else, and the record was unspent.
            permitted = self.client(self.run_scope(path, seconds=5))
            self.assertIs(observed_frames.fixed_hud_output_permitted(permitted), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_the_scopes_duration_bounds_the_stage_and_the_helper(self):
        # The reviewer's case: an L-D4 record (40 s since 2026-11-29), a scope asked for 5 s, a helper allowed 100 s and 1000 frames,
        # a stage with no bound of its own. Refused at the preconditions, the record unspent, nothing launched.
        wide = {"fps": 10, "max_seconds": 100, "max_frames": 1000}
        cases = (("no stage bound, a wide helper", dict(seconds=None), wide),
                 ("a stage bound over the scope's", dict(seconds=6), LIMITS),
                 ("a helper bound over the scope's", dict(seconds=5), {"fps": 5, "max_seconds": 6, "max_frames": 8}),
                 ("more frames than the seconds hold", dict(seconds=5), {"fps": 5, "max_seconds": 5, "max_frames": 26}),
                 ("no stage bound", dict(seconds=None), LIMITS))
        path, record = self.staged("L-D4")
        for name, options, limits in cases:
            run = self.run_scope(path, seconds=5)
            client = self.client(run)
            stage = camera_stage.CameraHudStage(CameraHelperSource(self.helper, limits, confirmed=True),
                                                synthetic.FixtureDetector(), client,
                                                watch=self.watch(), **options)
            self.assertIs(camera_stage.stage_view_bound(run, stage), True)  # The bound is the one thing wrong.
            with self.subTest(case=name), self.launches() as seen, \
                    mock.patch.object(stage.source, "drive", side_effect=AssertionError("driven")), \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                self.assertIs(camera_stage.camera_display_input_preconditions(stage), False)
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    stage.run()
                self.assertEqual((seen, self.ledger(), run.consumed), ([], [], False))
                self.assertEqual(run.status, "revoked")  # The refused run gave its scope back.
        # Within the scope's seconds everywhere, the same record permits.
        run = self.run_scope(path, seconds=5)
        stage = self.stage(self.client(run), seconds=5)
        self.assertIs(camera_stage.camera_display_input_preconditions(stage), True)
        with mock.patch.object(stage.source, "drive", side_effect=RuntimeError("stop")), self.launches() as seen:
            stage.run()
        self.assert_only_the_watcher_ran(seen, record)  # The watch was armed; neither the bridge nor the helper ran.
        self.assertEqual((self.ledger(), run.consumed), ([f"{record['run_id']}.json"], True))
        self.assertEqual(run.status, "revoked")  # It failed before the bridge started: nothing can start later.
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
            stage.client.start()
        self.assertEqual(seen, [])

    def test_the_stage_serves_only_the_view_it_has_and_refuses_every_other_with_the_record_unspent(self):
        # A scope is granted for a request equal to its record; the camera site requires the request to be what
        # the stage runs. Each case below is a record that verifies for the scope's request and a stage that
        # differs from it in one thing: refused at the site's preconditions, the record unread and unspent.
        from sightcircuit.camera.region import Region
        from sightcircuit.hud.boxes import Alignment
        centre = Region(*CENTRE, rotation=90)
        e103 = {"region": CENTRE, "rotation": 90}
        cases = (
            ("the scope asks for a region, the stage has none", e103, {}, {}),
            ("the stage has a region, the scope asks for none", {}, {"region": centre}, {}),
            ("another region", e103, {"region": Region(0.2, 0.25, 0.75, 0.75, rotation=90)}, {}),
            ("another rotation", e103, {"region": Region(*CENTRE, rotation=270)}, {}),
            ("the scope asks for the presence watch, the stage holds none", {}, {"watch": None}, {}),
            ("the scope asks for the panel, the stage draws the strip",
             {"hud_config": PANEL, "alignment": dict(NEUTRAL)}, {}, {"layout": PANEL}),
            ("another alignment", {"hud_config": PANEL, "alignment": dict(ALIGNED)},
             {"config": PANEL, "alignment": Alignment()}, {"layout": PANEL}),
            ("the panel with another region", {"hud_config": PANEL, "alignment": dict(NEUTRAL), **e103},
             {"config": PANEL, "alignment": Alignment()}, {"layout": PANEL}),
        )
        for name, bound, built, client_options in cases:
            path, record = self.staged("L-D4", **bound)
            run = self.run_scope(path, seconds=5, **bound)
            client = self.client(run, **client_options)
            if client.layout is PANEL and "config" not in built:
                # The stage draws the strip and its client names the panel: no such stage can be built.
                with self.subTest(asked=name), self.assertRaisesRegex(ValueError, "camera_hud_layout_mismatch"):
                    self.stage(client, seconds=5)
                stage = self.stage(self.client(run), seconds=5)  # A strip stage on a strip client, the panel's scope.
                reason = "^fixed_hud_layout_not_approved$"
            else:
                stage = self.stage(client, seconds=5, **built)
                reason = "^fixed_hud_output_not_approved$"
            with self.subTest(asked=name), self.launches() as seen, \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                self.assertIs(camera_stage.stage_view_bound(run, stage), False)
                self.assertIs(camera_stage.camera_display_input_preconditions(stage), False)
                with self.assertRaisesRegex(ValueError, reason):
                    stage.run()
                self.assertEqual((seen, self.ledger(), run.consumed, run.status, run.record),
                                 ([], [], False, "revoked", None))
                # The record itself verifies for that request: asked without the stage, the scope grants.
                direct = self.run_scope(path, seconds=5, **bound)
                self.assertIs(direct.permit(scope.HUD_OUTPUT, self), True)
                # And a scope already granted for output is still refused camera input for an object that states
                # no view: such an object is taken to be the strip from the whole frame with no watch, which no
                # camera scope asks for, since every camera scope requires the watch.
                plain = SimpleNamespace(client=SimpleNamespace(scope=direct), source=self.source(), seconds=5)
                self.assertIs(camera_stage.camera_display_input_permitted(plain), False)
                (self.root / scope.LEDGER / f"{record['run_id']}.json").unlink()
        # What the stage runs, asked for exactly, is served: the strip from the whole frame (stated in full or
        # left out), the strip through E103's view, and the panel through it with its alignment.
        served = (({}, {}, {}), ({"region": WHOLE, "rotation": 0}, {}, {}), ({"region": tuple(WHOLE)}, {}, {}),
                  ({"rotation": 0}, {}, {}), (e103, {"region": centre}, {}),
                  ({"hud_config": PANEL, "alignment": dict(ALIGNED), **e103},
                   {"config": PANEL, "alignment": Alignment(**ALIGNED), "region": centre}, {"layout": PANEL}),
                  ({"hud_config": PANEL, "alignment": dict(NEUTRAL)}, {"config": PANEL, "alignment": Alignment()},
                   {"layout": PANEL}))
        for bound, built, client_options in served:
            run = self.run_scope(self.staged("L-D4", **bound)[0], seconds=5, **bound)
            stage = self.stage(self.client(run, **client_options), seconds=5, **built)
            with self.subTest(served=sorted(bound)):
                self.assertIs(camera_stage.stage_view_bound(run, stage), True)
                self.assertIs(camera_stage.camera_display_input_preconditions(stage), True)
        self.assertEqual(self.ledger(), [])
        # The layout is compared as the contract's own object: a stage whose layout became an equal copy, or the
        # other layout with the same view, after it was built is not what the scope's layout names.
        run = self.run_scope(self.staged("L-D4")[0], seconds=5)
        stage = self.stage(self.client(run), seconds=5)
        for swapped in (dataclasses.replace(STRIP), PANEL):
            with self.subTest(swapped=swapped.layout_id), mock.patch.object(stage, "_config", swapped):
                self.assertIs(camera_stage.stage_view_bound(run, stage), False)
                self.assertIs(camera_stage.camera_display_input_preconditions(stage), False)
        self.assertIs(camera_stage.stage_view_bound(run, stage), True)
        self.assertEqual(self.ledger(), [])
        # A stage is built for one of the contract's layouts, the one its client names, with an alignment exactly
        # where the layout takes one.
        strip_client, panel_client = self.client(None), self.client(None, layout=PANEL)
        for client, options, reason in (
                (strip_client, {"config": PANEL, "alignment": Alignment()}, "camera_hud_layout_mismatch"),
                (panel_client, {}, "camera_hud_layout_mismatch"),
                (panel_client, {"config": dataclasses.replace(PANEL), "alignment": Alignment()}, "camera_hud_config_not_fixed"),
                (strip_client, {"config": dataclasses.replace(STRIP)}, "camera_hud_config_not_fixed"),
                (panel_client, {"config": PANEL}, "camera_hud_alignment_invalid"),
                (panel_client, {"config": PANEL, "alignment": dict(NEUTRAL)}, "camera_hud_alignment_invalid"),
                (strip_client, {"alignment": Alignment()}, "camera_hud_alignment_invalid"),
                (strip_client, {"box_look": "neon"}, "camera_hud_box_look_invalid"),  # The strip has no boxes.
                (strip_client, {"region": CENTRE}, "camera_hud_region_invalid")):
            with self.subTest(options=sorted(options), reason=reason), self.assertRaisesRegex(ValueError, reason):
                self.stage(client, seconds=5, **options)

    def test_the_camera_site_reads_the_scope_once_and_compares_the_view_the_scope_verified(self):
        # A client that answers with another scope each time it is read: one asked for a view the stage does
        # not have (E103's region, with a record that binds it and is already granted for output), one asked
        # for the stage's own view on a strip record. Whatever the order, camera input is permitted only on
        # the scope whose view is the stage's, and that same scope is the one asked.
        region_bound = {"region": CENTRE, "rotation": 90}
        cropped = self.run_scope(self.staged("L-D4", **region_bound)[0], seconds=5, **region_bound)
        plain = self.run_scope(self.staged("L-D4")[0], seconds=5)
        holder = self.client(plain)
        for run in (cropped, plain):
            self.assertIs(run.permit(scope.HUD_OUTPUT, holder), True)
        # One stage (a use has one holder), which states the strip from the whole frame with the watch held.
        stage = SimpleNamespace(client=None, source=self.source(), seconds=5,
                                view=lambda: {**camera_stage.STAGE_VIEW, "presence_watch": True})
        for order in ((plain, cropped), (cropped, plain), (plain, cropped, plain), (cropped, plain, cropped),
                      (plain, plain, cropped), (cropped, cropped, plain)):
            reads = []

            class Turning:
                @property
                def scope(self):
                    reads.append(order[len(reads) % len(order)])
                    return reads[-1]
            stage.client = Turning()
            with self.subTest(order=[run is plain for run in order]):
                for _ in range(5):
                    before = len(reads)
                    answer = camera_stage.camera_display_input_permitted(stage)
                    self.assertEqual(len(reads), before + 1)  # One read for one answer.
                    self.assertIs(answer, reads[-1] is plain)
        self.assertEqual(cropped._holders.get(scope.CAMERA_INPUT), None)  # The cropped scope was never asked.
        # After the grant the view compared is the one the scope verified, not what its attributes say later.
        stage.client = SimpleNamespace(scope=plain)
        self.assertIs(camera_stage.camera_display_input_permitted(stage), True)
        with mock.patch.dict(plain.view, {"rotation": 90}):
            self.assertIs(camera_stage.camera_display_input_permitted(stage), False)
        with mock.patch.object(plain, "view", None):
            self.assertIs(camera_stage.camera_display_input_permitted(stage), False)
        self.assertIs(camera_stage.camera_display_input_permitted(stage), True)
        source = ast.parse((ROOT / "sightcircuit/hud/camera_stage.py").read_text())
        permitted = next(node for node in ast.walk(source) if isinstance(node, ast.FunctionDef)
                         and node.name == "camera_display_input_permitted")
        self.assertEqual(len([node for node in ast.walk(permitted) if isinstance(node, ast.Constant)
                              and node.value == "scope"]), 1)
        self.assertFalse([node for node in ast.walk(permitted) if isinstance(node, ast.Attribute) and node.attr == "scope"])

    def test_the_clients_own_bound_ends_real_output_whatever_its_caller_does(self):
        from tests import fake_vrclient
        from sightcircuit.overlay import DEFAULT_BRIDGE
        if not (DEFAULT_BRIDGE.is_file() and fake_vrclient.available()):
            self.skipTest("Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
        import shutil
        import tempfile
        shutil.copy2(DEFAULT_BRIDGE, self.bridge)  # The fixture's pinned bridge becomes a real one, then is re-pinned.
        self.path = self.out / "real-bridge-manifest.json"
        self.write()
        path, _ = self.staged("L-D3", max_seconds=2)
        with tempfile.TemporaryDirectory() as directory:
            env, log = fake_vrclient.runtime(Path(directory) / "vr")
            client = self.client(self.run_scope(path, source=scope.SYNTHETIC, seconds=2), env={**os.environ, **env})
            started = time.monotonic()
            client.start()
            rgba = bytes(HUD_CONFIG.width_px * HUD_CONFIG.height_px * 4)
            sent = 0
            while not client.done.wait(0.1) and time.monotonic() - started < 15:  # A caller that never stops.
                now = time.monotonic_ns()
                sent += client.submit_observed(sent + 1, now, now + 1_000_000_000, HUD_CONFIG.width_px,
                                               HUD_CONFIG.height_px, rgba)
            elapsed = time.monotonic() - started
            report = client.close()
            calls = [call["call"] for call in fake_vrclient.calls(log)]
        self.assertTrue(client.output_bound_reached)
        self.assertGreaterEqual(elapsed, 2.0)
        self.assertLess(elapsed, 4.0)
        self.assertGreater(sent, 5)
        self.assertEqual((report["output_bound_reached"], report["max_output_seconds"], report["cleanup_confirmed"],
                          report["native_report"]["mode"]), (True, 2, True, "--fixed-hud"))
        self.assertEqual(calls[-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
        self.assertIs(client.submit_observed(10_000, 1, 2, HUD_CONFIG.width_px, HUD_CONFIG.height_px, rgba), False)

    def test_a_wrong_watcher_is_refused_with_the_record_unspent_and_the_watch_compares_the_digest(self):
        # The watch a displayed camera run holds launches the checkout's own watcher, at the path the manifest
        # hashes: any other is refused at the camera site's preconditions with the record unspent.
        path, record = self.staged("L-D4")
        elsewhere = self.out / "sightcircuit-presence-watcher"
        elsewhere.write_bytes(self.watcher.read_bytes())  # The same bytes at another path are another binary.
        elsewhere.chmod(0o755)
        for binary in (elsewhere, Path(sys.executable), self.helper, self.out / "absent"):
            run = self.run_scope(path, seconds=5)
            stage = self.stage(self.client(run), seconds=5, watch=self.watch(binary))
            with self.subTest(watcher=binary.name), self.launches() as seen:
                self.assertIs(camera_stage.stage_view_bound(run, stage), True)  # The watcher is the one thing wrong.
                self.assertIs(camera_stage.camera_display_input_preconditions(stage), False)
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    stage.run()
                self.assertEqual((seen, self.ledger(), run.consumed), ([], [], False))
        # The watcher rewritten between the permission and its launch: the watch hashes it, launches nothing and
        # is not armed, and the run ends there by name with no bridge and no helper launched. The record was
        # consumed by the permission, as it is for a helper rewritten at that moment.
        run = self.run_scope(path, seconds=5)
        watch = PresenceWatch(self.watcher, 5, threading.Event())
        client = self.client(run)
        stage = self.stage(client, seconds=5, watch=watch)
        expected, start = scope._file_digest(self.watcher), watch.start

        def rewrite_then_start(abort=None):
            self.assertEqual(watch.expected_sha256, expected)
            self.watcher.write_bytes(b"#!/bin/sh\nexit 0\n")
            return start(abort)
        with mock.patch.object(watch, "start", side_effect=rewrite_then_start) as started, self.launches() as seen, \
                mock.patch.object(stage.source, "drive", side_effect=AssertionError("driven")), \
                mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
            report = stage.run()
        started.assert_called_once()
        self.assertEqual(seen, [])  # Neither the watcher, the helper nor the bridge was launched.
        self.assertEqual((report["status"], report["reason"]), ("error", "presence_watch_not_armed"))
        block = report["presence_watch"]
        self.assertEqual((block["requested"], block["armed"], block["refusal"], block["cleanup_ok"]),
                         (True, False, "watcher_not_pinned", True))
        self.assertEqual((client.process, stage.source.status), (None, "not_started"))
        self.assertEqual(report["cleanup"]["ok"], True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def test_a_wrong_helper_is_refused_with_the_record_unspent_and_the_launcher_compares_the_digest(self):
        path, record = self.staged("L-D4")
        elsewhere = self.out / "sightcircuit-camera-helper"
        elsewhere.write_bytes(self.helper.read_bytes())
        elsewhere.chmod(0o755)
        for binary in (elsewhere, Path(sys.executable), self.bridge, self.out / "absent"):
            run = self.run_scope(path, seconds=5)
            stage = camera_stage.CameraHudStage(self.source(binary), synthetic.FixtureDetector(), self.client(run),
                                                seconds=5, watch=self.watch())
            self.assertIs(camera_stage.stage_view_bound(run, stage), True)  # The helper is the one thing wrong.
            with self.subTest(helper=binary.name), self.launches() as seen:
                with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                    stage.run()
                self.assertEqual((seen, self.ledger(), run.consumed), ([], [], False))
        # One rule for both paths: ``~`` expands for the pinned check as it does for the helper's own path check.
        with mock.patch.dict(os.environ, {"HOME": str(self.root)}):
            relative = "~/" + manifest.CAMERA_HELPER
            self.assertIs(scope.pinned_binary(relative, manifest.CAMERA_HELPER), True)
            self.assertEqual(camera_helper.helper_path(relative), str(self.helper.resolve()))
        # The helper rewritten between the permission and the launch: the launcher hashes it and launches nothing.
        run = self.run_scope(path, seconds=5)
        stage = self.stage(self.client(run), seconds=5)
        expected = scope._file_digest(self.helper)

        def rewrite_then_export(pipeline, stop):
            self.assertEqual(stage.source.expected_sha256, expected)
            self.helper.write_bytes(b"#!/bin/sh\nexit 0\n")
            return camera_helper.run_export(stage.source.binary, LIMITS, (0,), on_frame=lambda frame: None,
                                            confirmed=True, expected_sha256=stage.source.expected_sha256)
        with mock.patch.object(stage.source, "drive", side_effect=rewrite_then_export) as driven, self.launches() as seen:
            stage.run()
        driven.assert_called_once()
        self.assert_only_the_watcher_ran(seen, record)  # The watch was armed; neither the helper nor the bridge ran.
        self.helper.write_bytes(b"camera helper built on this machine")
        report = camera_helper.run_export(self.helper, LIMITS, (0,), on_frame=lambda frame: None, confirmed=True,
                                          expected_sha256="0" * 64)
        self.assertEqual((report["status"], report["reason"], report["frames_read"]), ("error", "helper_digest_mismatch", 0))
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])

    def test_a_watcher_rewritten_while_the_helper_is_described_is_refused_and_not_launched(self):
        # The watch asks the helper's contract digest after comparing the watcher's and before launching it; what
        # is launched is hashed again, so a watcher replaced during the describe is refused and never run.
        path, record = self.staged("L-D4")
        run = self.run_scope(path, seconds=5)
        stage = self.stage(self.client(run), seconds=5)
        real = camera_helper.prefetch_contract_digest

        def describe_then_rewrite(*arguments, **options):
            answer = real(*arguments, **options)
            self.watcher.write_bytes(b"#!/bin/sh\nexit 0\n")
            return answer
        with mock.patch.object(camera_helper, "prefetch_contract_digest", side_effect=describe_then_rewrite), \
                mock.patch.object(stage.source, "drive", side_effect=AssertionError("driven")), self.launches() as seen:
            report = stage.run()
        self.assertEqual(seen, [([str(self.helper), "--describe"], [f"{record['run_id']}.json"])])
        self.assertEqual((report["status"], report["reason"], report["presence_watch"]["refusal"]),
                         ("error", "presence_watch_not_armed", "watcher_not_pinned"))

    def test_a_helper_rewritten_before_its_contract_digest_is_asked_is_never_executed(self):
        # The prefetch compares the helper's file digest with the manifest's before it executes anything: a helper
        # replaced just before it is not run, the watcher is, and the launcher then refuses the helper by its digest.
        path, record = self.staged("L-D4")
        run = self.run_scope(path, seconds=5)
        stage = self.stage(self.client(run), seconds=5)
        real = camera_helper.prefetch_contract_digest

        def rewrite_then_describe(*arguments, **options):
            self.helper.write_bytes(b"#!/bin/sh\nexit 0\n")
            return real(*arguments, **options)

        def export(pipeline, stop):
            return camera_helper.run_export(stage.source.binary, LIMITS, (0,), on_frame=lambda frame: None,
                                            confirmed=True, expected_sha256=stage.source.expected_sha256)
        with mock.patch.object(camera_helper, "prefetch_contract_digest", side_effect=rewrite_then_describe), \
                mock.patch.object(stage.source, "drive", side_effect=export) as driven, self.launches() as seen:
            stage.run()
        driven.assert_called_once()
        self.assertEqual(seen, [([str(self.watcher), "--watch", "--seconds", mock.ANY], [f"{record['run_id']}.json"])])

    def test_camera_input_to_the_display_needs_the_camera_record_the_left_camera_and_this_runner(self):
        path, record = self.staged("L-D4")
        client = self.client(self.run_scope(path))
        stage = self.stage(client)
        order = []

        def drive(pipeline, stop):
            order.append(("drive", self.ledger()))
            raise RuntimeError("the test stops before the helper")
        with mock.patch.object(stage.source, "drive", side_effect=drive), \
                mock.patch.object(camera_helper, "run_export") as exported, self.launches() as seen, \
                mock.patch.object(gates.Gate, "require", autospec=True, side_effect=gates.Gate.require) as required:
            report = stage.run()
        self.assertEqual([(call.args[0], call.args[1]) for call in required.call_args_list],
                         [(gates.LIVE_HUD_OUTPUT, True), (gates.LIVE_CAMERA_INPUT, True)])
        self.assertEqual(order, [("drive", [f"{record['run_id']}.json"])])  # Both checks, then the first launch.
        exported.assert_not_called()
        self.assert_only_the_watcher_ran(seen, record)  # After both checks and the record: the watch, then the drive.
        self.assertEqual((report["presence_watch"]["armed"], report["presence_watch"]["cleanup_ok"]), (True, True))
        self.assertEqual((report["status"], report["reason"]), ("error", "camera_hud_run_failed"))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        self.assertEqual(client.scope.status, "revoked")  # It failed before the bridge started.
        self.assertIs(camera_stage.camera_display_input_permitted(stage), False)

    def test_camera_input_is_refused_for_the_synthetic_record_other_sources_and_other_scopes(self):
        synthetic_path, _ = self.staged("L-D3")
        # The synthetic step's record on a camera stage: refused before anything is consumed, by the output site,
        # which asks the camera site's preconditions first. Nothing is launched and the record is unspent.
        run = self.run_scope(synthetic_path, source=scope.SYNTHETIC)
        client = self.client(run)
        stage = self.stage(client)
        with mock.patch.object(camera_helper, "run_export") as exported, self.launches() as seen, \
                mock.patch.object(gates.Gate, "require", autospec=True, side_effect=gates.Gate.require) as required:
            with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                stage.run()
        self.assertEqual([(call.args[0], call.args[1]) for call in required.call_args_list],
                         [(gates.LIVE_HUD_OUTPUT, False)])
        exported.assert_not_called()
        self.assertEqual((seen, self.ledger(), run.consumed), ([], [], False))
        self.assertEqual((stage.status, stage.source.status, client.process), ("not_run", "not_started", None))
        # The camera site alone, asked directly with a granted synthetic scope, refuses too.
        granted = self.run_scope(synthetic_path, source=scope.SYNTHETIC)
        self.assertIs(granted.permit(scope.HUD_OUTPUT, client), True)
        self.assertIs(camera_stage.camera_display_input_permitted(
            SimpleNamespace(client=SimpleNamespace(scope=granted), source=self.source(), seconds=5)), False)
        # A granted camera scope still refuses a source that is not the left camera's helper source. (The object
        # asked states the strip's view with the watch held, so that the source is the one thing wrong.)
        def watched():
            return {**camera_stage.STAGE_VIEW, "presence_watch": True}
        for label, make in (("both", lambda source: setattr(source, "source_id", "arcturus_camera:0+1")),
                            ("right", lambda source: setattr(source, "source_id", "arcturus_camera:1")),
                            ("mirror", lambda source: setattr(source, "source_id", "mirror:observed"))):
            run = self.run_scope(self.staged("L-D4")[0])
            self.assertIs(run.permit(scope.HUD_OUTPUT, client), True)
            source = self.source()
            make(source)
            stand_in = SimpleNamespace(client=SimpleNamespace(scope=run), source=source, seconds=5, view=watched)
            with self.subTest(source=label):
                self.assertIs(camera_stage.camera_display_input_permitted(stand_in), False)
                stand_in.source = self.source()
                self.assertIs(camera_stage.camera_display_input_permitted(stand_in), True)  # The site refused first.
        run = self.run_scope(self.staged("L-D4")[0])
        self.assertIs(run.permit(scope.HUD_OUTPUT, client), True)
        declared = synthetic.SyntheticSource()
        declared.source_id = self.source().source_id
        for source in (declared, SimpleNamespace(source_id=self.source().source_id, kind="synthetic"), None):
            self.assertIs(camera_stage.camera_display_input_permitted(
                SimpleNamespace(client=SimpleNamespace(scope=run), source=source, seconds=5, view=watched)), False)
        # An object that states no view is taken to hold no watch, which no camera scope asks for: refused too.
        self.assertIs(camera_stage.camera_display_input_permitted(
            SimpleNamespace(client=SimpleNamespace(scope=run), source=self.source(), seconds=5)), False)
        self.assertIs(camera_stage.camera_display_input_permitted(
            SimpleNamespace(client=SimpleNamespace(scope=run), source=self.source(), seconds=5, view=watched)), True)
        for stand_in in (None, True, mock.Mock(),
                         SimpleNamespace(source=scope.CAMERA_LEFT, seconds=20, permit=lambda use, holder=None: True)):
            self.assertIs(camera_stage.camera_display_input_permitted(SimpleNamespace(
                client=SimpleNamespace(scope=stand_in), source=self.source(), seconds=5, view=watched)), False)
        for cameras in ((0, 1), (1,)):
            with self.assertRaises(SightCircuitError) as caught:  # Both cameras never reach a stage at all.
                CameraHelperSource(Path("unused"), LIMITS, cameras=cameras)
            self.assertEqual(caught.exception.reason, "camera_source_left_only")

    def test_a_validation_stage_asks_neither_site(self):
        client = ObservedFrameClient()
        stage = self.stage(client)
        with mock.patch.object(stage.source, "drive", side_effect=RuntimeError("stop")), \
                mock.patch.object(observed_frames, "fixed_hud_output_permitted") as output, \
                mock.patch.object(camera_stage, "camera_display_input_permitted") as camera:
            stage.run()
        output.assert_not_called()
        camera.assert_not_called()

    def test_the_synthetic_path_is_no_bypass_and_the_other_runners_still_refuse(self):
        path, _ = self.staged("L-D4")
        run = self.run_scope(path)
        # The live runner: a camera source is refused as before, whatever record exists or is attached to it.
        source = self.source()
        source.scope = run
        with mock.patch.object(camera_helper, "run_export") as exported:
            with self.assertRaisesRegex(ValueError, "^live_image_source_not_approved$"):
                live.run_pipeline(source, synthetic.FixtureDetector(), synthetic.HeadlessSink(), 0.1)
            with mock.patch.object(gates.Gate, "require", autospec=True, side_effect=gates.Gate.require) as required, \
                    self.assertRaisesRegex(ValueError, "^live_image_source_not_approved$"):
                live.require_synthetic(source, "live_image_source_not_approved")
            exported.assert_not_called()
        self.assertEqual([call.args for call in required.call_args_list],
                         [(gates.LIVE_IMAGE_INPUT, False, "live_image_source_not_approved")])
        live.require_synthetic(synthetic.SyntheticSource(), "unused")  # Unchanged: the synthetic kind passes.
        # The mirror HUD mode: a backend that is not a synthetic fixture is refused before anything loads.
        detector = mock.Mock()
        report, last = live.run_recognition({}, 0.2, threading.Event(), hud_mode=True, calibration=None,
                                            backend_factory=None, detector_factory=detector)
        detector.assert_not_called()
        self.assertEqual((report["status"], last), ("error", None))
        self.assertIn("hud_live_mirror_not_approved", report["error"])
        # A source that calls itself synthetic gets nothing at the display sites.
        source.kind = "synthetic"
        client = self.client()
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
            camera_stage.CameraHudStage(source, synthetic.FixtureDetector(), client).run()
        self.assertEqual(seen, [])
        self.assertEqual((run.status, self.ledger()), ("not_consulted", []))
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def test_the_camera_gate_has_one_require_call_and_one_permission_function(self):
        self.assertEqual(require_calls("sightcircuit/hud/camera_stage.py"),
                         {"LIVE_CAMERA_INPUT": ["camera_display_input_permitted"]})
        self.assertEqual(users_of("LIVE_CAMERA_INPUT"), ["sightcircuit/hud/camera_stage.py"])
        self.assertEqual(users_of("camera_display_input_permitted("), ["sightcircuit/hud/camera_stage.py"])


class BindingTests(ScopeCase):
    """Schema 2 (work-order item B5): what a record binds beside L10's fields, each of them alone.

    The layout by id and digest, the region, the rotation, the alignment's
    five numbers and the presence-watch requirement. A request that differs
    from its record in one of them is refused under that field's own name
    before anything is consumed, and the record then still serves the run it
    was written for.
    """

    def test_a_record_states_the_layout_and_the_view_for_every_step_and_layout(self):
        for step, (source, _) in scope.STEPS.items():
            for layout in FIXED_LAYOUTS:
                camera = source == scope.CAMERA_LEFT
                bound = {"hud_config": layout}
                if camera:
                    bound.update(region=CENTRE, rotation=90, presence_watch=True)
                if camera and layout is PANEL:
                    bound["alignment"] = dict(ALIGNED)
                expected = {"region": CENTRE if camera else None, "rotation": 90 if camera else None,
                            "alignment": ALIGNED if camera and layout is PANEL else None, "presence_watch": camera}
                with self.subTest(step=step, layout=layout.layout_id):
                    path, record = self.staged(step, **bound)
                    self.assertEqual((record["schema_version"], record["hud_config_id"], record["hud_config_sha256"]),
                                     (2, layout.layout_id, config_digest(layout)))
                    self.assertEqual({name: record[name] for name in VIEW_FIELDS}, expected)
                    self.assertEqual(set(record), set(scope.FIELDS))
                    self.assertIsNone(scope.check_record(record))
                    self.assertLess(len(path.read_bytes()), scope.MAX_RECORD_BYTES // 2)
                    run = self.run_scope(path, source=source, **bound)
                    self.assertIs(run.permit(scope.HUD_OUTPUT, self), True)
                    self.assertEqual((run.view, run.refusal), (expected, None))
        self.assertEqual(len(self.ledger()), len(scope.STEPS) * len(FIXED_LAYOUTS))
        # The two layouts are the contract's, and their digests differ: one never stands for the other.
        self.assertEqual([layout.layout_id for layout in FIXED_LAYOUTS], ["fixed-edge-hud-v1", "head-fixed-box-panel-v1"])
        self.assertNotEqual(config_digest(STRIP), config_digest(PANEL))
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def test_the_scopes_report_states_what_the_record_binds_and_what_the_run_asked_for(self):
        # Format metadata and identifiers only; the region is an object, because a report holds no list of fractions.
        bound = {"hud_config": PANEL, "region": CENTRE, "rotation": 90, "alignment": dict(ALIGNED), "presence_watch": True}
        path, record = self.staged("L-D5", **bound)
        run = self.run_scope(path, seconds=60, **bound)
        new = ("requested_layout", "hud_config_id", "hud_config_sha256", "region", "rotation", "alignment", "presence_watch")
        before = run.report()
        self.assertEqual({name: before[name] for name in new}, {**dict.fromkeys(new), "requested_layout": PANEL.layout_id})
        self.assertIs(run.permit(scope.HUD_OUTPUT, self), True)
        report = run.report()
        self.assertEqual({name: report[name] for name in new}, {
            "requested_layout": PANEL.layout_id, "hud_config_id": PANEL.layout_id,
            "hud_config_sha256": config_digest(PANEL), "region": {"x0": 0.25, "y0": 0.25, "x1": 0.75, "y1": 0.75},
            "rotation": 90, "alignment": ALIGNED, "presence_watch": True})
        # The report's alignment is a copy: changing it changes neither the run's record nor a later report.
        self.assertIsNot(report["alignment"], run.record["alignment"])
        report["alignment"]["turn"] = 270
        self.assertEqual((run.record["alignment"], run.report()["alignment"]), (ALIGNED, ALIGNED))
        # The synthetic step's record has no view; a refused scope reports the record it read and what was asked.
        rows, _ = self.staged("L-D3")
        refused = self.run_scope(rows, source=scope.SYNTHETIC, hud_config=PANEL)
        self.assertIs(refused.permit(scope.HUD_OUTPUT, self), False)
        report = refused.report()
        self.assertEqual((report["refusal"], report["requested_layout"], report["hud_config_id"], report["region"],
                          report["rotation"], report["alignment"], report["presence_watch"]),
                         ("scope_layout_mismatch", PANEL.layout_id, STRIP.layout_id, None, None, None, False))
        copied = self.run_scope(rows, source=scope.SYNTHETIC, hud_config=dataclasses.replace(PANEL))
        self.assertIsNone(copied.report()["requested_layout"])  # Not one of the contract's layouts: not named.
        if NUMPY_CV2:  # The command's closed schema takes the block as it is.
            from sightcircuit.commands import camera_hud
            self.assertEqual(set(run.report()), set(camera_hud.SCOPE_KEYS))
            camera_stage.check_report({"scope_record": run.report()}, {"scope_record": camera_hud.SCOPE_KEYS})

    def test_what_a_camera_record_states_when_no_region_or_rotation_is_given(self):
        # Absence is the whole frame, unturned, and the record says so in full; half an answer is completed.
        for given, expected in (({}, (WHOLE, 0)), ({"rotation": 90}, (WHOLE, 90)), ({"region": CENTRE}, (CENTRE, 0)),
                                ({"region": tuple(CENTRE), "rotation": 270}, (CENTRE, 270)),
                                ({"region": [0, 0, 1, 1], "rotation": 0}, (WHOLE, 0))):
            with self.subTest(given=given):
                path, record = self.staged("L-D4", **given)
                self.assertEqual((record["region"], record["rotation"]), expected)
                self.assertTrue(all(type(value) is float for value in record["region"]))
                # A request stated either way is the same request.
                for request in (given, {"region": expected[0], "rotation": expected[1]}):
                    self.assertIs(self.run_scope(self.staged("L-D4", **given)[0], **request).permit(scope.HUD_OUTPUT), True)
        self.assertEqual({name: self.staged("L-D3")[1][name] for name in VIEW_FIELDS},
                         {"region": None, "rotation": None, "alignment": None, "presence_watch": False})

    def test_a_run_that_differs_from_its_record_in_one_bound_field_is_refused_with_the_record_unspent(self):
        bound = {"hud_config": PANEL, "region": CENTRE, "rotation": 90, "alignment": dict(ALIGNED), "presence_watch": True}
        path, record = self.staged("L-D5", **bound)
        cases = [("the region", {"region": [0.25, 0.25, 0.75, 0.8]}, "scope_region_mismatch"),
                 ("the region by the last digit", {"region": [0.25, 0.25, 0.75, 0.7500001]}, "scope_region_mismatch"),
                 ("no region", {"region": None}, "scope_region_mismatch"),
                 ("the rotation", {"rotation": 270}, "scope_rotation_mismatch"),
                 ("no rotation", {"rotation": None}, "scope_rotation_mismatch"),
                 ("the neutral alignment", {"alignment": dict(NEUTRAL)}, "scope_alignment_mismatch")]
        cases += [(f"the alignment's {name}", {"alignment": {**ALIGNED, name: NEUTRAL[name]}}, "scope_alignment_mismatch")
                  for name in scope.ALIGNMENT_FIELDS]
        cases += [("the alignment by the last digit", {"alignment": {**ALIGNED, "offset_x": 0.1000001}},
                   "scope_alignment_mismatch")]
        self.assertEqual(len(cases), 12)
        for name, change, reason in cases:
            with self.subTest(differs_in=name):
                run = self.run_scope(path, seconds=60, **{**bound, **change})
                self.assert_refused(run, reason)
                self.assertEqual(run.record, record)  # The record was read and is well formed: the request differs.
        # Without the presence watch it is not a request a camera run can make at all: refused by its own name
        # before any record is read (owner decision of 2026-11-25), so it never gets as far as a mismatch.
        run = self.run_scope(path, seconds=60, **{**bound, "presence_watch": False})
        self.assert_refused(run, "scope_presence_watch_required")
        self.assertIsNone(run.record)
        # The layout alone, on the step that has no view: a strip's record never serves the panel, nor the reverse.
        for recorded, asked in ((STRIP, PANEL), (PANEL, STRIP)):
            with self.subTest(recorded=recorded.layout_id, asked=asked.layout_id):
                rows, _ = self.staged("L-D3", hud_config=recorded)
                self.assert_refused(self.run_scope(rows, source=scope.SYNTHETIC, hud_config=asked), "scope_layout_mismatch")
                self.assertIs(self.run_scope(rows, source=scope.SYNTHETIC, hud_config=recorded).permit(scope.HUD_OUTPUT), True)
        # And on a camera step, where the panel's request carries an alignment the strip's cannot: the layout is
        # compared first and named.
        strip, _ = self.staged("L-D5", region=CENTRE, rotation=90, presence_watch=True)
        self.assert_refused(self.run_scope(strip, seconds=60, **bound), "scope_layout_mismatch")
        self.assert_refused(self.run_scope(path, seconds=60, **{**bound, "hud_config": STRIP, "alignment": None}),
                            "scope_layout_mismatch")
        self.assertEqual(len(self.ledger()), 2)  # The two synthetic grants above; no refusal spent anything.
        # After all that the camera record is unspent and serves the run it binds.
        run = self.run_scope(path, seconds=60, **bound)
        self.assertIs(run.permit(scope.HUD_OUTPUT, self), True)
        self.assertIn(f"{record['run_id']}.json", self.ledger())
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def test_a_camera_run_holds_the_presence_watch_and_no_record_or_request_says_otherwise(self):
        # Owner decision of 2026-11-25: every run that shows camera-derived boxes or names in the headset holds
        # the presence watch, and no approval record can be written for one without it. For both layouts: the
        # writer refuses such a record, a record edited to say so does not verify, and a request without the
        # watch is refused before any record is read. Nothing is spent by any of it. (A record and a request
        # that disagree about the watch therefore no longer exist: each side is refused by its own name first,
        # and ``scope_presence_watch_mismatch`` stays in the comparison as the second line.)
        granted = 0
        for layout, extra in ((STRIP, {}), (PANEL, {"alignment": dict(NEUTRAL)})):
            for step in ("L-D4", "L-D5"):
                with self.subTest(layout=layout.layout_id, step=step):
                    with self.assertRaises(scope.ScopeError) as caught:
                        self.staged(step, hud_config=layout, presence_watch=False, **extra)
                    self.assertEqual(caught.exception.reason, "scope_presence_watch_required")
                    path, record = self.staged(step, hud_config=layout, **extra)
                    self.assertIs(record["presence_watch"], True)
                    without = self.edited(step, staged={"hud_config": layout, **extra}, presence_watch=False)
                    self.assertEqual(scope.check_record(json.loads(without.read_text())), "scope_presence_watch_required")
                    for asked in (True, False):  # The edited record serves no request, with the watch or without.
                        self.assert_refused(self.run_scope(without, hud_config=layout, presence_watch=asked, **extra),
                                            "scope_presence_watch_required")
                    run = self.run_scope(path, hud_config=layout, presence_watch=False, **extra)
                    self.assert_refused(run, "scope_presence_watch_required")
                    self.assertIsNone(run.record)  # Refused as a request, before the record was read.
                    self.assertEqual(len(self.ledger()), granted)  # No refusal spent anything.
                    self.assertIs(self.run_scope(path, hud_config=layout, **extra).permit(scope.HUD_OUTPUT), True)
                    granted += 1
        self.assertEqual((granted, len(self.ledger())), (4, 4))
        # The second line, asserted and not only said: with the record's own check out of the way (the one thing
        # patched), a record that says no watch against a request that asks for it is refused by the comparison,
        # by its name, with nothing spent. Unpatched, the same pair is refused by the record's check first.
        without = self.edited("L-D4", presence_watch=False)
        with mock.patch.object(scope, "check_record", return_value=None) as checked:
            self.assert_refused(self.run_scope(without, presence_watch=True), "scope_presence_watch_mismatch")
        checked.assert_called_once()
        self.assert_refused(self.run_scope(without, presence_watch=True), "scope_presence_watch_required")
        self.assertEqual(len(self.ledger()), 4)
        # The synthetic step opens no camera and is unaffected: its record says no watch, and one that says
        # otherwise, or a request that does, is refused as before.
        for layout in (STRIP, PANEL):
            path, record = self.staged("L-D3", hud_config=layout)
            self.assertIs(record["presence_watch"], False)
            with self.assertRaises(scope.ScopeError) as caught:
                self.staged("L-D3", hud_config=layout, presence_watch=True)
            self.assertEqual(caught.exception.reason, "scope_presence_watch_not_for_source")
            self.assert_refused(self.run_scope(path, source=scope.SYNTHETIC, hud_config=layout, presence_watch=True),
                                "scope_presence_watch_not_for_source")
            self.assertIs(self.run_scope(path, source=scope.SYNTHETIC, hud_config=layout).permit(scope.HUD_OUTPUT), True)
        self.assertEqual(len(self.ledger()), 6)

    def test_a_request_whose_view_is_malformed_or_does_not_belong_is_refused_before_any_record_is_read(self):
        nan = float("nan")
        cases = [("L-D4", STRIP, {"region": value}, "scope_region_invalid") for value in (
            [0, 0, 1], [0, 0, 1, 1, 1], "0,0,1,1", [0, 0, 1, 2], [-0.1, 0, 1, 1], [0.5, 0, 0.5, 1], [0.6, 0, 0.5, 1],
            [0, 0, 0.04, 1], [0, 0, 1, 0.04], [0, 0, 1, True], [0, 0, 1, "1"], [0, 0, nan, 1], [0, 0, 1, float("inf")],
            {"x0": 0}, 1, True)]
        cases += [("L-D4", STRIP, {"rotation": value}, "scope_region_invalid") for value in (45, 360, -90, 90.0, True, "90")]
        cases += [("L-D4", STRIP, {"presence_watch": value}, "scope_presence_watch_invalid")
                  for value in (None, 1, 0, "required", "none")]
        cases += [("L-D4", STRIP, {"alignment": dict(NEUTRAL)}, "scope_alignment_not_for_layout"),
                  ("L-D4", PANEL, {"alignment": None}, "scope_alignment_not_for_layout")]
        cases += [("L-D4", PANEL, {"alignment": value}, "scope_alignment_invalid") for value in (
            {**NEUTRAL, "scale_x": 4.01}, {**NEUTRAL, "scale_y": 0.24}, {**NEUTRAL, "offset_x": 1.01},
            {**NEUTRAL, "offset_y": -1.01}, {**NEUTRAL, "turn": 45}, {**NEUTRAL, "turn": 90.0}, {**NEUTRAL, "turn": True},
            {**NEUTRAL, "scale_x": True}, {**NEUTRAL, "scale_x": "1"}, {**NEUTRAL, "scale_x": nan},
            {**NEUTRAL, "extra": 0}, {name: value for name, value in NEUTRAL.items() if name != "turn"},
            list(NEUTRAL.values()), SimpleNamespace(**NEUTRAL), "1,1,0,0,0", True)]
        cases += [("L-D3", layout, change, reason) for layout in FIXED_LAYOUTS for change, reason in (
            ({"region": CENTRE}, "scope_region_not_for_source"), ({"rotation": 0}, "scope_region_not_for_source"),
            ({"region": WHOLE, "rotation": 0}, "scope_region_not_for_source"),
            ({"alignment": dict(NEUTRAL)}, "scope_alignment_not_for_layout"),
            ({"presence_watch": True}, "scope_presence_watch_not_for_source"))]
        records = {(step, layout): self.staged(step, hud_config=layout,
                                               **({"alignment": dict(NEUTRAL)} if (step, layout) == ("L-D4", PANEL) else {}))[0]
                   for step in ("L-D3", "L-D4") for layout in FIXED_LAYOUTS}
        for index, (step, layout, change, reason) in enumerate(cases):
            request = {"hud_config": layout, **({"alignment": dict(NEUTRAL)} if (step, layout) == ("L-D4", PANEL) else {}),
                       **change}
            with self.subTest(case=index, step=step, layout=layout.layout_id, change=repr(change)[:60]):
                run = self.run_scope(records[step, layout], source=scope.STEPS[step][0], **request)
                self.assert_refused(run, reason)
                self.assertIsNone(run.record)
                # The writer refuses the same value under the same name, and writes nothing.
                target = self.out / f"view-{index}.json"
                options = {"presence_watch": False} if step == "L-D4" else {}
                with self.assertRaises(scope.ScopeError) as caught:
                    scope.write_record(target, step=step, approval="a1", checkpoint_manifest=self.path, valid_minutes=5,
                                       **{**options, **request})
                self.assertEqual((caught.exception.reason, target.exists()), (reason, False))
        # A layout that is not one of the contract's own objects is no layout: a copy, a name, nothing.
        for layout in (dataclasses.replace(PANEL), dataclasses.replace(STRIP), PANEL.layout_id, STRIP.layout_id, None,
                       SimpleNamespace(layout_id=PANEL.layout_id), FIXED_LAYOUTS):
            with self.subTest(layout=repr(layout)[:40]):
                run = self.run_scope(records["L-D3", PANEL], source=scope.SYNTHETIC, hud_config=layout)
                self.assert_refused(run, "scope_geometry_mismatch")
                with self.assertRaises(scope.ScopeError) as caught:
                    scope.write_record(self.out / "layout.json", step="L-D3", approval="a1", valid_minutes=5,
                                       checkpoint_manifest=self.path, hud_config=layout)
                self.assertEqual(caught.exception.reason, "scope_geometry_mismatch")
        with self.assertRaises(TypeError):  # The writer has no default layout.
            scope.write_record(self.out / "layout.json", step="L-D3", approval="a1", valid_minutes=5,
                               checkpoint_manifest=self.path)
        self.assertEqual(self.ledger(), [])

    def test_a_record_whose_bound_fields_were_edited_is_refused(self):
        panel = {"hud_config": PANEL, "alignment": dict(NEUTRAL)}
        cases = [
            # The layout: an id the contract does not have, an id with another layout's digest, a digest alone.
            ("L-D4", {}, {"hud_config_id": "head-fixed-box-panel-v2"}, "scope_geometry_mismatch"),
            ("L-D4", {}, {"hud_config_id": PANEL.layout_id}, "scope_geometry_mismatch"),
            ("L-D4", {}, {"hud_config_sha256": config_digest(PANEL)}, "scope_geometry_mismatch"),
            ("L-D4", panel, {"hud_config_sha256": config_digest(STRIP)}, "scope_geometry_mismatch"),
            ("L-D4", {}, {"hud_config_id": None}, "scope_geometry_mismatch"),
            # Both edited to the panel, consistently: now a panel record without an alignment, which is none.
            ("L-D4", {}, {"hud_config_id": PANEL.layout_id, "hud_config_sha256": config_digest(PANEL)},
             "scope_alignment_not_for_layout"),
            ("L-D4", panel, {"hud_config_id": STRIP.layout_id, "hud_config_sha256": config_digest(STRIP)},
             "scope_alignment_not_for_layout"),
            ("L-D4", panel, {"alignment": None}, "scope_alignment_not_for_layout"),
            ("L-D4", {}, {"alignment": dict(NEUTRAL)}, "scope_alignment_not_for_layout"),
            ("L-D3", {"hud_config": PANEL}, {"alignment": dict(NEUTRAL)}, "scope_alignment_not_for_layout"),
            # The view, stated another way than the writer states it, or out of range.
            ("L-D4", {}, {"region": None}, "scope_region_invalid"),
            ("L-D4", {}, {"rotation": None}, "scope_region_invalid"),
            ("L-D4", {}, {"region": [0, 0, 1, 1]}, "scope_region_invalid"),  # Whole numbers where fractions belong.
            ("L-D4", {}, {"region": [0.0, 0.0, 1.0]}, "scope_region_invalid"),
            ("L-D4", {}, {"region": [0.0, 0.0, 1.0, 1.5]}, "scope_region_invalid"),
            ("L-D4", {}, {"region": "0,0,1,1"}, "scope_region_invalid"),
            ("L-D4", {}, {"rotation": 90.0}, "scope_region_invalid"),
            ("L-D4", {}, {"rotation": 45}, "scope_region_invalid"),
            ("L-D4", {}, {"rotation": True}, "scope_region_invalid"),
            ("L-D3", {}, {"region": WHOLE, "rotation": 0}, "scope_region_not_for_source"),
            ("L-D3", {}, {"rotation": 0}, "scope_region_not_for_source"),
            ("L-D4", panel, {"alignment": {**NEUTRAL, "scale_x": 1}}, "scope_alignment_invalid"),
            ("L-D4", panel, {"alignment": {**NEUTRAL, "turn": 0.0}}, "scope_alignment_invalid"),
            ("L-D4", panel, {"alignment": {**NEUTRAL, "scale_y": 9.0}}, "scope_alignment_invalid"),
            ("L-D4", panel, {"alignment": {**NEUTRAL, "note": "set by hand"}}, "scope_alignment_invalid"),
            ("L-D4", panel, {"alignment": list(NEUTRAL.values())}, "scope_alignment_invalid"),
            ("L-D4", {}, {"presence_watch": None}, "scope_presence_watch_invalid"),
            ("L-D4", {}, {"presence_watch": "required"}, "scope_presence_watch_invalid"),
            ("L-D4", {}, {"presence_watch": 1}, "scope_presence_watch_invalid"),
            ("L-D3", {}, {"presence_watch": True}, "scope_presence_watch_not_for_source"),
        ]
        cases += [(step, staged, {name: ...}, "scope_record_invalid")  # A bound field removed: not a record.
                  for step, staged in (("L-D3", {}), ("L-D4", panel)) for name in VIEW_FIELDS + ("hud_config_id",)]
        for index, (step, staged, changes, reason) in enumerate(cases):
            source = scope.STEPS[step][0]
            with self.subTest(case=index, step=step, changes=repr(changes)[:70]):
                path = self.edited(step, staged, **changes)
                self.assertEqual(scope.check_record(json.loads(path.read_text())), reason)
                # Whatever the run asks for, the record's own layout or the other one: refused, nothing spent.
                for layout in FIXED_LAYOUTS:
                    request = {"alignment": dict(NEUTRAL)} if source == scope.CAMERA_LEFT and layout is PANEL else {}
                    run = self.run_scope(path, source=source, hud_config=layout, **request)
                    self.assert_refused(run, reason)
        # An edit that leaves a well-formed record makes it a record for another run: it no longer serves the
        # one it was staged for. (Nothing is signed; this is a control against mistakes, as the module says.)
        path = self.edited("L-D4", panel, region=CENTRE, rotation=90, presence_watch=True)
        self.assert_refused(self.run_scope(path, **panel), "scope_region_mismatch")
        path = self.edited("L-D4", panel, alignment=dict(ALIGNED))
        self.assert_refused(self.run_scope(path, **panel), "scope_alignment_mismatch")
        path = self.edited("L-D3", {}, hud_config_id=PANEL.layout_id, hud_config_sha256=config_digest(PANEL))
        self.assert_refused(self.run_scope(path, source=scope.SYNTHETIC), "scope_layout_mismatch")
        self.assertEqual(self.ledger(), [])

    def test_a_record_of_the_first_schema_is_refused_by_name_and_never_read_leniently(self):
        for step, (source, _) in scope.STEPS.items():
            path, record = self.staged(step)
            # Exactly what the first schema's writer produced for this step: the strip, no view, version 1.
            old = {name: record[name] for name in V1_FIELDS}
            old["schema_version"] = 1
            self.assertEqual((old["hud_config_id"], old["hud_config_sha256"]), (STRIP.layout_id, config_digest(STRIP)))
            path.write_bytes(manifest.encode(old))
            with self.subTest(step=step):
                self.assertEqual(scope.check_record(old), "scope_record_schema_unsupported")
                for layout in FIXED_LAYOUTS:
                    request = {"alignment": dict(NEUTRAL)} if source == scope.CAMERA_LEFT and layout is PANEL else {}
                    run = self.run_scope(path, source=source, hud_config=layout, **request)
                    self.assert_refused(run, "scope_record_schema_unsupported")
                    self.assertIsNone(run.record)  # Never accepted, so nothing of it is reported or compared.
                    self.assertIsNone(run.report()["run_id"])
        path, record = self.staged("L-D4")
        # The version is what decides, whatever fields ride with it: an old number on today's fields, a later
        # number, and an old record given today's number (which is then simply not a record).
        for version in (1, 0, -1, 3, 10 ** 6):
            with self.subTest(version=version):
                path.write_bytes(manifest.encode({**record, "schema_version": version}))
                self.assert_refused(self.run_scope(path), "scope_record_schema_unsupported")
        relabelled = {**{name: record[name] for name in V1_FIELDS}, "schema_version": scope.SCHEMA_VERSION}
        path.write_bytes(manifest.encode(relabelled))
        self.assert_refused(self.run_scope(path), "scope_record_invalid")
        self.assertEqual((scope.SCHEMA_VERSION, self.ledger()), (2, []))
        self.assertEqual(set(scope.FIELDS) - set(V1_FIELDS), set(VIEW_FIELDS))
        self.assertEqual(set(V1_FIELDS) - set(scope.FIELDS), set())

    def served_by(self, name, data, step="L-D3", **staged):
        """A record staged against the fixture's manifest, re-pointed by hand at the manifest ``data`` written as
        ``name``: ``(record path, manifest path)``."""
        other = self.out / f"{name}.json"
        other.write_bytes(manifest.encode(data))
        return self.edited(step, staged, manifest_sha256=scope._file_digest(other)), other

    def test_a_manifest_of_the_old_schema_without_the_watcher_or_with_another_layout_digest_is_refused(self):
        data = json.loads(self.path.read_text())
        camera = data[manifest.CAMERA_GROUP]
        self.assertEqual((data["schema_version"], data["layouts"][PANEL.layout_id]), (4, config_digest(PANEL)))
        old = {name: value for name, value in data.items() if name != "layouts"}
        old.update(schema_version=3, camera_hud={path: digest for path, digest in camera.items() if "presence" not in path})
        cases = (("the schema before the watcher", old, "scope_manifest_schema_unsupported"),
                 ("the old number alone", {**data, "schema_version": 3}, "scope_manifest_schema_unsupported"),
                 ("a later number", {**data, "schema_version": 5}, "scope_manifest_schema_unsupported"),
                 ("no number", {name: value for name, value in data.items() if name != "schema_version"},
                  "scope_manifest_schema_unsupported"),
                 ("no watcher pin", {**data, "camera_hud": {path: digest for path, digest in camera.items()
                                                            if path != manifest.PRESENCE_WATCHER}},
                  "scope_manifest_lacks_camera_group"),
                 ("a watcher never built", {**data, "camera_hud": {**camera, manifest.PRESENCE_WATCHER: None}},
                  "scope_manifest_lacks_camera_group"),
                 ("another digest for the panel", {**data, "layouts": {**data["layouts"], PANEL.layout_id: "0" * 64}},
                  "scope_manifest_layout_mismatch"),
                 ("the strip's digest for the panel",
                  {**data, "layouts": dict.fromkeys(data["layouts"], config_digest(STRIP))}, "scope_manifest_layout_mismatch"),
                 ("no layouts", {name: value for name, value in data.items() if name != "layouts"},
                  "scope_manifest_layout_mismatch"),
                 # The panel's own digest is right, so the record's layout matches; the rest still has to verify.
                 ("another digest for the strip", {**data, "layouts": {**data["layouts"], STRIP.layout_id: "0" * 64}},
                  "scope_manifest_not_verified"))
        for index, (name, changed, reason) in enumerate(cases):
            with self.subTest(manifest=name):
                path, other = self.served_by(f"manifest-{index}", changed, hud_config=PANEL)
                run = self.run_scope(path, source=scope.SYNTHETIC, hud_config=PANEL, checkpoint_manifest=other)
                self.assert_refused(run, reason)
                self.assertEqual(run.pins, {})
                with self.assertRaises(scope.ScopeError) as caught:  # The writer will not record against it either.
                    scope.write_record(self.out / f"against-{index}.json", step="L-D3", approval="a1", valid_minutes=5,
                                       checkpoint_manifest=other, hud_config=PANEL)
                self.assertEqual(caught.exception.reason, reason)
                self.assertFalse((self.out / f"against-{index}.json").exists())
        # A plain manifest written where the helper exists and the watcher does not (it verifies, for the
        # procedures that use neither): it has no digest for the watcher, so no record is staged or served on it.
        built = self.watcher.read_bytes()
        self.watcher.unlink()
        plain = self.out / "plain-without-watcher.json"
        code, _, _ = self.run_command("--write", str(plain))
        self.assertEqual((code, manifest.verify_manifest(plain, self.root)["status"]), (0, "verified"))
        with self.assertRaises(scope.ScopeError) as caught:
            scope.write_record(self.out / "on-plain.json", step="L-D3", approval="a1", valid_minutes=5,
                               checkpoint_manifest=plain, hud_config=STRIP)
        self.assertEqual(caught.exception.reason, "scope_manifest_lacks_camera_group")
        self.watcher.write_bytes(built)
        self.watcher.chmod(0o755)
        forged = self.edited("L-D3", manifest_sha256=scope._file_digest(plain))
        self.assert_refused(self.run_scope(forged, source=scope.SYNTHETIC, checkpoint_manifest=plain),
                            "scope_manifest_lacks_camera_group")
        # The watcher rebuilt or removed after the manifest: the manifest no longer verifies, for every step.
        path, _ = self.staged("L-D3")
        for change in (lambda: self.watcher.write_bytes(b"presence watcher rebuilt"), self.watcher.unlink):
            change()
            self.assert_refused(self.run_scope(path, source=scope.SYNTHETIC), "scope_manifest_not_verified")
            with self.assertRaises(scope.ScopeError) as caught:
                self.staged("L-D4")
            self.assertEqual(caught.exception.reason, "scope_manifest_not_verified")
        self.assertEqual(self.ledger(), [])

    @unittest.skipUnless(NUMPY_CV2, "The region and the alignment classes need NumPy")
    def test_the_views_ranges_are_the_regions_and_the_alignments_own(self):
        from sightcircuit.camera import region
        from sightcircuit.hud import boxes
        self.assertEqual((scope.ROTATIONS, scope.WHOLE_FRAME, scope.REGION_MIN_FRACTION, scope.REGION_MIN_FRACTION_TOLERANCE),
                         (region.ROTATIONS, region.WHOLE, region.MIN_FRACTION, region.MIN_FRACTION_TOLERANCE))
        self.assertEqual((region.MIN_FRACTION, region.MIN_FRACTION_TOLERANCE), (0.05, 1e-9))
        # Widths just under, at and just over the smallest region, on each axis and from each side: the two
        # rules agree on every one, and both outcomes occur.
        tolerance, least = region.MIN_FRACTION_TOLERANCE, region.MIN_FRACTION
        deltas = (-1e-3, -1e-6, -2 * tolerance, -1.5 * tolerance, -1.01 * tolerance, -0.99 * tolerance, -tolerance / 2,
                  -1e-12, 0.0, 1e-12, tolerance / 2, tolerance, 2 * tolerance, 1e-6, 1e-3)
        outcomes = set()
        for delta in deltas:
            width = least + delta
            for start in (0.0, 0.25, 0.7, 1.0 - width):
                for values in ((start, 0.25, start + width, 0.75), (0.25, start, 0.75, start + width),
                               (start + width - width, 0.25, start + width, 0.75)):
                    try:
                        made = region.Region(*values)
                    except ValueError:
                        made = None
                    stated, refusal = scope.region_value(scope.CAMERA_LEFT, values, 0)
                    with self.subTest(width_minus_least=delta, region=values):
                        self.assertEqual(made is None, refusal == "scope_region_invalid")
                        self.assertEqual(made is None, stated is None)
                    outcomes.add((delta < 0, made is None))
        self.assertLessEqual({(True, True), (True, False), (False, False)}, outcomes)
        self.assertEqual(scope.region_value(scope.CAMERA_LEFT, (0.0, 0.0, least - 2 * tolerance, 1.0), 0),
                         (None, "scope_region_invalid"))
        self.assertIsNone(scope.region_value(scope.CAMERA_LEFT, (0.0, 0.0, least - tolerance / 2, 1.0), 0)[1])
        self.assertEqual((scope.ALIGNMENT_FIELDS, scope.ALIGNMENT_SCALE_LIMITS, scope.ALIGNMENT_OFFSET_LIMIT),
                         (boxes.ALIGNMENT_FIELDS, boxes.SCALE_LIMITS, boxes.OFFSET_LIMIT))
        self.assertEqual(boxes.NEUTRAL.report(), NEUTRAL)
        edges = (0, 0.04, 0.05, 0.25, 0.5, 0.75, 0.95, 0.96, 1, 1.01, -0.01)
        checked = 0
        for x0 in edges:
            for x1 in edges:
                for rotation in (0, 90, 180, 270, 45):
                    values = (x0, 0.25, x1, 0.75)
                    try:
                        made = region.Region(*values, rotation=rotation)
                    except ValueError:
                        made = None
                    stated, refusal = scope.region_value(scope.CAMERA_LEFT, values, rotation)
                    with self.subTest(region=values, rotation=rotation):
                        self.assertEqual(made is None, refusal == "scope_region_invalid")
                        if made is not None:
                            self.assertEqual(stated, (list(made.fractions), made.rotation))
                            checked += 1
        self.assertGreater(checked, 100)
        for name in scope.ALIGNMENT_FIELDS:
            for value in (-1.01, -1, -0.5, 0, 0.24, 0.25, 1, 4, 4.01, 90, 180, 270, 45, 2.5):
                numbers = {**NEUTRAL, name: value}
                try:
                    made = boxes.Alignment(**numbers)
                except ValueError:
                    made = None
                stated, refusal = scope.alignment_value(scope.CAMERA_LEFT, PANEL, numbers)
                with self.subTest(alignment=name, value=value):
                    self.assertEqual(made is None, refusal == "scope_alignment_invalid")
                    if made is not None:  # What the record states is what ``Alignment.report()`` gives.
                        self.assertEqual(stated, made.report())
                        self.assertEqual([type(item) for item in stated.values()], [float] * 4 + [int])

    def test_the_scope_module_names_no_calibration_and_reads_none(self):
        # The alignment is the project's own numbers. Nothing here imports the camera package, the helper's
        # contract or anything that holds the SDK's calibration, and the word is used only to say so.
        tree = ast.parse((ROOT / "sightcircuit/runtime/scope.py").read_text())
        imported = {alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                    for alias in node.names}
        imported |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
        self.assertFalse([name for name in imported if "camera" in name or "calibration" in name or "sources" in name])
        names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
        self.assertFalse([name for name in names if "calibration" in name.lower() or "intrinsic" in name.lower()])
        self.assertFalse(set(scope.FIELDS) & {"calibration", "intrinsics", "extrinsics", "distortion"})


class LayoutBindingTests(ScopeCase):
    """The output site and the layout (item B5): a client is admitted with a layout if and only if a record that
    verifies names that layout. No list of allowed layouts exists; the stopgap of item B3 is gone."""

    def client(self, run=None, binary=None, **options):
        seconds = getattr(run, "seconds", None)
        options.setdefault("max_output_seconds", seconds if type(seconds) in (int, float) and seconds > 0 else 5)
        return ObservedFrameClient(binary or self.bridge, validation_only=False, scope=run, **options)

    def rows(self, path, layout=STRIP, **options):
        return self.run_scope(path, source=scope.SYNTHETIC, hud_config=layout, **options)

    def assert_layout_refused(self, client, *, spent=(), launches=0):
        """Both the check and the start refuse by the layout's name; nothing is launched."""
        with self.launches() as seen, \
                mock.patch.object(gates.Gate, "require", autospec=True, side_effect=gates.Gate.require) as required:
            for start in (client.check_start, client.start):
                with self.assertRaisesRegex(ValueError, "^fixed_hud_layout_not_approved$"):
                    start()
        self.assertEqual([call.args for call in required.call_args_list],
                         [(gates.LIVE_HUD_OUTPUT, False, "fixed_hud_layout_not_approved")] * 2)
        self.assertEqual((len(seen), client.process, self.ledger()), (launches, None, sorted(spent)))
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def assert_admitted(self, client, arguments, run_id):
        """The check and the start are permitted through the gate's one call; the launch is reached with exactly
        ``arguments``, the run id already spent."""
        with self.launches("the test stops at the launch") as seen, \
                mock.patch.object(gates.Gate, "require", autospec=True, side_effect=gates.Gate.require) as required:
            client.check_start()
            with self.assertRaisesRegex(RuntimeError, "the test stops at the launch"):
                client.start()
        self.assertEqual([(call.args[0], call.args[1]) for call in required.call_args_list],
                         [(gates.LIVE_HUD_OUTPUT, True)] * 2)
        self.assertEqual([(argv, f"{run_id}.json" in ledger) for argv, ledger in seen],
                         [([str(self.bridge), *arguments], True)])
        self.assertEqual(gates.claims(), ALL_CLOSED)

    def test_a_record_for_the_strip_admits_the_strip_and_never_the_panel(self):
        path, record = self.staged("L-D3")
        self.assertEqual(record["hud_config_id"], STRIP.layout_id)
        # The client names the panel. Its scope asks for the strip (what the record binds): refused by the site's
        # preconditions, the record unread and unspent.
        run = self.rows(path)
        self.assert_layout_refused(self.client(run, layout=PANEL))
        self.assertEqual((run.status, run.record), ("not_consulted", None))
        # Its scope asks for the panel too: the scope reads the record, finds the strip, and refuses by name.
        run = self.rows(path, PANEL)
        self.assert_layout_refused(self.client(run, layout=PANEL))
        self.assertEqual((run.status, run.refusal, run.consumed), ("refused", "scope_layout_mismatch", False))
        # A strip client whose scope asks for the panel is refused the same way; so is one with no layout named.
        for layout in (None, STRIP):
            self.assert_layout_refused(self.client(self.rows(path, PANEL), layout=layout))
        # None of that spent the record: it still admits the strip, named or not, and then it is spent.
        self.assert_admitted(self.client(self.rows(path)), ["--fixed-hud"], record["run_id"])
        path, record = self.staged("L-D3")
        self.assert_admitted(self.client(self.rows(path), layout=STRIP), ["--fixed-hud", "--layout", STRIP.layout_id],
                             record["run_id"])

    def test_a_record_for_the_panel_admits_the_panel_and_never_the_strip(self):
        path, record = self.staged("L-D3", hud_config=PANEL)
        self.assertEqual((record["hud_config_id"], record["hud_config_sha256"]), (PANEL.layout_id, config_digest(PANEL)))
        for layout in (None, STRIP):
            run = self.rows(path, PANEL)  # The scope asks for what the record binds; the client shows the strip.
            self.assert_layout_refused(self.client(run, layout=layout))
            self.assertEqual((run.status, run.record), ("not_consulted", None))
            run = self.rows(path)  # The scope asks for the strip as well: the record says the panel.
            self.assert_layout_refused(self.client(run, layout=layout))
            self.assertEqual((run.status, run.refusal, run.consumed), ("refused", "scope_layout_mismatch", False))
        self.assert_layout_refused(self.client(self.rows(path), layout=PANEL))
        self.assert_admitted(self.client(self.rows(path, PANEL), layout=PANEL),
                             ["--fixed-hud", "--layout", PANEL.layout_id], record["run_id"])
        # Spent: the same record admits nothing again, the panel included. That is the record's own refusal, not
        # the layout's, and it is named as such.
        again = self.client(self.rows(path, PANEL), layout=PANEL)
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
            again.start()
        self.assertEqual((seen, again.scope.refusal), ([], "scope_run_id_used"))

    def test_without_a_record_no_layout_is_admitted_and_validation_asks_nothing(self):
        for layout in (None, STRIP, PANEL):
            for run in (None, self.rows(self.out / "absent.json", STRIP if layout is None else layout)):
                client = self.client(run, layout=layout)
                with self.subTest(layout=getattr(layout, "layout_id", None), scope=run is not None), \
                        self.launches() as seen:
                    self.assertIs(observed_frames.fixed_hud_output_permitted(client, layout), False)
                    for start in (client.check_start, client.start):
                        with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                            start()
                    self.assertEqual(seen, [])
        with mock.patch.object(observed_frames, "fixed_hud_output_permitted") as asked, \
                mock.patch.object(observed_frames, "layout_bound") as compared:
            for layout in (None, STRIP, PANEL):
                ObservedFrameClient(self.bridge, layout=layout).check_start()
            asked.assert_not_called()
            compared.assert_not_called()
        self.assertEqual(self.ledger(), [])

    def test_only_the_literal_true_of_the_one_permission_admits_a_layout(self):
        path, _ = self.staged("L-D3", hud_config=PANEL)
        for answer in (1, "true", [True], mock.Mock(), None):
            client = self.client(self.rows(path, PANEL), layout=PANEL)
            with self.subTest(answer=repr(answer)[:20]), self.launches() as seen, \
                    mock.patch.object(observed_frames, "fixed_hud_output_permitted", return_value=answer) as asked:
                for start in (client.check_start, client.start):
                    with self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
                        start()
                self.assertEqual(seen, [])
                self.assertEqual([call.args for call in asked.call_args_list], [(client, PANEL)] * 2)
        self.assertEqual(self.ledger(), [])

    def test_the_comparison_judges_the_layout_value_against_the_scope_and_its_record(self):
        bound = observed_frames.layout_bound
        path, record = self.staged("L-D3", hud_config=PANEL)
        run = self.rows(path, PANEL)
        # Before the record is read: the layout must be the contract's object the scope was asked for.
        self.assertIs(bound(run, PANEL), True)
        for other in (None, STRIP, PANEL.layout_id, dataclasses.replace(PANEL), dataclasses.replace(PANEL, max_boxes=4),
                      SimpleNamespace(layout_id=PANEL.layout_id), object(), True, FIXED_LAYOUTS,
                      ObservedFrameClient(layout=PANEL)):
            self.assertIs(bound(run, other), False)
        strip = self.rows(self.staged("L-D3")[0])
        self.assertEqual((bound(strip, None), bound(strip, STRIP), bound(strip, PANEL)), (True, True, False))
        # A scope asked for a copy of a layout binds nothing, whichever value is then compared with it.
        copied = self.rows(path, dataclasses.replace(PANEL))
        self.assertEqual((bound(copied, PANEL), bound(copied, copied.hud_config)), (False, False))
        # Not a scope: nothing is bound.
        for stand_in in (None, True, record, SimpleNamespace(hud_config=PANEL, record=record), mock.Mock(hud_config=PANEL)):
            self.assertIs(bound(stand_in, PANEL), False)
        self.assertEqual((run.status, self.ledger()), ("not_consulted", []))  # Comparing consulted and spent nothing.
        # Once the scope holds its record, the record's id and digest are compared with the layout as well.
        self.assertIs(run.permit(scope.HUD_OUTPUT, self), True)
        self.assertIs(bound(run, PANEL), True)
        for name, value in (("hud_config_id", STRIP.layout_id), ("hud_config_sha256", config_digest(STRIP)),
                            ("hud_config_sha256", "0" * 64), ("hud_config_id", None)):
            with mock.patch.dict(run.record, {name: value}):
                self.assertIs(bound(run, PANEL), False)
        with mock.patch.object(run, "record", "not a record"):
            self.assertIs(bound(run, PANEL), False)
        self.assertIs(bound(run, PANEL), True)

    def test_a_scope_that_was_granted_still_refuses_a_layout_its_record_does_not_name(self):
        # The second comparison, after the scope's answer: were a scope ever to grant with a record for another
        # layout (it cannot, by its own step 3; here the record it holds is altered after the grant), the site
        # still refuses, and names the layout.
        path, record = self.staged("L-D3", hud_config=PANEL)
        client = self.client(self.rows(path, PANEL), layout=PANEL)
        with self.launches() as seen:
            client.check_start()
            self.assertEqual(client.scope.status, "granted")
            with mock.patch.dict(client.scope.record, {"hud_config_id": STRIP.layout_id,
                                                       "hud_config_sha256": config_digest(STRIP)}):
                self.assertIs(client.scope.permit(scope.HUD_OUTPUT, client), True)  # The scope alone would permit.
                self.assertIs(observed_frames.fixed_hud_output_permitted(client, PANEL), False)
                with self.assertRaisesRegex(ValueError, "^fixed_hud_layout_not_approved$"):
                    client.start()
            self.assertEqual(seen, [])
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])  # Spent by the grant, as any granted record.
        # The same on the very first ask, where the preconditions had no record to compare: a scope whose own
        # check let a strip's record through (here its verification is replaced by one that reads the record and
        # compares nothing) grants, and the site refuses the panel all the same, before anything is launched.
        strip_record, _ = self.staged("L-D3")

        def compares_nothing(run):
            run.record, _ = scope.read_record(run.record_path)
            run.deadline, run.pins = time.time() + 600, {manifest.BRIDGE: scope._file_digest(self.bridge)}
            return None

        client = self.client(self.rows(strip_record, PANEL), layout=PANEL)
        with mock.patch.object(scope.RunScope, "_verify", compares_nothing), self.launches() as seen:
            self.assertIs(observed_frames.output_preconditions(client, PANEL), True)
            self.assertIs(observed_frames.fixed_hud_output_permitted(client, PANEL), False)
            self.assertEqual((client.scope.status, client.scope.record["hud_config_id"]), ("granted", STRIP.layout_id))
            self.assertIs(client.scope.permit(scope.HUD_OUTPUT, client), True)
            with self.assertRaisesRegex(ValueError, "^fixed_hud_layout_not_approved$"):
                client.start()
            self.assertEqual(seen, [])

    def test_a_client_that_answers_with_another_scope_each_time_it_is_read_gains_nothing(self):
        # The reviewer's case: a subclass whose ``scope`` is a property. It answers a scope asked for the panel
        # (never consulted, so it holds no record) and a scope asked for the strip that verifies on a strip's
        # record, in turn. Were the site to read the scope three times it could judge the first, be granted
        # by the second and compare the first again, and launch the panel on a strip's record. It reads once.
        def turning(order):
            class Turning(ObservedFrameClient):
                reads = 0

                @property
                def scope(self):
                    Turning.reads += 1
                    return order[(Turning.reads - 1) % len(order)]

                @scope.setter
                def scope(self, value):
                    pass
            return Turning

        launched, refusals = [], set()
        for phase in range(6):
            strip_record, _ = self.staged("L-D3")
            panel_asked, strip_asked = self.rows(strip_record, PANEL), self.rows(strip_record)
            orders = ((panel_asked, strip_asked), (strip_asked, panel_asked), (panel_asked, strip_asked, panel_asked),
                      (panel_asked, panel_asked, strip_asked), (strip_asked, strip_asked, panel_asked),
                      (panel_asked, strip_asked, strip_asked))
            client = turning(orders[phase])(self.bridge, layout=PANEL, validation_only=False, max_output_seconds=20)
            with self.subTest(phase=phase), self.launches("stop") as seen:
                for start in (client.check_start, client.start, client.start):
                    try:
                        start()
                    except ValueError as error:
                        refusals.add(str(error))
                    except RuntimeError:
                        pass
                launched += [argv for argv, _ in seen]
                self.assertEqual(seen, [])
                # Called directly, at every phase of the turn: never True for the panel.
                for _ in range(7):
                    self.assertIs(observed_frames.fixed_hud_output_permitted(client, PANEL), False)
        self.assertEqual(launched, [])
        self.assertLessEqual(refusals, {"fixed_hud_layout_not_approved", "fixed_hud_output_not_approved"})
        self.assertTrue(refusals)
        # After a grant the comparison is against the record that was granted: a scope that has read no record
        # satisfies the comparison before the grant and never the one after it.
        path, _ = self.staged("L-D3", hud_config=PANEL)
        unread, read = self.rows(path, PANEL), self.rows(path, PANEL)
        self.assertEqual((observed_frames.layout_bound(unread, PANEL), observed_frames.layout_bound(unread, PANEL, granted=True)),
                         (True, False))
        self.assertIs(read.permit(scope.HUD_OUTPUT, self), True)
        self.assertIs(observed_frames.layout_bound(read, PANEL, granted=True), True)
        read.revoke()
        self.assertIs(observed_frames.layout_bound(read, PANEL, granted=True), False)
        refused = self.rows(path)  # Its record is the panel's, its request the strip's: read, and refused.
        self.assertIs(refused.permit(scope.HUD_OUTPUT, self), False)
        self.assertIs(observed_frames.layout_bound(refused, STRIP, granted=True), False)
        # In the source: the permission reads the client's scope exactly once.
        site = ast.parse((ROOT / "sightcircuit/observed_frames.py").read_text())
        permitted = next(node for node in ast.walk(site) if isinstance(node, ast.FunctionDef)
                         and node.name == "fixed_hud_output_permitted")
        reads = [node for node in ast.walk(permitted) if (isinstance(node, ast.Attribute) and node.attr == "scope")
                 or (isinstance(node, ast.Constant) and node.value == "scope")]
        self.assertEqual(len(reads), 1)

    def test_which_refusals_spend_the_record_and_which_leave_it_for_the_right_run(self):
        # Unspent: every difference that can be seen without the ledger. The record then serves the right run.
        path, record = self.staged("L-D3", hud_config=PANEL)
        # The third column is the scope afterwards: never consulted and then revoked by the refused run, or
        # consulted and refused by its record's content, which is as final.
        unspent = (("the client's layout is not the scope's", self.client(self.rows(path, PANEL)), "revoked"),
                   ("the scope's layout is not the record's", self.client(self.rows(path)), "refused"),
                   ("a bridge the manifest does not pin", self.client(self.rows(path, PANEL), layout=PANEL,
                                                                     binary=Path(sys.executable)), "revoked"),
                   ("no bound of its own", ObservedFrameClient(self.bridge, validation_only=False, layout=PANEL,
                                                               scope=self.rows(path, PANEL)), "revoked"))
        for name, client, status in unspent:
            with self.subTest(unspent=name), self.launches() as seen:
                with self.assertRaises(ValueError):
                    client.start()
                client.withdraw()  # What a refused run does (L10): its scope is given back, spent or not.
                self.assertEqual((seen, client.scope.consumed, client.scope.status, self.ledger()),
                                 ([], False, status, []))
                with self.assertRaises(ValueError):  # Revoked for good: this scope starts nothing later.
                    client.start()
        right = self.client(self.rows(path, PANEL), layout=PANEL)
        self.assert_admitted(right, ["--fixed-hud", "--layout", PANEL.layout_id], record["run_id"])
        # Spent: a record that verified in full and whose run was then refused or failed. The id stays used.
        path, record = self.staged("L-D3", hud_config=PANEL)
        client = self.client(self.rows(path, PANEL), layout=PANEL)
        client.check_start()
        client._layout = STRIP  # The layout parted from the record after the check: refused at the start.
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_layout_not_approved$"):
            client.start()
        client.withdraw()
        self.assertEqual((seen, client.scope.consumed, client.scope.status), ([], True, "revoked"))
        retry = self.client(self.rows(path, PANEL), layout=PANEL)
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_output_not_approved$"):
            retry.start()
        self.assertEqual((seen, retry.scope.refusal), ([], "scope_run_id_used"))

    @unittest.skipUnless(NUMPY_CV2, "The synthetic rows draw a tile with NumPy and OpenCV")
    def test_the_synthetic_rows_give_their_scope_back_on_a_refused_start(self):
        from sightcircuit.hud import synthetic_rows
        path, record = self.staged("L-D3", hud_config=PANEL)
        for name, run, reason, status in (
                ("a panel record, the strip's rows", self.rows(path), "fixed_hud_layout_not_approved", "refused"),
                ("the scope asks for the panel, the rows show the strip", self.rows(path, PANEL),
                 "fixed_hud_layout_not_approved", "revoked")):
            driver = synthetic_rows.SyntheticRows(self.client(run), seconds=8, stops=1, stop_seconds=2.0)
            with self.subTest(case=name), self.launches() as seen:
                with self.assertRaisesRegex(ValueError, f"^{reason}$"):
                    driver.run()
                self.assertEqual((seen, run.status, run.consumed, self.ledger()), ([], status, False, []))
                with self.assertRaises(ValueError):  # Nothing starts under that scope later.
                    driver.client.start()
                self.assertEqual(seen, [])
        # The record was not spent by either: it still admits a panel client.
        self.assert_admitted(self.client(self.rows(path, PANEL), layout=PANEL),
                             ["--fixed-hud", "--layout", PANEL.layout_id], record["run_id"])

    def test_the_layout_launched_is_the_layout_judged_whatever_a_subclass_overrides(self):
        class SaysStrip(ObservedFrameClient):  # Holds the panel, answers "the strip" to anyone who asks.
            layout = property(lambda self: STRIP)

            def check_start(self):
                pass

        class ArguesPanel(ObservedFrameClient):  # Holds the strip, would put the panel on the command line.
            def bridge_arguments(self):
                return ("--fixed-hud", "--layout", PANEL.layout_id)

            def bridge_mode(self):
                return "--fixed-hud --layout " + PANEL.layout_id

            def check_start(self):
                pass

        class Alternates(ObservedFrameClient):  # Answers the strip and the panel in turn, each time it is read.
            reads = 0

            @property
            def _layout(self):
                Alternates.reads += 1
                return (STRIP, PANEL)[Alternates.reads % 2]

            @_layout.setter
            def _layout(self, value):
                pass

        strip_record, record = self.staged("L-D3")
        options = {"validation_only": False, "max_output_seconds": 20}
        tricked = SaysStrip(self.bridge, layout=PANEL, scope=self.rows(strip_record), **options)
        self.assertIs(tricked.layout, STRIP)
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^fixed_hud_layout_not_approved$"):
            tricked.start()  # Its ``check_start`` does nothing; the start asks the site itself, on what it holds.
        self.assertEqual((seen, self.ledger()), ([], []))
        argued = ArguesPanel(self.bridge, layout=STRIP, scope=self.rows(strip_record), **options)
        with self.launches("stop") as seen, self.assertRaisesRegex(RuntimeError, "stop"):
            argued.start()
        self.assertEqual([argv for argv, _ in seen], [[str(self.bridge), "--fixed-hud", "--layout", STRIP.layout_id]])
        # A layout that changes between reads: the start reads it once, and that one value is both judged against
        # the record and launched. Under a strip's record a read of the panel is refused and a read of the strip
        # launches the strip; the panel is never launched.
        launched = []
        for _ in range(6):
            path, _ = self.staged("L-D3")
            client = Alternates(self.bridge, layout=STRIP, scope=self.rows(path), **options)
            with self.launches("stop") as seen:
                try:
                    client.start()
                except ValueError as error:
                    self.assertEqual((str(error), seen), ("fixed_hud_layout_not_approved", []))
                except RuntimeError:
                    launched += [argv for argv, _ in seen]
        self.assertTrue(launched)
        self.assertEqual({tuple(argv[1:]) for argv in launched}, {("--fixed-hud", "--layout", STRIP.layout_id)})
        # In the source: the start reads the layout once, hands that local to the site and to the command line,
        # the site before the launch, and does not go through ``check_start`` or ``bridge_mode``.
        source = (ROOT / "sightcircuit/observed_frames.py").read_text()
        start = source.split("    def start(self):", 1)[1].split("\n    def ", 1)[0]
        body = start.split('"""', 2)[2]
        self.assertEqual(body.count("self._layout"), 1)
        self.assertIn("layout, validation_only = self._layout, self.validation_only is True", body)
        self.assertIn("require_real_output(self, layout)", body)
        self.assertIn("*launch_arguments(validation_only, layout)]", body)
        self.assertLess(body.index("require_real_output(self, layout)"), body.index("subprocess.Popen("))
        self.assertNotIn("check_start()", body)
        self.assertNotIn("bridge_mode()", body)

    def test_there_is_no_list_of_layouts_allowed_real_output(self):
        # Item B3's stopgap admitted the strip alone from a list beside the record. It is gone: the contract says
        # what the bridge can show, a record says what one run may, and the site compares the two.
        for name in ("REAL_OUTPUT_LAYOUT_IDS", "layout_output_permitted", "require_real_output_layout"):
            self.assertFalse(hasattr(observed_frames, name))
            self.assertEqual([path.relative_to(ROOT).as_posix()
                              for folder in ("sightcircuit", "scripts", "tools")
                              for path in sorted((ROOT / folder).rglob("*")) if path.is_file()
                              and path.suffix in (".py", ".sh", ".cpp", ".hpp", ".json") and name in path.read_text()], [])
        site = ast.parse((ROOT / "sightcircuit/observed_frames.py").read_text())
        functions = {node.name: node for node in ast.walk(site) if isinstance(node, ast.FunctionDef)}
        # The comparison names no layout: it reads the scope, its record and the contract's list, nothing else.
        compared = {node.id for node in ast.walk(functions["layout_bound"]) if isinstance(node, ast.Name)}
        self.assertEqual(compared & {"HUD_CONFIG", "FIXED_LAYOUTS", "BOX_PANEL_CONFIG"}, {"HUD_CONFIG", "FIXED_LAYOUTS"})
        constants = {node.value for node in ast.walk(functions["layout_bound"]) if isinstance(node, ast.Constant)
                     and isinstance(node.value, str) and node is not functions["layout_bound"].body[0].value}
        self.assertEqual(constants, {"hud_config_id", "hud_config_sha256", "granted"})  # The last is a scope's status.
        # One site: the gate's one call, in one function, which every real-output start goes through.
        self.assertEqual(require_calls("sightcircuit/observed_frames.py"), {"LIVE_HUD_OUTPUT": ["fixed_hud_output_permitted"]})
        self.assertEqual(users_of("require_real_output("), ["sightcircuit/observed_frames.py"])
        self.assertEqual(users_of("layout_bound("), ["sightcircuit/observed_frames.py"])
        calls = [ast.unparse(node) for node in ast.walk(site) if isinstance(node, ast.Call)
                 and getattr(node.func, "id", None) == "require_real_output"]
        self.assertEqual(sorted(calls), ["require_real_output(self, layout)", "require_real_output(self, self._layout)"])
        # And one launcher: nothing else in the package or the scripts builds a bridge command line with a layout.
        # (The staging tool, the camera HUD command and L-D2's still panel each have an option spelled
        # ``--layout``; none builds a bridge command line: the command hands the client a layout object and the
        # client launches, and the still panel sends the layout's placement as settings of the stream mode,
        # which is not the fixed-HUD mode and carries no layout.)
        options = {"scripts/stage_scope_record.py", "sightcircuit/commands/camera_hud.py",
                   "sightcircuit/hud/still_panel.py"}
        for word, allowed in (("LAYOUT_ARGUMENT", set()), ("launch_arguments(", set()), ('"--layout"', options)):
            users = [path.relative_to(ROOT).as_posix() for folder in ("sightcircuit", "scripts")
                     for path in sorted((ROOT / folder).rglob("*.py")) if word in path.read_text()]
            self.assertLessEqual(set(users), {"sightcircuit/observed_frames.py"} | allowed, word)
        self.assertNotIn("Popen", (ROOT / "scripts/stage_scope_record.py").read_text())
        still = (ROOT / "sightcircuit/hud/still_panel.py").read_text()
        for absent in ("Popen", "\"--fixed-hud\"", "\"--stdin\"", "ObservedFrameClient", "submit_observed"):
            self.assertNotIn(absent, still)  # The validation stream through ``OverlayClient``: no launch of its own.
        # camera_hud spells the fixed-HUD mode once, as its reports' ``bridge_mode`` value; the gated launch takes the
        # mode from observed_frames. Counted from the parsed source, so the quotes it is written in do not matter.
        text = (ROOT / "sightcircuit/commands/camera_hud.py").read_text()
        self.assertEqual(fixed_hud_spellings(text), 1)
        for mutant in ('\nMODE = b"--fixed-hud"\n', "\nMODE = '--fixed-hud'\n", '\nMODE = "x --fixed-hud"\n'):
            self.assertEqual(fixed_hud_spellings(text + mutant), 2, mutant)  # Bytes and either quote are counted.

    def test_no_route_outside_camera_hud_reaches_a_real_output_mode_of_the_bridge(self):
        # Work-order item L24 (owner, 2026-11-29): camera_hud under a one-run record is the only way to show
        # anything. What the scan catches is stated in ``route_violations``; RouteGuardTests holds it to mutations.
        self.assertEqual(route_violations(*tree_sources()), [])
        # The bridge itself (the units the manifest pins, and its build) has no test panel since L24: no unit
        # names the mode, the pattern it drew or its line, and the build script makes one build of one binary.
        for path in (*manifest.NATIVE_SOURCES, "scripts/build_overlay_bridge.sh", "scripts/build_openvr_tool.sh"):
            text = (ROOT / path).read_text()
            for absent in ('"--test-panel"', "test_panel_submitted", "pattern()"):
                self.assertNotIn(absent, text, path)
        self.assertEqual((ROOT / "scripts/build_overlay_bridge.sh").read_text().count("build_openvr_tool.sh"), 1)
        # A denylist of three texts would pass a re-spelled or a new mode, so the option words the bridge's units
        # spell are a closed list, and the modes that reach the runtime are the one line below: a new native
        # mode, or one more mode that connects, needs this test changed.
        spelled = {word for path in manifest.NATIVE_SOURCES
                   for word in re.findall(r'"(--[A-Za-z0-9-]*)', (ROOT / path).read_text())}
        # Since the third part of L24 the bridge spells neither --stdin, nor the marker's real mode, nor its opt-in
        # word: --fixed-hud is the one mode that reaches the runtime.
        self.assertEqual(spelled, {
            "--allow-runtime-query", "--connect-as", "--fixed-hud", "--headset-view-record", "--help", "--layout",
            "--render-calibration-marker", "--seconds", "--validate-calibration-marker", "--validate-stdin"})
        entry = (ROOT / "tools/overlay_bridge.cpp").read_text()
        self.assertEqual(entry.count("const bool runtime_mode=fixed_hud;"), 1)
        self.assertEqual(entry.count('const bool marker=mode=="--validate-calibration-marker";'), 1)
        self.assertEqual(re.findall(r"stream\(overlay,(.*?),\s*report\);", entry, re.S),
                         ["validate ? StreamMode::Validation : StreamMode::FixedHud"])
        # The closed list above reads whole option words, so a mode compared piecewise (adjacent string literals,
        # or a test on part of the word) would pass it and reach the runtime as the fixed HUD does. So the words
        # the entry point compares ``mode`` with, adjacent literals joined, are a closed set too, and so is the
        # number of times it reads ``mode`` at all: any new use of it needs this test changed.
        code = re.sub(r"//[^\n]*", "", entry)
        compared = {"".join(re.findall(r'"([^"]*)"', literals))
                    for literals in re.findall(r'\bmode\s*==\s*((?:"[^"]*"\s*)+)', code)}
        self.assertEqual(compared, {"--fixed-hud", "--headset-view-record", "--help", "--render-calibration-marker",
                                    "--validate-calibration-marker", "--validate-stdin"})
        self.assertEqual(len(re.findall(r"\bmode\b", code)), 15)
        # Beside the scan, the two launching clients each refuse real output before their one launch.
        tree = ast.parse((ROOT / "sightcircuit/hud/marker.py").read_text())
        start = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "start_marker")
        body = ast.unparse(start)
        self.assertNotIn("--calibration-marker'", body)
        self.assertNotIn("--allow-calibration-output", body)
        self.assertIn("self.mode = '--validate-calibration-marker'", body)
        self.assertLess(body.index("raise ValueError(CALIBRATION_OUTPUT_REFUSAL)"), body.index("Popen("))
        overlay = (ROOT / "sightcircuit/overlay.py").read_text()
        self.assertIn('[str(self.binary), "--validate-stdin"]', overlay)
        self.assertLess(overlay.index("raise RuntimeError(STREAM_OUTPUT_REFUSAL)"), overlay.index("Popen("))
        # Each retired route keeps its name.
        from sightcircuit import overlay as overlay_module
        from sightcircuit.commands import fallback_measure, hud_marker_observer, replay_window
        from sightcircuit.hud import marker

        self.assertEqual((overlay_module.STREAM_OUTPUT_REFUSAL, marker.CALIBRATION_OUTPUT_REFUSAL,
                          replay_window.OVERLAY_REFUSAL, fallback_measure.DEVICE_RUN_REFUSAL,
                          hud_marker_observer.OBSERVATION_REFUSAL),
                         ("overlay_stream_real_output_retired", "hud_marker_calibration_output_retired",
                          "replay_window_overlay_retired", "fallback_measure_device_run_retired",
                          "hud_marker_observation_retired"))

# The route guard of work-order item L24. It reads every Python file under sightcircuit/ and scripts/ and every
# shell script under scripts/, and compares what each does toward the bridge with the lists below.
# The bridge's real-output spellings. Since L24 only --fixed-hud is still a mode of the bridge; the others are
# removed from it and kept here so that no Python or shell route spells them again (the bridge would refuse them
# with exit 64, and a route that names them is still a route someone meant to show something through).
REAL_OUTPUT_MODES = ("--stdin", "--fixed-hud", "--test-panel", "--calibration-marker", "--allow-calibration-output")
# Names that resolve to the bridge's path or one of its modes (overlay.DEFAULT_BRIDGE, manifest.BRIDGE and its alias
# observed_frames.PINNED_BRIDGE, observed_frames.FIXED_HUD_MODE and VALIDATION_MODE, scope's USE_BINARIES and
# PINNED_BINARIES, which hold manifest.BRIDGE), and text that spells the bridge binary's path.
BRIDGE_NAMES = frozenset({"DEFAULT_BRIDGE", "BRIDGE", "PINNED_BRIDGE", "FIXED_HUD_MODE", "VALIDATION_MODE",
                          "USE_BINARIES", "PINNED_BINARIES"})
BRIDGE_TEXT = ("sightcircuit-overlay-bridge", "overlay-bridge/")
# Process launches, by module: any call of these through the module, an alias of it or a name imported from it.
LAUNCH_CALLS = {"subprocess": {"Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput"},
                "os": {"system", "popen", "execl", "execle", "execlp", "execlpe", "execv", "execve", "execvp",
                       "execvpe", "spawnl", "spawnle", "spawnlp", "spawnlpe", "spawnv", "spawnve", "spawnvp",
                       "spawnvpe", "posix_spawn", "posix_spawnp"},
                "asyncio": {"create_subprocess_exec", "create_subprocess_shell"}, "pty": {"spawn"}}
# The repository's own launchers, counted as launch calls wherever they are called by name or as an attribute: the
# supervised worker runners of sightcircuit/runtime/ (guard.supervise, guard._supervise_owned,
# supervision.supervise_owned) and the agent runner's run_task, each of which ends in a Popen of its argument.
# Since item L20 part 2 also the headset windows' worker handles, ``window_worker.RunWorker`` and its subclass
# ``Worker`` (``camera.guided_run``, whose ``start`` ends in that Popen), and any call that hands a window its
# worker's command line (a ``worker_command=`` keyword: ``display_window.Config``'s, which ``RunWorker`` launches).
REPO_LAUNCHERS = frozenset({"supervise", "supervise_owned", "_supervise_owned", "run_task", "RunWorker", "Worker"})
LAUNCH_KEYWORDS = frozenset({"worker_command"})
# The stream client and its subclasses: only these two may derive from them, each in its own module.
CLIENT_CLASSES = {"ObservedFrameClient": "sightcircuit/observed_frames.py", "MarkerClient": "sightcircuit/hud/marker.py"}
# The files allowed to spell a real-output mode, and which: the one gated launch and its report check; the report
# readers of an old marker report; the retired command options, refused by name.
ALLOWED_MODES = {
    "sightcircuit/observed_frames.py": {"--fixed-hud"},
    "sightcircuit/commands/camera_hud.py": {"--fixed-hud"},
    "sightcircuit/hud/marker.py": {"--calibration-marker"},
    "sightcircuit/commands/fallback_measure.py": {"--calibration-marker", "--allow-calibration-output"},
    "sightcircuit/commands/hud_marker_check.py": {"--allow-calibration-output"},
    "sightcircuit/commands/hud_marker_observer.py": {"--allow-calibration-output"},
}
# The files allowed to name the bridge, and which names.
ALLOWED_BRIDGE_NAMES = {
    "sightcircuit/overlay.py": {"DEFAULT_BRIDGE", "<bridge path>"},
    "sightcircuit/observed_frames.py": {"DEFAULT_BRIDGE", "BRIDGE", "PINNED_BRIDGE", "FIXED_HUD_MODE", "VALIDATION_MODE"},
    "sightcircuit/commands/camera_hud.py": {"DEFAULT_BRIDGE", "BRIDGE"},
    "sightcircuit/runtime/manifest.py": {"BRIDGE", "<bridge path>"},
    "sightcircuit/runtime/scope.py": {"BRIDGE", "USE_BINARIES", "PINNED_BINARIES"},
    "sightcircuit/agent/tasks.py": {"<bridge path>"},
}
# Every launch call in each of those files, pinned: the stream client's validation stream, the gated fixed-HUD
# launch, the marker client's validation marker, camera_hud's helper --describe and, since item L20 part 2, its two
# headset-window launches (the camera half's ``guided_run.Worker`` and the display window's ``worker_command``), the manifest's git and pacman, and
# the validation worker that fallback_measure and hud_marker_check each run through ``supervise``.
ALLOWED_LAUNCHES = {
    "sightcircuit/overlay.py": 1, "sightcircuit/observed_frames.py": 1, "sightcircuit/hud/marker.py": 1,
    "sightcircuit/commands/camera_hud.py": 3, "sightcircuit/runtime/manifest.py": 2, "sightcircuit/runtime/scope.py": 0,
    "sightcircuit/agent/tasks.py": 0, "sightcircuit/commands/fallback_measure.py": 1,
    "sightcircuit/commands/hud_marker_check.py": 1, "sightcircuit/commands/hud_marker_observer.py": 0,
}
# The shell lines allowed to name the bridge binary: its build's output name and the build's validation hint.
ALLOWED_SHELL_BRIDGE = {"scripts/build_openvr_tool.sh": 1, "scripts/build_overlay_bridge.sh": 1}
SHELL_MODE = re.compile(r"(?:^|[\s\"'=,\[(])--(?:stdin|fixed-hud|test-panel|calibration-marker|allow-calibration-output"
                        r"|overlay)(?![\w-])")
SHELL_STEM = re.compile(r"(?<![\w-])(?:stdin|fixed-hud|test-panel|calibration-marker|allow-calibration-output)(?![\w-])")
SHELL_BUILT_OPTION = re.compile(r"(?:^|[\s\"'=,\[(])--\$")


def fixed_hud_spellings(text):
    """How many str or bytes constants of a Python source spell the fixed-HUD mode as a token, whatever the quotes."""
    found = 0
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
            value = node.value if isinstance(node.value, str) else node.value.decode("latin-1")
            found += "--fixed-hud" in re.split(r"[\s\"'=,\[\]()]+", value)
    return found


def spelled(node):
    """The text a node spells when it is a str or bytes literal, a ``+`` of such literals, or an f-string's literal
    parts (each part with spaces around it); None otherwise."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
        return node.value if isinstance(node.value, str) else node.value.decode("latin-1")
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = spelled(node.left), spelled(node.right)
        return None if left is None or right is None else left + right
    if isinstance(node, ast.JoinedStr):
        return " ".join(spelled(part) or "" for part in node.values)
    return None


@functools.lru_cache(maxsize=None)
def python_route_facts(text):
    """The real-output modes a Python source spells, the bridge names it uses and how many launch calls it makes."""
    tree = ast.parse(text)
    local = {}  # Local name -> (module, member): ``import subprocess as sp`` and ``from os import execv``.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            local.update({alias.asname or alias.name: (alias.name, None) for alias in node.names
                          if alias.name in LAUNCH_CALLS})
        elif isinstance(node, ast.ImportFrom) and node.module in LAUNCH_CALLS:
            local.update({alias.asname or alias.name: (node.module, alias.name) for alias in node.names})
    modes, names, launches = set(), set(), 0
    for node in ast.walk(tree):
        text_of = spelled(node)
        if text_of is not None:
            modes |= set(re.split(r"[\s\"'=,\[\]()]+", text_of)) & set(REAL_OUTPUT_MODES)
            if any(part in text_of for part in BRIDGE_TEXT):
                names.add("<bridge path>")
        if isinstance(node, ast.Name) and node.id in BRIDGE_NAMES:
            names.add(node.id)
        elif isinstance(node, ast.Attribute) and node.attr in BRIDGE_NAMES:
            names.add(node.attr)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names |= {alias.name.rsplit(".", 1)[-1] for alias in node.names} & BRIDGE_NAMES
        elif isinstance(node, ast.Call):
            func = node.func
            launches += sum(keyword.arg in LAUNCH_KEYWORDS for keyword in node.keywords)
            if (func.id if isinstance(func, ast.Name) else getattr(func, "attr", None)) in REPO_LAUNCHERS:
                launches += 1
            elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                module = local.get(func.value.id, (func.value.id, None))[0]
                launches += func.attr in LAUNCH_CALLS.get(module, ())
            elif isinstance(func, ast.Name) and func.id in local:
                module, member = local[func.id]
                launches += member in LAUNCH_CALLS[module]
    derived = frozenset(node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and any(
        ast.unparse(base).split(".")[-1] in ("OverlayClient", *CLIENT_CLASSES) for base in node.bases))
    return frozenset(modes), frozenset(names), launches, derived


def shell_route_facts(text):
    """Line numbers of one shell script, comments dropped, that spell a real-output mode or ``--overlay`` after the
    line's start, a space, a quote, ``=``, ``,``, ``[`` or ``(``; spell a mode's stem as a word (``test-panel``,
    ``stdin``...); build a ``--`` option from a variable; or name the bridge binary's path."""
    modes, bridge = [], []
    for number, line in enumerate(text.splitlines(), 1):
        code = re.sub(r"(^|\s)#.*$", "", line)
        if SHELL_MODE.search(code) or SHELL_STEM.search(code) or SHELL_BUILT_OPTION.search(code):
            modes.append(number)
        if any(part in code for part in BRIDGE_TEXT):
            bridge.append(number)
    return modes, bridge


def route_violations(python_sources, shell_sources):
    """What breaks the L24 lists, for ``{path: text}`` of Python files and shell scripts; empty when nothing does.

    Caught: a Python file that spells a real-output mode (as a str or bytes literal, a ``+`` of literals, or in an
    f-string's literal text) beyond ``ALLOWED_MODES``; one that names the bridge (a name in ``BRIDGE_NAMES``, used,
    read as an attribute or imported, or text with the binary's path) beyond ``ALLOWED_BRIDGE_NAMES``; any change in
    the number of direct calls of ``LAUNCH_CALLS`` and ``REPO_LAUNCHERS`` in a file that names the bridge or spells
    a mode; a class deriving from the stream client or its subclasses anywhere but ``CLIENT_CLASSES``; and in a shell
    script, any line that spells a mode, its stem or ``--overlay``, builds a ``--`` option from a variable, or names
    the bridge binary beyond ``ALLOWED_SHELL_BRIDGE``. Not caught: a mode or a path assembled at run time from
    pieces that are not all literals (``"--" + name``, ``"%s" %``, ``join``) in a file that names neither the bridge
    nor a mode; reading a client's ``.binary`` in such a file; a launcher passed as a value, wrapped in
    ``functools.partial`` or loaded through ``importlib``; a launcher or a bridge name not listed; or code outside
    sightcircuit/ and scripts/.
    """
    found = []
    for path, text in sorted(python_sources.items()):
        modes, names, launches, derived = python_route_facts(text)
        for name in sorted(derived):
            if CLIENT_CLASSES.get(name) != path:
                found.append(f"{path}: class {name} derives from the stream client")
        if not modes <= ALLOWED_MODES.get(path, set()):
            found.append(f"{path}: spells {sorted(modes - ALLOWED_MODES.get(path, set()))}")
        if not names <= ALLOWED_BRIDGE_NAMES.get(path, set()):
            found.append(f"{path}: names the bridge through {sorted(names - ALLOWED_BRIDGE_NAMES.get(path, set()))}")
        if (modes or names or path in ALLOWED_LAUNCHES) and launches != ALLOWED_LAUNCHES.get(path, 0):
            found.append(f"{path}: {launches} launch calls, {ALLOWED_LAUNCHES.get(path, 0)} allowed")
    for path, text in sorted(shell_sources.items()):
        modes, bridge = shell_route_facts(text)
        if modes:
            found.append(f"{path}: lines {modes} spell a real-output mode or build an option")
        if len(bridge) != ALLOWED_SHELL_BRIDGE.get(path, 0):
            found.append(f"{path}: lines {bridge} name the bridge binary")
    return found


def tree_sources():
    """``(python, shell)``: ``{path: text}`` of the checkout's Python files under sightcircuit/ and scripts/ and of
    its shell scripts under scripts/."""
    python = {path.relative_to(ROOT).as_posix(): path.read_text()
              for folder in ("sightcircuit", "scripts") for path in sorted((ROOT / folder).rglob("*.py"))}
    shell = {path.relative_to(ROOT).as_posix(): path.read_text() for path in sorted((ROOT / "scripts").rglob("*.sh"))}
    return python, shell


class RouteGuardTests(unittest.TestCase):
    """The guard itself, on the checkout's sources with one mutation each, in memory (no file is written)."""

    def assert_caught(self, python=None, shell=None, append=None):
        sources, scripts = tree_sources()
        self.assertEqual(route_violations(sources, scripts), [])
        for path, text in (python or {}).items():
            sources[path] = text
        for path, text in (append or {}).items():
            sources[path] = sources[path] + "\n" + text
        for path, text in (shell or {}).items():
            scripts[path] = text
        self.assertNotEqual(route_violations(sources, scripts), [])

    def test_python_mutations_are_caught(self):
        cases = {
            "a new module importing the fixed-HUD mode": {"python": {"sightcircuit/new_route.py": (
                "import subprocess\nfrom sightcircuit.observed_frames import FIXED_HUD_MODE\n"
                "def show(bridge):\n    return subprocess.Popen([bridge, FIXED_HUD_MODE])\n")}},
            "a new module importing the bridge's path": {"python": {"scripts/new_route.py": (
                "from sightcircuit.overlay import DEFAULT_BRIDGE\nimport os\nos.execv(DEFAULT_BRIDGE, ['b'])\n")}},
            "a mode joined from literals": {"python": {"sightcircuit/new_route.py": (
                "import subprocess\ndef show(b):\n    subprocess.run([b, '--' + 'stdin'])\n")}},
            "a mode as bytes": {"python": {"sightcircuit/new_route.py": (
                "import subprocess\ndef show(b):\n    subprocess.run([b, b'--stdin'])\n")}},
            "a mode in a shell f-string": {"python": {"sightcircuit/new_route.py": (
                "import subprocess\ndef show(b):\n    subprocess.run(f'{b} --test-panel --seconds 3', shell=True)\n")}},
            "a second launch in the gated module": {"append": {"sightcircuit/observed_frames.py": (
                "def bypass():\n    import subprocess\n    subprocess.run([PINNED_BRIDGE, FIXED_HUD_MODE])\n")}},
            "a marker launch in the fallback command": {"append": {"sightcircuit/commands/fallback_measure.py": (
                "def bypass(b):\n    import subprocess\n"
                "    subprocess.run([b, '--calibration-marker', '--seconds', '3', '--allow-calibration-output'])\n")}},
            "a launch with the mode in a variable in the marker client": {"append": {"sightcircuit/hud/marker.py": (
                "def bypass(client):\n    mode = client.mode\n    subprocess.call([client.binary, mode])\n")}},
            "a launch through an imported alias": {"append": {"sightcircuit/overlay.py": (
                "from subprocess import run as go\ndef bypass():\n    go([str(DEFAULT_BRIDGE), '--validate-stdin'])\n")}},
            "a new client deriving from the gated one": {"python": {"sightcircuit/quick.py": (
                "import subprocess\nfrom sightcircuit.observed_frames import ObservedFrameClient, launch_arguments\n"
                "class QuickClient(ObservedFrameClient):\n    def start(self):\n        self.process = subprocess.Popen("
                "[str(self.binary), *launch_arguments(False, self._layout)])\n")}},
            "the device run back through the repository's supervisor": {"append": {
                "sightcircuit/commands/fallback_measure.py": (
                    "def bypass(base):\n    return supervise([str(MarkerClient().binary), '--calibration-marker', "
                    "'--seconds', '3', '--allow-calibration-output'], base, 15, validate_worker_report)\n")}},
            "a new file naming the bridge and launching through a helper": {"python": {"scripts/new_route.py": (
                "from sightcircuit.overlay import DEFAULT_BRIDGE\nfrom sightcircuit.runtime.guard import supervise\n"
                "def show(mode, base):\n    return supervise([str(DEFAULT_BRIDGE), mode], base, 10, None)\n")}},
            # Item L20 part 2: a launch through the headset windows' worker handles in the gated command.
            "the bridge through guided_run.Worker in the gated command": {"append": {
                "sightcircuit/commands/camera_hud.py": (
                    "def bypass(on_event):\n    return guided_run.Worker({}, on_event, "
                    "command=[str(DEFAULT_BRIDGE), '--fixed-hud'])\n")}},
            "the bridge through RunWorker in the gated command": {"append": {
                "sightcircuit/commands/camera_hud.py": (
                    "def bypass(on_event):\n    return window_worker.RunWorker({}, on_event, "
                    "command=[str(pinned(manifest.BRIDGE)), '--fixed-hud'])\n")}},
            "the bridge as a window's worker_command in the gated command": {"append": {
                "sightcircuit/commands/camera_hud.py": (
                    "def bypass(config):\n    return dataclasses.replace(config, "
                    "worker_command=[str(DEFAULT_BRIDGE), '--fixed-hud'])\n")}},
        }
        for name, case in cases.items():
            with self.subTest(case=name):
                self.assert_caught(**case)

    def test_shell_mutations_are_caught(self):
        cases = {
            "a quoted test panel": 'b=artifacts/x\n"$b" "--test-panel" --seconds 3\n',
            "the replay panel quoted": '"$py" scripts/replay_window.py "--overlay"\n',
            "a mode in a variable": 'm=fixed-hud\n"$b" "--$m"\n',
            "a built option alone": 'm=$1\n"$b" --$m\n',
            "inline Python": "python3 -c 'import subprocess; subprocess.run([\"$b\", \"--\"+\"stdin\"])'\n",
            "the binary's path": "artifacts/overlay-bridge/sightcircuit-overlay-bridge --validate-stdin\n",
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                self.assert_caught(shell={"scripts/new_route.sh": "#!/usr/bin/env bash\n" + text})

    def test_prose_and_validation_modes_are_not_routes(self):
        sources, scripts = tree_sources()
        sources["sightcircuit/new_note.py"] = ('"""Reads stdin; the validation stream is --validate-stdin."""\n'
                                               "import subprocess\nsubprocess.run(['git', 'status'])\n")
        scripts["scripts/new_note.sh"] = "#!/usr/bin/env bash\n# --stdin in a comment\nread -r line < /dev/null\n"
        self.assertEqual(route_violations(sources, scripts), [])


def require_calls(name):
    """Gate name -> what each ``<GATE>.require(...)`` call in the module passes as the permission."""
    calls = {}
    for node in ast.walk(ast.parse((ROOT / name).read_text())):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "require"
                and isinstance(node.func.value, ast.Name)):
            inner = node.args[0]
            calls.setdefault(node.func.value.id, []).append(
                inner.func.id if isinstance(inner, ast.Call) else ast.unparse(inner))
    return calls


def users_of(text):
    """The library modules, other than the gate table and the scope module, whose source contains ``text``."""
    return [path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "sightcircuit").rglob("*.py"))
            if path.name not in ("gates.py", "scope.py") and text in path.read_text()]


if __name__ == "__main__":
    unittest.main()
