"""Pin the CI layout that keeps the GitHub Actions minutes down (2026-11-07).

checks.yml (x86_64) runs on every pull request and main push; arm64.yml on
main pushes and on demand only; a newer push cancels a pull request's
superseded run. A documentation-only change skips both and runs docs.yml,
which checks links, compatibility anchors and generated summaries. The three workflows must agree on what
"documentation-only" means, and no path on that list may be an input to a test
module (other than the documentation validators' tests, which docs.yml runs), or a
documentation change could break a test that CI never ran. The no-skip lists
in check-jobs.yml must name modules that exist, or a renamed module would
leave its gate vacuous.
"""
from pathlib import Path
from fnmatch import fnmatchcase
import json
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github/workflows"
# Fixture strings in these modules name a documentation path without reading the document.
FIXTURE_MENTIONS = {("test_frame_agent.py", "docs/status.md")}
# These exercise temporary documentation fixtures and run on the documentation
# route as well as in the full suite; mentioning a docs path cannot bypass them.
DOCUMENTATION_TESTS = {"test_generate_status.py", "test_check_docs.py"}
CANONICAL_COMMAND_INPUTS = {
    "docs/guides/camera-hud.md", "docs/guides/camera-hud-steps.md",
    "docs/guides/hud-checkpoint.md", "docs/reference/capture-provider.md",
    "docs/reference/hud-development.md", "docs/reference/hud-candidates.md",
    "docs/reference/pipeline.md",
}


def quoted_lists(text, key):
    """Every list of single-quoted items that follows a ``key:`` line, in file order."""
    lines = text.splitlines()
    lists = []
    for number, line in enumerate(lines):
        match = re.fullmatch(r"(\s*)" + re.escape(key) + r":\s*", line)
        if not match:
            continue
        indent = len(match.group(1))
        items = []
        for following in lines[number + 1:]:
            item = re.fullmatch(r"(\s*)- '([^']+)'\s*(#.*)?", following)
            if item and len(item.group(1)) > indent:
                items.append(item.group(2))
            elif following.strip() and not following.lstrip().startswith("#"):
                break
        lists.append(items)
    return lists


class DocumentationOnlyPaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checks = (WORKFLOWS / "checks.yml").read_text()
        cls.arm64 = (WORKFLOWS / "arm64.yml").read_text()
        cls.docs = (WORKFLOWS / "docs.yml").read_text()
        cls.reference = quoted_lists(cls.docs, "paths")[0]

    def test_the_three_workflows_agree_on_the_list(self):
        ignored = quoted_lists(self.checks, "paths-ignore") + quoted_lists(self.arm64, "paths-ignore")
        checked = quoted_lists(self.docs, "paths")
        self.assertEqual(len(ignored), 3)  # checks.yml push and pull_request, arm64.yml push
        self.assertEqual(len(checked), 2)  # docs.yml push and pull_request
        self.assertGreater(len(self.reference), 0)
        self.assertEqual(len(set(self.reference)), len(self.reference))
        for found in ignored + checked:
            self.assertEqual(found, self.reference)

    def test_the_generated_summaries_and_their_inputs_are_on_the_list(self):
        for path in ("docs/evidence/**", "docs/status.md", "docs/status-data.json", "docs/architecture.md"):
            self.assertIn(path, self.reference)

    def test_no_test_module_reads_a_documentation_only_path(self):
        entries = [entry.removesuffix("/**") for entry in self.reference if entry.startswith("docs/")]
        for module in sorted(ROOT.glob("tests/test_*.py")):
            if module.name in DOCUMENTATION_TESTS | {Path(__file__).name}:
                continue
            text = module.read_text()
            for entry in entries:
                if (module.name, entry) in FIXTURE_MENTIONS:
                    continue
                with self.subTest(module=module.name, path=entry):
                    self.assertNotIn(entry, text, f"{module.name} names {entry}, which CI treats as documentation-only")
                    if entry.endswith(".md") and 'ROOT / "docs"' in text:
                        self.assertNotIn(f'"{entry.removeprefix("docs/")}"', text,
                                         f"{module.name} reads {entry} relative to the docs directory")

    def test_canonical_command_documents_keep_the_full_suite(self):
        for path in CANONICAL_COMMAND_INPUTS:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())
                self.assertFalse(any(fnmatchcase(path, pattern) for pattern in self.reference),
                                 f"{path} must run its application command-contract tests")

    def test_both_routes_run_the_documentation_validators(self):
        shared = (WORKFLOWS / "check-jobs.yml").read_text()
        for workflow in (self.docs, shared):
            self.assertRegex(workflow, r"python3? scripts/check_docs\.py(?:\n|$)")
            self.assertRegex(workflow, r"python3? scripts/generate_status\.py --check(?:\n|$)")
        for module in DOCUMENTATION_TESTS:
            self.assertIn(f"-p {module} -v", self.docs)

    def test_new_history_and_reader_guides_use_the_documentation_route(self):
        for path in ("docs/history/README.md", "docs/history/work-order-completions.md", "docs/glossary.md",
                     "docs/legacy-anchors.json",
                     "docs/guides/replay.md", "docs/guides/mirror-recognition.md",
                     "docs/reference/overlay.md"):  # frame-sessions.md is read by a runner test
            with self.subTest(path=path):
                self.assertTrue(any(fnmatchcase(path, pattern) for pattern in self.reference))

    def test_completion_notes_take_the_documentation_route_and_the_work_order_keeps_the_full_suite(self):
        # Work-order bookkeeping after a merge is an editorial change on the documentation route; the work order
        # itself holds procedures, runnable examples and gates, so a change to it runs the full suite.
        def routed(path):
            return any(fnmatchcase(path, pattern) for pattern in self.reference)

        self.assertTrue((ROOT / "docs/history/work-order-completions.md").is_file(), "the completion notes are missing")
        self.assertTrue(routed("docs/history/work-order-completions.md"),
                        "the completion notes must take the documentation route")
        self.assertFalse(routed("docs/live-capture.md"), "the work order must run the full suite")
        current = (ROOT / "docs/live-capture.md").read_text().split("\n## ", 2)[1]  # The current work order.
        self.assertTrue(current.startswith("Current work order\n"))
        self.assertIn("(history/work-order-completions.md)", current,
                      "the current work order must link the completion notes")


class Triggers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {name: (WORKFLOWS / name).read_text() for name in ("checks.yml", "arm64.yml", "docs.yml")}

    def test_arm64_runs_on_main_pushes_and_on_demand_only(self):
        triggers = self.texts["arm64.yml"].split("\njobs:", 1)[0]
        self.assertIn("\n  push:\n    branches: [main]\n", triggers)
        self.assertIn("\n  workflow_dispatch:\n", triggers)
        self.assertNotIn("pull_request", triggers)

    def test_x86_64_runs_on_pull_requests(self):
        triggers = self.texts["checks.yml"].split("\njobs:", 1)[0]
        self.assertIn("\n  pull_request:\n", triggers)
        self.assertIn("\n  push:\n    branches: [main]\n", triggers)

    def test_every_workflow_cancels_a_superseded_run(self):
        for name, text in self.texts.items():
            with self.subTest(workflow=name):
                self.assertIn("\nconcurrency:\n", text)
                self.assertIn("cancel-in-progress: true", text)

    def test_the_architecture_workflows_share_the_check_jobs(self):
        for name in ("checks.yml", "arm64.yml"):
            self.assertIn("uses: ./.github/workflows/check-jobs.yml", self.texts[name])


