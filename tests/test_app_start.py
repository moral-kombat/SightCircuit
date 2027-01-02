"""The app's own start (work-order item L45): the record that a press on Start writes, and the command behind it.

Cloud checks only, on the fixture checkout of ``tests/test_scope_record.py`` with stand-ins for the helper and the
watcher. No page is drawn here (``tests/test_app_launch.py`` draws them), no camera, display or SteamVR is reached,
and no gate is open before, during or after.
"""
import contextlib
from datetime import datetime, timezone
import io
import json
import os
import signal
import subprocess
import sys
import threading
import unittest
from unittest import mock

from sightcircuit import gates
from sightcircuit.camera import confirmation
from sightcircuit.hud import app_words as words
from sightcircuit.hud.contract import BOX_PANEL_CONFIG
from sightcircuit.runtime import app_start, headset, run_guard, scope
from tests import test_camera_hud_command as hud_tests
from tests import test_scope_record as scope_tests

if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
REGION, ALIGNMENT = "0.07,0.33,0.93,0.97", "1.093121,0.874402,0.01231,-0.031077,0"
VIEW = {"region": [0.07, 0.33, 0.93, 0.97], "rotation": 90,
        "alignment": {"scale_x": 1.093121, "scale_y": 0.874402, "offset_x": 0.01231, "offset_y": -0.031077, "turn": 0}}
CHOICE = {"seconds": 100, "one_colour": False, "glide": 0.5, "no_strength": False}


def reading(compositor="11-100", server="12-100", **changes):
    """A reading of the headset (``runtime.headset.read``); an empty process is one that was not found."""
    return {"processes": {"compositor": compositor.split(), "server": server.split(), "tracking": ["13-100"]},
            "charger_online": True, "battery_pct": 80.0, "throttled": False, "cpu_temp_max": 60.0, **changes}


class RecordTests(scope_tests.ScopeCase):
    """``runtime.app_start``: one press, one record, for step LIVE."""

    def record(self, named="20261227T080910Z", seconds=600, **changes):
        path = app_start.record(self.out, **{"named": named, "seconds": seconds, "manifest": self.path,
                                             "layout": BOX_PANEL_CONFIG, **VIEW, **changes})
        return path, json.loads(path.read_text())

    def test_the_record_is_for_one_live_run_of_these_seconds_through_this_view(self):
        path, record = self.record()
        self.assertEqual(path, self.out / "run-20261227T080910Z-record.json")
        self.assertEqual({name: record[name] for name in (
            "step", "source", "runner", "max_seconds", "approval", "presence_watch", "hud_config_id", *VIEW)},
            {"step": "LIVE", "source": scope.CAMERA_LEFT, "runner": "camera_hud", "max_seconds": 600,
             "approval": "app-start-20261227T080910Z", "presence_watch": True,
             "hud_config_id": BOX_PANEL_CONFIG.layout_id, **VIEW})
        self.assertIsNone(scope.check_record(record))
        self.assertEqual(self.ledger(), [])  # Writing spends nothing.
        self.assertEqual(gates.claims(), scope_tests.ALL_CLOSED)

    def test_it_outlives_its_run_by_five_minutes_whatever_the_length(self):
        for seconds, minutes in ((100, 7), (300, 10), (600, 15), (1800, 35)):
            with self.subTest(seconds=seconds):
                _, record = self.record(f"20261227T08{minutes:02d}00Z", seconds)
                self.assertEqual(scope._utc(record["deadline_utc"]) - scope._utc(record["created_utc"]), minutes * 60)

    def test_it_serves_its_own_run_once_and_no_other(self):
        path, _ = self.record()
        view = {"hud_config": BOX_PANEL_CONFIG, **VIEW}
        self.assertEqual(self.run_scope(path, step="L-D5", seconds=60, **view).check(), "scope_step_mismatch")
        self.assertEqual(self.run_scope(path, seconds=601, **view).check(), "scope_duration_over_record")
        self.assertEqual(self.run_scope(path, seconds=600, **{**view, "rotation": 0}).check(), "scope_rotation_mismatch")
        self.assertIs(self.run_scope(path, seconds=600, **view).permit(scope.HUD_OUTPUT, object()), True)
        self.assertEqual(self.run_scope(path, seconds=600, **view).check(), "scope_run_id_used")

    def test_what_a_record_is_refused_for_is_refused_here_and_writes_nothing(self):
        self.record()
        before = sorted(entry.name for entry in self.out.iterdir())
        for reason, changes in (("scope_record_path_invalid", {}), ("scope_duration_over_bound", {"seconds": 1801}),
                                ("scope_alignment_not_for_layout", {"alignment": None}),
                                ("scope_manifest_not_verified", {"manifest": self.out / "none.json"})):
            named = {} if reason == "scope_record_path_invalid" else {"named": "20261227T090000Z"}
            with self.subTest(reason=reason), self.assertRaises(scope.ScopeError) as caught:
                self.record(**{**named, **changes})
            self.assertEqual(caught.exception.reason, reason)
        self.assertEqual(sorted(entry.name for entry in self.out.iterdir()), before)

    def test_a_start_is_named_by_its_second_in_utc(self):
        self.assertEqual(app_start.stamp(datetime(2026, 12, 27, 8, 9, 10, tzinfo=timezone.utc)), "20261227T080910Z")
        self.assertRegex(app_start.stamp(), r"\A\d{8}T\d{6}Z\Z")
        self.assertEqual(app_start.STEP, "LIVE")