class NoSkipLists(unittest.TestCase):
    def test_shared_jobs_keep_the_four_job_layout(self):
        text = (WORKFLOWS / "check-jobs.yml").read_text().split("\njobs:\n", 1)[1]
        self.assertEqual(re.findall(r"(?m)^  ([\w-]+):$", text), ["native", "decoder", "replay", "replay-pacing"])

    def test_every_shared_job_has_a_limit_and_the_native_job_has_room_for_a_slow_mirror(self):
        # Without ``timeout-minutes`` a job may run for GitHub's default six hours, so none may lose its limit. The
        # native job's is 40 minutes: a slow mirror took the Vulkan install step to 545 s and 437 s (2026-12-04),
        # the rest of that job takes 1254 s since 2026-12-28, and at 20 minutes the limit ended one job in mid-suite and
        # another during cleanup after its suite had passed. The replay job's is above the suite's time budget.
        text = (WORKFLOWS / "check-jobs.yml").read_text().split("\njobs:\n", 1)[1]
        jobs = re.split(r"(?m)^  ([\w-]+):\n", text)[1:]
        limits = {name: re.findall(r"(?m)^    timeout-minutes: (\d+)$", body) for name, body in zip(jobs[::2], jobs[1::2])}
        self.assertEqual(set(limits), {"native", "decoder", "replay", "replay-pacing"})
        for name, found in limits.items():
            with self.subTest(job=name):
                self.assertEqual(len(found), 1, "each shared job states exactly one limit")
        self.assertEqual(limits["native"], ["40"])
        budget = json.loads((ROOT / "tests/time_budget.json").read_text())["total_seconds"]
        self.assertGreater(int(limits["replay"][0]) * 60, budget)

    def test_the_decoder_job_runs_the_minimal_environments_contract_with_no_skip(self):
        # Lane T3: the tests that pass with requirements-replay.lock (PyAV) and not without it run in a job of their
        # own, set up with that lock alone, under the no-skip runner, so a missing PyAV fails the job; the replay job
        # no longer runs a second, decoder-only discovery of the whole suite.
        text = (WORKFLOWS / "check-jobs.yml").read_text().split("\njobs:\n", 1)[1]
        decoder = text.split("\n  decoder:\n", 1)[1].split("\n  replay:\n", 1)[0]
        replay = text.split("\n  replay:\n", 1)[1].split("\n  replay-pacing:\n", 1)[0]
        steps = re.split(r"(?m)^      - ", decoder)
        setups = [number for number, step in enumerate(steps) if "run: bash scripts/setup_" in step]
        self.assertEqual([steps[number].split("run: bash ", 1)[1].split()[0] for number in setups],
                         ["scripts/setup_replay.sh"])
        (run,) = [number for number, step in enumerate(steps) if "run_tests_no_skips.py" in step]
        self.assertGreater(run, setups[0])
        self.assertRegex(steps[run], r"run: \.venv-replay/bin/python scripts/run_tests_no_skips\.py "
                                     r"tests/test_replay_decode_check\.py tests/test_recording_growth_check\.py\s*$")
        self.assertNotIn("--all", steps[run])
        self.assertNotIn("unittest discover", replay)
        self.assertNotIn("unittest discover", decoder)

    def test_every_pinned_module_exists(self):
        text = (WORKFLOWS / "check-jobs.yml").read_text()
        pinned = sorted(set(re.findall(r"tests/test_[a-z0-9_]+\.py", text)))
        self.assertGreater(len(pinned), 40)
        for module in pinned:
            with self.subTest(module=module):
                self.assertTrue((ROOT / module).is_file(), f"{module} is pinned in check-jobs.yml but absent")

    def test_both_budgeted_runs_write_their_module_times_and_upload_them_whatever_the_result(self):
        # Lane T1: a reviewer can compare two runs' module times; a failed or over-budget run is the one that matters.
        text = (WORKFLOWS / "check-jobs.yml").read_text().split("\njobs:\n", 1)[1]
        native = text.split("\n  decoder:\n", 1)[0]
        replay = text.split("\n  replay:\n", 1)[1].split("\n  replay-pacing:\n", 1)[0]
        for job, section in (("native", native), ("replay", replay)):
            with self.subTest(job=job):
                steps = re.split(r"(?m)^      - ", section)
                (run,) = [number for number, step in enumerate(steps) if "--budget tests/time_budget.json" in step]
                self.assertIn(f"--durations test-durations/{job}.json", steps[run])
                uploads = [number for number, step in enumerate(steps)
                           if "actions/upload-artifact@" in step and f"path: test-durations/{job}.json" in step]
                self.assertEqual(len(uploads), 1, f"the {job} job does not upload its module times once")
                upload = steps[uploads[0]]
                self.assertGreater(uploads[0], run)
                self.assertIn("if: always()", upload)
                self.assertIn(f"name: test-durations-${{{{ inputs.runner }}}}-{job}-${{{{ github.sha }}}}", upload)

    def test_the_core_file_abort_proof_runs_alone_before_the_suite_and_cannot_skip(self):
        # tests/test_coredump_abort.py proves nothing after any test applied the protection in the same interpreter
        # (the hard core limit is then 0): it must run first, alone, with a core pattern it can see and an unlimited
        # limit, and be named on a no-skip run so that a skip fails the job.
        native = (WORKFLOWS / "check-jobs.yml").read_text().split("\n  replay:\n", 1)[0]
        steps = re.split(r"(?m)^      - ", native)
        index = next((number for number, step in enumerate(steps) if "tests/test_coredump_abort.py" in step), None)
        self.assertIsNotNone(index, "the step that runs tests/test_coredump_abort.py alone is gone")
        step = steps[index]
        self.assertIn("sudo sysctl -w kernel.core_pattern=", step)
        self.assertIn("ulimit -c unlimited", step)
        self.assertRegex(step, r"python3 scripts/run_tests_no_skips\.py tests/test_coredump_abort\.py\s*$")
        self.assertNotIn("--all", step)
        suite = next(number for number, step in enumerate(steps) if "run_tests_no_skips.py --all" in step)
        self.assertLess(index, suite, "the abort proof must run before the suite")


@unittest.skipUnless(shutil.which("git") and shutil.which("bash") and shutil.which("xargs"), "git, bash and xargs required")
class ShellSyntaxCheck(unittest.TestCase):
    """The native job's shell syntax step, run as written in check-jobs.yml.

    ``bash -n a.sh b.sh`` parses only ``a.sh`` and passes ``b.sh`` to it as an argument, so a step that named eight
    scripts in one call checked one of them. The step now takes every tracked ``*.sh`` from git and runs ``bash -n``
    on each, stopping at the first that fails and naming it."""

    @classmethod
    def setUpClass(cls):
        native = (WORKFLOWS / "check-jobs.yml").read_text().split("\n  replay:\n", 1)[0]
        step = next((step for step in re.split(r"(?m)^      - ", native) if step.startswith("name: Check shell syntax")), None)
        if step is None:
            raise AssertionError("the native job's shell syntax step is gone")
        block = re.search(r"(?m)^        run: \|\n((?:          .*\n?)+)", step)
        if block is None:
            raise AssertionError("the shell syntax step's command is not a run: | block")
        cls.command = "\n".join(line[10:] for line in block.group(1).splitlines())

    def run_check(self, cwd):
        return subprocess.run(["bash", "-c", self.command], cwd=cwd, capture_output=True, text=True, timeout=60)

    def repository(self, directory, scripts):
        subprocess.run(["git", "init", "-q", directory], check=True)
        for name, text in scripts.items():
            (Path(directory) / name).write_text(text)
        subprocess.run(["git", "-C", directory, "add", *scripts], check=True)

    def test_a_malformed_second_script_fails_the_check_by_name(self):
        good, bad = "#!/usr/bin/env bash\necho fine\n", "#!/usr/bin/env bash\nif then\n"
        with tempfile.TemporaryDirectory() as directory:
            self.repository(directory, {"a.sh": good, "b.sh": bad})
            # The old step's blind spot, on these two files: one bash -n call parses only the first.
            old = subprocess.run(["bash", "-n", "a.sh", "b.sh"], cwd=directory, capture_output=True, timeout=60)
            self.assertEqual(old.returncode, 0)
            result = self.run_check(directory)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("bash -n failed: b.sh", result.stderr)
            (Path(directory) / "b.sh").write_text(good)
            self.assertEqual(self.run_check(directory).returncode, 0)

    def test_a_repository_without_a_tracked_script_fails_rather_than_passing_vacuously(self):
        with tempfile.TemporaryDirectory() as directory:
            self.repository(directory, {"notes.txt": "no script here\n"})
            self.assertNotEqual(self.run_check(directory).returncode, 0)

    def test_every_tracked_script_of_this_checkout_passes(self):
        tracked = subprocess.run(["git", "ls-files", "*.sh"], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertGreaterEqual(len(tracked.stdout.split()), 16)
        result = self.run_check(ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