@unittest.skipUnless(hud_tests.RUNNABLE, hud_tests.NEEDS)
class LaunchCase(hud_tests.DeviceModeCase):
    """``AppLaunch`` on the fixture checkout, its readings scripted (``self.now``) and its starts a second apart."""

    def setUp(self):
        super().setUp()
        self.runs, self.now, self.second = self.out / "runs", reading(), 0
        display = mock.patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"})
        display.start()
        self.addCleanup(display.stop)
        for target, name, value in ((headset, "read", lambda **_: self.now), (app_start, "stamp", self.stamp)):
            patcher = mock.patch.object(target, name, side_effect=value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def stamp(self):
        self.second += 1
        return f"20261227T0800{self.second:02d}Z"

    def arguments(self, *extra, without=()):
        named = {"--manifest": self.path, "--region": REGION, "--rotation": 90, "--alignment": ALIGNMENT,
                 "--runs": self.runs}
        return ["--app", *(str(item) for name, value in named.items() if name not in without for item in (name, value)),
                *map(str, extra)]

    def launch(self, *extra, **options):
        parser = camera_hud.build_parser()
        return camera_hud.AppLaunch(parser, parser.parse_args(self.arguments(*extra, **options)))

    def files(self):
        return sorted(entry.name for entry in self.runs.iterdir()) if self.runs.is_dir() else []

    def start(self, launch, **choice):
        """A press on Start, prepared on a thread of its own as the page does it: ``(config, refusal, stderr)``."""
        made, err = [], io.StringIO()
        with contextlib.redirect_stderr(err):
            thread = threading.Thread(target=lambda: made.append(launch.prepare({**CHOICE, **choice})))
            thread.start()
            thread.join(60)
        self.assertEqual(len(made), 1, "prepare neither returned nor may it raise")
        return *made[0], err.getvalue()

    def ended(self, exit_code=0, same=(True, True), kind="camera_hud_stage"):
        """A finished run's report as far as the app reads it back."""
        return {"report_kind": kind, "command": {"exit_code": exit_code},
                "window": {"headset": {"compositor_same": same[0], "server_same": same[1], "tracking_same": False}}}


class ScreenTests(LaunchCase):
    """What the launch screen is given, and that opening it does nothing."""

    def test_opening_the_app_writes_no_record_and_launches_nothing(self):
        with self.launches() as launched:
            launch = self.launch()
            launch.read()
            self.assertIsNone(launch.refusal(launch.read()))
        self.assertEqual((launched, self.files(), self.ledger()), ([], [], []))
        self.assertEqual((launch.note, launch.exit_code), ("", 0))

    def test_copies_offer_a_hundred_seconds_and_shared_pictures_up_to_the_open_run(self):
        for extra, seconds, usual in (((), [100], 0), (("--pictures", "copies"), [100], 0), (("--pictures", "copies-in-turn"), [100], 0),
                                      (("--pictures", "copies-in-room"), [100], 0), (("--pictures", "copies-by-box"), [100], 0),
                                      (("--pictures", "shared"), [100, 300, 600, 1800], 3),
                                      (("--pictures", "shared-shown", "--longest", "600"), [100, 300, 600], 2),
                                      (("--pictures", "vulkan"), [100, 300, 600, 1800], 3)):
            with self.subTest(extra=extra):
                (name, key, choices, default), *_ = self.launch(*extra).rows
                self.assertEqual((name, key, [value for _, _, value in choices], default),
                                 ("TIME", "seconds", seconds, usual))
                self.assertEqual(choices, words.time_choices(seconds[-1]))

    def test_the_colours_the_moves_the_names_and_what_the_model_knows(self):
        launch = self.launch()
        self.assertEqual(launch.rows[1:], (
            ("COLOURS", "one_colour", (("CYAN + WHITE", "sure and not sure", False), ("ALL CYAN", "one colour", True)), 0),
            ("MOVES", "glide", words.MOVES, 0),
            ("NAMES", "no_strength", (("CAT 87%", "how strong a match", False), ("CAT", "the name alone", True)), 0)))
        self.assertEqual([(name, value) for name, _, value in words.MOVES], [("SNAPPY", 0.5), ("SMOOTH", 1.0), ("DREAMY", 2.0)])
        self.assertEqual((launch.model, len(launch.knows), launch.knows[:2]), ("YOLOX-NANO", 80, ("person", "bicycle")))
        other = self.launch("--detector", "mobilenet-ssd")
        self.assertEqual(other.model, "MOBILENET-SSD")
        self.assertIn("couch", other.knows)  # The plain names, not the model's own ("sofa"), each once.
        self.assertEqual(len(set(other.knows)), len(other.knows))

    def test_the_runs_directory_is_the_checkouts_own_unless_named(self):
        self.assertEqual(self.launch(without=("--runs",)).runs, self.root / camera_hud.APP_RUNS)
        self.assertTrue((self.root / camera_hud.APP_RUNS).is_dir())

    def test_the_screen_says_when_steamvr_did_not_outlive_the_last_run(self):
        self.runs.mkdir()

        def saved(second, report):
            (self.runs / f"run-20261226T0000{second:02d}Z.json").write_text(
                report if isinstance(report, str) else json.dumps(report))
        for same, note in (((True, True), ""), ((False, True), words.AFTER_CRASH), ((True, False), words.AFTER_CRASH),
                           ((None, None), "")):
            with self.subTest(same=same):
                saved(10, self.ended(same=same))
                self.assertEqual(self.launch().note, note)
        saved(10, self.ended(same=(False, True)))
        # Newer files that say nothing about a run: broken, foreign, too long, a directory, a pipe nobody writes to.
        saved(11, "{")
        saved(12, "[" * 100_000)
        saved(13, self.ended(kind="something_else"))
        saved(14, "[]")
        saved(15, " " * camera_hud.MAX_SAVED_REPORT_BYTES + json.dumps(self.ended()))
        (self.runs / "run-20261226T000016Z.json").mkdir()
        os.mkfifo(self.runs / "run-20261226T000017Z.json")
        (self.runs / "run-20261226T000018Z-record.json").write_text(json.dumps(self.ended()))
        (self.runs / "run-later.json").write_text(json.dumps(self.ended()))
        self.assertEqual(self.launch().note, words.AFTER_CRASH)
        saved(19, {"report_kind": "camera_hud_stage", "window": None})  # The newest run says nothing: nothing is said.
        self.assertEqual(self.launch().note, "")

    def test_the_screen_says_when_the_last_run_left_no_report(self):
        self.runs.mkdir()

        def started(second, spent):
            path = app_start.record(self.runs, named=f"20261226T0000{second:02d}Z", seconds=100, manifest=self.path,
                                    layout=BOX_PANEL_CONFIG, **VIEW)
            if spent:
                run = self.run_scope(path, seconds=100, hud_config=BOX_PANEL_CONFIG, **VIEW)
                self.assertIs(run.permit(scope.HUD_OUTPUT, object()), True)
            return self.runs / path.name.replace("-record", "")
        started(10, spent=True).write_text(json.dumps(self.ended()))
        self.assertEqual(self.launch().note, "")
        started(11, spent=False)  # Cancelled before anything was launched.
        self.assertEqual(self.launch().note, "")
        lost = started(12, spent=True)
        started(13, spent=False)
        before = (self.files(), self.ledger())
        self.assertEqual(self.launch().note, words.AFTER_LOST)
        lost.write_text('{"report_kind": "camera_hud_st')  # The power went while it was written.
        self.assertEqual(self.launch().note, words.AFTER_LOST)
        lost.unlink()
        self.assertEqual((self.files(), self.ledger()), before)  # It only looks.
        started(14, spent=True).write_text(json.dumps(self.ended(same=(False, True))))
        self.assertEqual(self.launch().note, words.AFTER_CRASH)
        started(16, spent=False).write_text(json.dumps(self.ended(same=(None, None))))  # Ended by a signal before the launch.
        self.assertEqual(self.launch().note, words.AFTER_CRASH)
        (self.runs / "run-20261226T000015Z-record.json").write_text('{"run_id": "../../../m"}')  # No run id: no run.
        self.assertEqual(self.launch().note, words.AFTER_CRASH)

    def test_what_a_run_needs_is_asked_on_the_screen_or_set_by_the_app_and_never_taken_as_an_option(self):
        for extra, said in (
                (("--scope-record", "r.json"), "--app takes no --scope-record"),
                (("--next-record", "r.json"), "--app takes no --next-record"), (("--seconds", 60), "no --seconds"),
                (("--report", "r.json"), "no --report"), (("--window",), "no --window"), (("--step", "LIVE"), "no --step"),
                (("--watch-seconds", 30), "no --watch-seconds"), (("--hold-start", "go"), "no --hold-start"),
                (("--glide", 2), "no --glide"), (("--one-colour",), "no --one-colour"), (("--fps", 5), "no --fps"),
                (("--no-strength",), "no --no-strength"),
                (("--names-only",), "no --directions or --names-only"), (("--cue", "3:in_view"), "no --cue"),
                (("--allow-hud-output",), "no --allow-hud-output"), (("--camera",), "not allowed with"),
                (("--pictures", "none"), "invalid choice"),
                (("--longest", 300), "--longest must be 100..100 with --pictures copies"),
                (("--longest", 300, "--pictures", "copies-in-turn"), "--longest must be 100..100 with --pictures copies-in-turn"),
                (("--longest", 300, "--pictures", "copies-in-room"), "--longest must be 100..100 with --pictures copies-in-room"),
                (("--longest", 300, "--pictures", "copies-by-box"), "--longest must be 100..100 with --pictures copies-by-box"),
                (("--longest", 99), "--longest must be"),
                (("--longest", 1801, "--pictures", "shared"), "--longest must be 100..1800 with --pictures shared"),
                (("--longest", 1801, "--pictures", "vulkan"), "--longest must be 100..1800 with --pictures vulkan"),
                (("--layout", "fixed-edge-hud-v1"), "--layout must be the box panel's"),
                (("--region", "0,0,2,1"), "--region: "), (("--region", "all"), "--region: "),
                (("--rotation", 45), "invalid choice"),
                (("--alignment", "1,1,0,0"), "--alignment needs five numbers"),
                (("--manifest", self.out / "none.json"), "is not a file"),
                (("--runs", self.path), "cannot be made")):
            with self.subTest(extra=extra):
                self.assert_argument_error(self.arguments(*extra), said)
        for name in ("--manifest", "--region", "--rotation", "--alignment"):
            with self.subTest(without=name):
                self.assert_argument_error(self.arguments(without=(name,)), f"--app needs {name}")
        for extra in (("--runs", "."), ("--pictures", "shared"), ("--longest", 100)):
            with self.subTest(extra=extra):
                self.assert_argument_error(["--validate", *map(str, extra)], "belong to --app")
        self.assertEqual((self.files(), self.ledger()), ([], []))

    def assert_argument_error(self, arguments, said):
        with mock.patch("sightcircuit.hud.app_launch.run_launched", side_effect=AssertionError("the app opened")):
            code, printed, shown = hud_tests.run_main(arguments)
        self.assertEqual((code, printed), (2, None), shown[-300:])
        self.assertIn(said, shown)


class StartTests(LaunchCase):
    """A press on Start: its record, its checks and its run's configuration."""

    def test_a_press_writes_its_record_and_gives_the_run_that_the_record_is_for(self):
        launch = self.launch("--pictures", "shared")
        with mock.patch.object(signal, "signal", side_effect=AssertionError("only the main thread may")):
            config, refusal, shown = self.start(launch, seconds=300, one_colour=True, glide=2.0, no_strength=True)
        self.assertEqual((refusal, shown), (None, ""))
        record_path = self.runs / "run-20261227T080001Z-record.json"
        self.assertEqual((self.files(), self.ledger()), ([record_path.name], []))  # Written, and unspent.
        record = json.loads(record_path.read_text())
        self.assertEqual((record["step"], record["max_seconds"], record["approval"], record["presence_watch"]),
                         ("LIVE", 300, "app-start-20261227T080001Z", True))
        # What the screen shows and calls.
        self.assertEqual(config.notices, ("\n".join(confirmation.LAUNCH_NOTICE),))
        self.assertEqual((config.flow, config.plan_seconds, config.one_colour, config.ready, config.hold_start,
                          config.companion),
                         (camera_hud.display_guide.FLOW_LIVE, 300, True, None, None, None))
        self.assertEqual(config.worker_env, {"SIGHTCIRCUIT_PICTURES": "shared"})
        self.assertIsInstance(config.run_guard, run_guard.RunGuard)
        self.assertIsNone(config.run_guard.report())  # It watches nothing yet.
        self.assertIsNone(config.again(config.read_headset()))
        # What the run's own process is told, prepared there as it does it.
        parser = camera_hud.build_parser()
        args = parser.parse_args(config.spec["argv"])
        self.assertEqual((args.camera, args.step, args.seconds, args.glide, args.one_colour, args.no_strength, args.detector,
                          args.region, args.rotation, args.alignment, args.scope_record, args.manifest, args.report,
                          args.window, args.app),
                         (True, "LIVE", 300, 2.0, True, True, "yolox-nano", REGION, 90, ALIGNMENT, record_path, self.path, None,
                          False, False))
        run = camera_hud.prepare(parser, args)
        self.assertIsNone(run.make_scope().check())
        self.assertIs(run.make_scope().permit(scope.CAMERA_INPUT, object()), True)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        self.assertEqual(run.make_scope().check(), "scope_run_id_used")  # One press, one run.
        self.assertEqual(gates.claims(), scope_tests.ALL_CLOSED)

    def test_a_timed_look_around_is_five_seconds_and_no_other_windows_choice_changes(self):
        config, _, _ = self.start(self.launch())
        self.assertEqual((config.watch_seconds, camera_hud.display_guide.WATCH_SECONDS,
                          camera_hud.display_guide.DEFAULT_WATCH_SECONDS), (5, (10, 30), 10))

    def test_the_report_of_a_run_that_the_app_ended_itself_fits_its_schema(self):
        config, _, _ = self.start(self.launch())
        flows = camera_hud.display_guide
        said = dict(zip(run_guard.KEYS, (True, False, "display_error", 99.3)))
        block = {**dict.fromkeys(flows.WINDOW_KEYS), "started_ns": 1, "ended_by": "display_error", flows.RUN_GUARD: said}
        ended = dict(config.unstarted("sdk_error"), status="cancelled", reason="display_error")
        self.assertEqual((config.finish(ended, block, None)["reason"], config.finish(ended, block, None)["window"][flows.RUN_GUARD]),
                         ("display_error", said))
        text = {**block, flows.RUN_GUARD: {**said, "ended_run": "[dpu error]DSI-35 vblank timeout"}}  # Never the journal's.
        refused = config.finish(ended, text, None)
        self.assertEqual(refused["reason"], "camera_hud_report_field_invalid:report.window.run_guard.ended_run")
        self.assertNotIn("vblank", json.dumps(refused))

    def test_two_presses_are_two_records_two_reports_and_the_highest_exit_code(self):
        launch = self.launch()
        launch.read()
        configs = []
        for exit_code in (1, 0):
            config, refusal, shown = self.start(launch)
            self.assertIsNone(refusal, shown)
            configs.append(config)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertIs(config.after(self.ended(exit_code)), True)
            self.assertEqual(out.getvalue(), "")  # An app opened by its icon has nobody to print to.
        self.assertEqual(self.files(), [f"run-20261227T08000{number}Z{part}.json"
                                        for number in (1, 2) for part in ("-record", "")])
        records = [json.loads((self.runs / f"run-20261227T08000{number}Z-record.json").read_text()) for number in (1, 2)]
        self.assertNotEqual(records[0]["run_id"], records[1]["run_id"])
        self.assertNotEqual(configs[0].spec, configs[1].spec)
        for number, code in ((1, 1), (2, 0)):
            saved = json.loads((self.runs / f"run-20261227T08000{number}Z.json").read_text())
            self.assertEqual(saved["command"], {"exit_code": code, "report_saved_by_operator": True})
        self.assertEqual(launch.exit_code, 1)

    def test_a_report_that_cannot_be_saved_is_said_and_counts(self):
        launch = self.launch()
        config, _, _ = self.start(launch)
        (self.runs / "run-20261227T080001Z.json").write_text("{}")
        report, err = self.ended(), io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertIs(config.after(report), False)
        self.assertEqual((report["command"], launch.exit_code), ({"exit_code": 1, "report_saved_by_operator": False}, 1))
        said, _, kept = err.getvalue().partition("\n")
        self.assertIn("Report not written", said)
        self.assertEqual(json.loads(kept), report)  # Not lost: the icon's log has it.

    def test_the_note_follows_the_runs_of_this_app(self):
        launch = self.launch()
        for same, spent, note in (((False, True), True, words.AFTER_CRASH), ((None, None), False, words.AFTER_CRASH),
                                  ((True, True), True, "")):
            config, _, _ = self.start(launch)
            if spent:  # The second one ended before anything was launched, and hides nothing.
                record = max(self.runs.glob("run-*-record.json"))
                run = self.run_scope(record, seconds=100, hud_config=BOX_PANEL_CONFIG, **VIEW)
                self.assertIs(run.permit(scope.HUD_OUTPUT, object()), True)
            config.after(self.ended(same=same))
            self.assertEqual(launch.note, note)

    def test_only_what_the_screen_offers_is_prepared_and_never_a_longer_run_with_copies(self):
        launch = self.launch()
        for choice in ({"seconds": 300}, {"seconds": 101}, {"seconds": "100"}, {"glide": 3.0}, {"one_colour": "yes"},
                       {"no_strength": None}):
            with self.subTest(choice=choice):
                config, refusal, shown = self.start(launch, **choice)
                self.assertEqual((config, refusal), (None, "next_run_not_prepared"))
                self.assertIn("is not on the launch screen", shown)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(launch.prepare({}), (None, "next_run_not_prepared"))
        self.assertEqual(self.files(), [])
        config, _, _ = self.start(launch)
        self.assertEqual((config.plan_seconds, config.worker_env), (100, {"SIGHTCIRCUIT_PICTURES": "copies"}))
        said = camera_hud.build_parser().parse_args(config.spec["argv"])  # What the screen starts with.
        self.assertEqual((said.glide, said.one_colour, said.no_strength), (0.5, False, False))

    def test_whatever_is_in_the_way_is_a_name_and_the_detail_is_on_the_terminal(self):
        def failing(target, name, error):
            return mock.patch.object(target, name, side_effect=error)
        launch = self.launch("--pictures", "shared")
        cases = (
            ("scope_ledger_unavailable", mock.patch.object(scope, "_consume_would_refuse",
                                                           return_value="scope_ledger_unavailable")),
            ("next_run_not_prepared", failing(app_start, "record", OSError("no space left"))),
            ("next_run_not_prepared", failing(camera_hud, "prepare", SystemExit(2))),
            ("next_run_not_prepared", failing(camera_hud, "window_config", RuntimeError("anything"))),
            ("contract_digest_mismatch", mock.patch.object(camera_hud.camera_helper, "described_contract_digest",
                                                           return_value=(None, "it states none"))),
            ("helper_digest_mismatch", mock.patch.object(camera_hud.camera_helper, "helper_digest", return_value="0" * 64)),
            ("presence_watcher_range_too_short", mock.patch.object(camera_hud.presence, "described_seconds_range",
                                                                   return_value=((1, 120), "1 to 120"))))
        for expected, patched in cases:
            with self.subTest(expected=expected), patched:
                config, refusal, shown = self.start(launch, seconds=1800)
                self.assertEqual((config, refusal), (None, expected), shown)
                self.assertIn(f"Start refused ({expected})", shown)
                self.assertNotIn("Traceback", shown)
                self.assertNotIn("usage:", shown)
        self.assertEqual((self.ledger(), launch.exit_code), ([], 0))  # Nothing was spent.

    def test_a_checkout_that_changed_gets_no_record(self):
        launch = self.launch()
        (self.root / "README.md").write_text("Edited\n")
        self.assertEqual(self.start(launch)[:2], (None, "scope_manifest_not_verified"))
        self.assertEqual(self.files(), [])

    def test_a_second_press_within_the_second_refuses_and_replaces_nothing(self):
        launch = self.launch()
        with mock.patch.object(app_start, "stamp", return_value="20261227T080000Z"):
            self.assertIsNone(self.start(launch)[1])
            before = (self.runs / "run-20261227T080000Z-record.json").read_bytes()
            self.assertEqual(self.start(launch)[:2], (None, "scope_record_path_invalid"))
            (self.runs / "run-20261227T080000Z.json").write_text("{}")
            self.assertEqual(self.start(launch)[:2], (None, "report_place_taken"))
        self.assertEqual((self.runs / "run-20261227T080000Z-record.json").read_bytes(), before)

    def test_what_keeps_start_from_going_on(self):
        restarted, hot = reading(compositor="99-1"), reading(throttled=True)
        cases = (("steamvr_restarted", "steamvr_restarted", restarted), ("headset_throttled", "headset_throttled", hot),
                 (None, None, reading(charger_online=False)), (None, None, reading()),
                 (None, "steamvr_not_read", None), (None, None, reading(server="12-100 14-7")))
        launch = self.launch()
        launch.read()
        for first, _, now in cases:
            self.assertEqual(launch.refusal(now), first, now)
        config, _, _ = self.start(launch)
        config.after(self.ended())
        for _, later, now in cases:
            self.assertEqual((launch.refusal(now), config.again(now, False)), (later, later), now)

    def test_after_a_run_with_a_display_error_start_rests_for_two_minutes_and_nothing_else_does(self):
        launch, clock = self.launch(), mock.Mock(return_value=1000.0)
        launch.read()

        def ended(noticed, ended_run):
            report = self.ended()
            report["window"]["run_guard"] = dict(zip(run_guard.KEYS, (True, True, noticed, 38.4, ended_run)))
            return report
        with mock.patch.object(camera_hud.time, "monotonic", clock), contextlib.redirect_stderr(io.StringIO()):
            for report in (self.ended(), ended(None, None), ended("memory", "memory"), {"command": {"exit_code": 0}},
                           {**self.ended(), "window": "display_error"}):
                launch.after(self.runs / "run-x.json", report)
                self.assertEqual((launch.rests(), launch.refusal(reading())), (0, None))
            for ended_run in ("display_error", None):  # Also where the run was at its end already.
                launch.after(self.runs / "run-x.json", ended("display_error", ended_run))
                self.assertEqual((launch.rests(), camera_hud.APP_RESTS_SECONDS), (120, 120))
                self.assertEqual(launch.refusal(reading()), "display_rests")
                self.assertIsNone(launch.again(reading(), True))  # The launch screen can be gone back to.
                self.assertEqual(launch.refusal(reading(compositor="99-1")), "steamvr_restarted")
                clock.return_value += 119.9
                self.assertEqual(launch.refusal(reading()), "display_rests")
                for later in (0.1, 1, 3_000):
                    clock.return_value += later
                    self.assertEqual((launch.rests(), launch.refusal(reading())), (0, None))

    def test_the_rest_counts_from_the_error_and_the_page_after_the_run_leads_back_during_it(self):
        launch, clock = self.launch(), mock.Mock(return_value=1000.0)
        launch.read()
        config, _, _ = self.start(launch)
        config.run_guard.started_ns, config.run_guard.journal = 0, mock.Mock(error=True, followed=True)
        with mock.patch.object(camera_hud.time, "monotonic", clock), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(config.run_guard.look(7_000_000_000), "display_error")
            clock.return_value += 50  # So long the wearer leaves the page's question unanswered.
            report = self.ended()
            report["window"]["run_guard"] = config.run_guard.report()
            config.after(report)
            self.assertEqual(launch.rests(), camera_hud.APP_RESTS_SECONDS - 50)
            self.assertEqual(launch.refusal(reading()), "display_rests")
            # What the page asks before it offers PLAY AGAIN knows nothing of the rest: the launch screen waits for it.
            self.assertEqual((config.again(reading(), True), config.again(reading(), False)), (None, None))
            clock.return_value += camera_hud.APP_RESTS_SECONDS
            self.assertEqual((launch.rests(), launch.refusal(reading())), (0, None))

    def test_steamvr_not_found_as_the_app_opened_does_not_hold_the_first_start_but_a_later_one(self):
        self.now = reading(compositor="", throttled=None)
        launch = self.launch()
        self.assertIsNone(launch.refusal(launch.read()))
        self.assertEqual(launch.refusal(reading(compositor="", throttled=True)), "headset_throttled")
        launch.after(self.runs / "run-x.json", self.ended())
        self.assertEqual(launch.refusal(launch.read()), "steamvr_not_read")
        found = self.launch()  # Found before the first run: it is judged against that.
        found.read()
        self.assertIsNone(found.refusal(reading()))
        self.assertEqual(found.refusal(reading(compositor="99-1")), "steamvr_restarted")


class MainTests(LaunchCase):
    """``camera_hud --app``."""

    def test_the_exit_code_is_the_highest_of_the_runs(self):
        # A code that is no run's own (2 and 3 are the app's) counts as 1.
        for codes, highest in (((), 0), ((0,), 0), ((0, 1), 1), ((130, 0), 130), ((3, 0), 1), ((2,), 1)):
            def app(launch, codes=codes):
                for code in codes:
                    self.assertIs(self.start(launch)[0].after(self.ended(code)), True)
            with self.subTest(codes=codes), \
                    mock.patch("sightcircuit.hud.app_launch.run_launched", side_effect=app) as opened:
                self.assertEqual(camera_hud.main(self.arguments()), highest)
                self.assertIsInstance(opened.call_args.args[0], camera_hud.AppLaunch)

    def opened(self, app=None, **environment):
        """``main`` with the page replaced by ``app``: ``(exit code, stdout, stderr)``."""
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sightcircuit.hud.app_launch.run_launched", side_effect=app), \
                mock.patch.dict(os.environ, environment), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = camera_hud.main(self.arguments())
        return code, out.getvalue(), err.getvalue()

    def test_one_app_at_a_time_and_no_process_it_starts_keeps_the_lock(self):
        started, second = [], []

        def app(_launch):
            started.append(subprocess.Popen([sys.executable, "-c", "input()"], stdin=subprocess.PIPE, close_fds=False))
            second.append(self.opened(lambda _: self.fail("a second app opened")))
        self.assertEqual(self.opened(app), (0, "", ""))
        try:
            self.assertEqual(second, [(camera_hud.APP_ALREADY_OPEN, "", "SightCircuit is already open.\n")])
            self.assertIsNone(started[0].poll())  # Still there, and the lock is free again.
            self.assertEqual(self.opened(), (0, "", ""))
        finally:
            started[0].communicate(b"\n")

    def test_the_lock_is_of_the_checkout_and_goes_with_a_killed_app(self):
        lock = self.root / camera_hud.APP_LOCK
        lock.parent.mkdir(parents=True, exist_ok=True)
        holder = subprocess.Popen([sys.executable, "-c", "import fcntl, sys\nf = open(sys.argv[1], 'a')\n"
                                   "fcntl.flock(f, fcntl.LOCK_EX)\nprint('held', flush=True)\ninput()", str(lock)],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.addCleanup(holder.stdin.close)
        self.addCleanup(holder.stdout.close)
        self.addCleanup(holder.wait)
        self.addCleanup(holder.kill)
        self.assertEqual(holder.stdout.readline(), b"held\n")
        self.assertEqual(self.opened()[0], 3)
        self.assertEqual(self.files(), [])
        holder.kill()
        holder.wait()
        self.assertEqual(self.opened()[0], 0)

    def test_a_lock_file_that_cannot_be_used_is_a_refusal(self):
        (self.root / camera_hud.APP_LOCK).mkdir(parents=True)
        code, printed, shown = self.opened(lambda _: self.fail("the app opened"))
        self.assertEqual((code, printed, shown.count("\n")), (camera_hud.APP_NOT_OPENED, "", 1), shown)
        self.assertIn("app.lock cannot be locked", shown)

    def test_a_page_that_cannot_open_is_one_line_and_exit_code_two(self):
        for said, app, around in (("there is no display", None, mock.patch.dict(
                                       os.environ, {"DISPLAY": "", "WAYLAND_DISPLAY": "", "QT_QPA_PLATFORM": ""})),
                                  ("ImportError: No module", ImportError("No module named 'PySide6'"),
                                   contextlib.nullcontext()),
                                  ("RuntimeError: two lines", RuntimeError("two\nlines"), contextlib.nullcontext())):
            with self.subTest(said=said), around:
                code, printed, shown = self.opened(app)
                self.assertEqual((code, printed, shown.count("\n")), (2, "", 1), shown)
                self.assertIn(said, shown)
                self.assertNotIn("Traceback", shown)
        self.assertEqual(self.opened(), (0, "", ""))  # Nothing kept the lock.

    def test_the_runs_own_process_never_opens_the_app(self):
        out = io.StringIO()
        with mock.patch.object(camera_hud.window_worker, "worker_handshake", return_value="token"), \
                mock.patch.object(camera_hud, "AppLaunch", side_effect=AssertionError("the app opened")):
            code = camera_hud.window_worker_main(None, io.StringIO(json.dumps({"argv": self.arguments()}) + "\n"), out)
        self.assertEqual((code, json.loads(out.getvalue())["report"]["reason"]), (1, "window_worker_arguments_invalid"))


class WordTests(unittest.TestCase):
    def test_every_name_start_can_be_refused_by_has_words(self):
        for name in ("scope_manifest_not_verified", "scope_record_path_invalid", "steamvr_restarted", "steamvr_not_read",
                     "headset_throttled", "display_rests", "helper_digest_mismatch", "presence_watcher_range_too_short"):
            with self.subTest(name=name):
                said = words.start_refused(name)
                self.assertNotEqual(said, words.own_start(" ".join(words.UNKNOWN)))
                self.assertNotIn(name, said)


if __name__ == "__main__":
    unittest.main()
