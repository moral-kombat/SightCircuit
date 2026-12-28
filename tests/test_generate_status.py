"""Behavioral checks for evidence integrity and generated-summary maintenance."""
from __future__ import annotations

import contextlib
import copy
import io
import json
from pathlib import Path
import re
import tempfile
import unittest

from scripts import generate_status


class EvidenceGenerationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        evidence = self.root / "docs/evidence"
        evidence.mkdir(parents=True)
        self.index = {"schema_version": 1, "entries": [
            {"id": "E1", "title": "A reported failure", "file": "e001.md",
             "kind": "device_report", "reconstructed": False},
            {"id": "E2", "title": "An offline check", "file": "e002.md",
             "kind": "offline", "reconstructed": False},
        ]}
        self.data = {"schema_version": 1, "review_date": "2026-10-31",
                     "status_summary": ["**So far:** it failed ([E1](evidence/e001.md))."],
                     "capabilities": [{"capability": "An area", "state": "Blocked",
                                       "evidence": "[E1](#e1-a-reported-failure)"}],
                     "capability_groups": [{"title": "Active POC", "capabilities": ["An area"]}],
                     "architecture_capabilities": ["An area"],
                     "current_account": {"reviewed": "2026-11-01", "active_input": "a camera.",
                                         "display": "a panel.",
                                         "last_device_outcome": {"evidence": "E1", "date": "2026-10-30",
                                                                 "summary": "it failed."},
                                         "open_rows": ["G8", "G9"], "open_rows_status": "none met",
                                         "stopped": "everything shown."}}
        for entry in self.index["entries"]:
            (evidence / entry["file"]).write_text(f"# {entry['id']}: {entry['title']}\n\nUnknown revision.\n")
        (self.root / "docs/architecture.md").write_text(
            "# Untouched before\n\n<!-- BEGIN current-account: old -->\nold\n<!-- END current-account -->\n\n"
            "<!-- BEGIN progress-summary: old -->\nold\n"
            "<!-- END progress-summary -->\n\n## Untouched after\n")
        (self.root / "README.md").write_text(
            "# Readme before\n\n<!-- BEGIN current-account: old -->\nold\n<!-- END current-account -->\n\n"
            "## Readme after\n")
        (self.root / "docs/live-capture.md").write_text(
            "# Work order\n\n| Gate | Pass | State |\n| --- | --- | --- |\n| G7. presence | x | Met on 2026-11-28 |\n"
            "| G8. coexistence | x | Not run |\n| G9. expiry | x | Not run |\n| G10. combined | x | Not run |\n")
        (self.root / "docs/status.md").write_text("old status\n")
        (evidence / "README.md").write_text(
            "# Evidence guidance before\n\n<!-- BEGIN evidence-catalog: old -->\nold\n"
            "<!-- END evidence-catalog -->\n\n## Maintenance after\n")
        self.write_sources()

    def write_sources(self):
        (self.root / "docs/evidence/index.json").write_text(json.dumps(self.index))
        (self.root / "docs/status-data.json").write_text(json.dumps(self.data))

    def test_check_detects_stale_outputs_and_generation_is_repeatable(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(generate_status.main(["--root", str(self.root), "--check"]), 1)
            self.assertEqual(generate_status.main(["--root", str(self.root)]), 0)
            first = {path: path.read_bytes() for path in generate_status.generated_files(self.root)}
            self.assertEqual(generate_status.main(["--root", str(self.root), "--check"]), 0)
            self.assertEqual(generate_status.main(["--root", str(self.root)]), 0)
        self.assertEqual(first, {path: path.read_bytes() for path in first})
        architecture = (self.root / "docs/architecture.md").read_text()
        self.assertTrue(architecture.startswith("# Untouched before\n\n"))
        self.assertTrue(architecture.endswith("\n\n## Untouched after\n"))
        self.assertIn("](status.md#e1-a-reported-failure)", architecture)
        catalog = (self.root / "docs/evidence/README.md").read_text()
        self.assertTrue(catalog.startswith("# Evidence guidance before\n\n"))
        self.assertTrue(catalog.endswith("\n\n## Maintenance after\n"))

    def test_the_current_account_is_written_into_the_readme_and_the_architecture_and_checked(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(generate_status.main(["--root", str(self.root)]), 0)
            self.assertEqual(generate_status.main(["--root", str(self.root), "--check"]), 0)
        readme = (self.root / "README.md").read_text()
        architecture = (self.root / "docs/architecture.md").read_text()
        self.assertTrue(readme.startswith("# Readme before\n\n") and readme.endswith("\n\n## Readme after\n"))
        self.assertTrue(architecture.startswith("# Untouched before\n\n"))

        def block(text):
            return text[text.index(generate_status.ACCOUNT_START):text.index(generate_status.ACCOUNT_END)]
        # The same account in both, each with its own links: from the root into docs/, and from inside docs/.
        self.assertEqual(block(readme).replace("](docs/", "]("), block(architecture))
        for text in ("**Active input:** a camera.", "**Display:** a panel.",
                     "2026-10-30, [E1](docs/evidence/e001.md), a device report: it failed.",
                     "**Open acceptance rows on the camera route:** G8 and G9: none met",
                     "([what each row asks](docs/live-capture.md#edge-hud-acceptance-gates))",
                     "Every software gate is closed.", "**Stopped:** everything shown.",
                     "[work order](docs/live-capture.md#current-work-order)", "reviewed on 2026-11-01"):
            self.assertIn(text, block(readme))
        # Nothing in a block is written by hand afterwards: an edit in either is stale.
        for path in (self.root / "README.md", self.root / "docs/architecture.md"):
            with self.subTest(path=path.name):
                original = path.read_text()
                path.write_text(original.replace("**Display:** a panel.", "**Display:** a strip."))
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(generate_status.main(["--root", str(self.root), "--check"]), 1)
                self.assertIn(f"stale generated summary: {path.relative_to(self.root)}", output.getvalue())
                path.write_text(original)

    def test_the_summary_and_the_open_rows_come_from_the_data(self):
        self.data["status_summary"] = ["**First:** it failed ([E1](evidence/e001.md)).", "**Second:** paused."]
        for rows, named in ((["G9"], "G9"), (["G8", "G9", "G10"], "G8, G9 and G10")):
            with self.subTest(rows=rows):
                self.data["current_account"]["open_rows"] = rows
                self.write_sources()
                outputs = generate_status.generated_files(self.root)
                self.assertIn("\n- **First:** it failed ([E1](evidence/e001.md)).\n- **Second:** paused.\n"
                              f"- **Open acceptance rows:** {named}. ", outputs[self.root / "docs/status.md"])
                self.assertIn(f"\nOpen acceptance rows: {named}. ", outputs[self.root / "docs/architecture.md"])
        for value in ([], [""], ["one line\nand another"], "one line", ["it worked ([E99](evidence/e099.md))"]):
            with self.subTest(refused=value):
                self.data["status_summary"] = value
                self.write_sources()
                with self.assertRaisesRegex(ValueError, "status summary"):
                    generate_status.generated_files(self.root)

    def test_the_current_account_must_cite_a_device_report_and_rows_the_work_order_names(self):
        cases = {
            "an unknown record": ("last_device_outcome", {"evidence": "E9", "date": "2026-10-30", "summary": "x."}),
            "a record that is not a device report": (
                "last_device_outcome", {"evidence": "E2", "date": "2026-10-30", "summary": "x."}),
            "a row the work order does not name": ("open_rows", ["G8", "G11"]),
            "a row the work order marks as met": ("open_rows", ["G7", "G8"]),
            "a row twice": ("open_rows", ["G8", "G8"]),
            "no row": ("open_rows", []),
            "a field over two lines": ("display", "a panel\nand more."),
            "a date that is not one": ("reviewed", "December"),
        }
        for name, (key, value) in cases.items():
            with self.subTest(case=name):
                data = copy.deepcopy(self.data)
                data["current_account"][key] = value
                (self.root / "docs/status-data.json").write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    generate_status.generated_files(self.root)
        data = copy.deepcopy(self.data)
        del data["current_account"]["stopped"]
        (self.root / "docs/status-data.json").write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "invalid current account"):
            generate_status.generated_files(self.root)

    def test_a_newer_device_report_without_an_updated_account_is_refused_and_a_newer_offline_record_is_not(self):
        def register(number, kind):
            entry = {"id": f"E{number}", "title": f"A later {kind} record", "file": f"e{number:03d}.md", "kind": kind,
                     "reconstructed": False}
            self.index["entries"].append(entry)
            (self.root / "docs/evidence" / entry["file"]).write_text(f"# {entry['id']}: {entry['title']}\n")
            self.write_sources()
        register(3, "offline")  # Not a device result: the account still cites the newest device report, E1.
        generate_status.generated_files(self.root)
        register(4, "device_report")
        with self.assertRaisesRegex(ValueError, "E4 is a newer device report than the current account's last device "
                                                "outcome \\(E1\\): update current_account"):
            generate_status.generated_files(self.root)
        self.data["current_account"]["last_device_outcome"]["evidence"] = "E4"
        self.write_sources()
        generate_status.generated_files(self.root)  # Updated in the same change: accepted.

    def test_an_open_production_gate_stops_the_account_from_being_generated(self):
        from unittest import mock
        from sightcircuit import gates
        with mock.patch.object(gates, "claims", return_value={"production_hud_enabled": True}), \
                self.assertRaisesRegex(ValueError, "production gate is open"):
            generate_status.generated_files(self.root)

    def test_a_missing_or_doubled_account_block_fails_before_any_write(self):
        before = (self.root / "docs/status.md").read_bytes()
        for path in (self.root / "README.md", self.root / "docs/architecture.md"):
            original = path.read_text()
            for content in (original.replace(generate_status.ACCOUNT_END, ""),
                            original + generate_status.ACCOUNT_START + " duplicate -->"):
                with self.subTest(path=path.name, content=content[-40:]):
                    path.write_text(content)
                    with self.assertRaisesRegex(ValueError, "current account"):
                        generate_status.generated_files(self.root)
                    self.assertEqual((self.root / "docs/status.md").read_bytes(), before)
            path.write_text(original)

    def test_metadata_order_does_not_reorder_historical_headings(self):
        self.index["entries"].reverse()
        self.write_sources()
        output = generate_status.generated_files(self.root)[self.root / "docs/status.md"]
        self.assertLess(output.index("### E1:"), output.index("### E2:"))
        self.assertIn("[Full evidence](evidence/e001.md). Device report.", output)
        catalog = generate_status.generated_files(self.root)[self.root / "docs/evidence/README.md"]
        self.assertLess(catalog.index("[E2](e002.md)"), catalog.index("[E1](e001.md)"))
        self.assertIn("| [E1](e001.md) | A reported failure | Device report |", catalog)

    def test_group_order_controls_tables_without_losing_or_duplicating_capabilities(self):
        self.data["capabilities"].append({"capability": "A second area", "state": "Deferred",
                                          "evidence": "[E2](#e2-an-offline-check)"})
        self.data["capability_groups"] = [
            {"title": "First group", "capabilities": ["A second area"]},
            {"title": "Second group", "capabilities": ["An area"]},
        ]
        self.write_sources()
        output = generate_status.generated_files(self.root)[self.root / "docs/status.md"]
        self.assertLess(output.index("### First group"), output.index("| A second area |"))
        self.assertLess(output.index("| A second area |"), output.index("### Second group"))
        self.assertLess(output.index("### Second group"), output.index("| An area |"))
        self.assertEqual(output.count("| A second area |"), 1)
        self.assertEqual(output.count("| An area |"), 1)

    def test_groups_reject_missing_duplicate_and_unknown_members(self):
        self.data["capabilities"].append({"capability": "A second area", "state": "Deferred",
                                          "evidence": "[E2](#e2-an-offline-check)"})
        invalid_groups = [
            [],
            [{"title": "Active", "capabilities": ["An area"]}],
            [{"title": "Active", "capabilities": ["An area", "A second area", "An area"]}],
            [{"title": "Active", "capabilities": ["An area", "A second area"]},
             {"title": "Other", "capabilities": ["An area"]}],
            [{"title": "Active", "capabilities": ["An area", "Unknown"]}],
            [{"title": "Repeated", "capabilities": ["An area"]},
             {"title": "Repeated", "capabilities": ["A second area"]}],
            [{"title": "Active", "capabilities": []}],
            [{"title": "Active\nInjected heading", "capabilities": ["An area", "A second area"]}],
        ]
        for groups in invalid_groups:
            with self.subTest(groups=groups):
                self.data["capability_groups"] = groups
                self.write_sources()
                with self.assertRaisesRegex(ValueError, "capability group"):
                    generate_status.generated_files(self.root)

    def test_catalog_freshness_is_checked_and_provenance_is_preserved(self):
        self.index["entries"][1].update(kind="mixed", reconstructed=True)
        self.write_sources()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(generate_status.main(["--root", str(self.root)]), 0)
        path = self.root / "docs/evidence/README.md"
        self.assertIn("Mixed source record; reconstructed, original unknowns preserved", path.read_text())
        path.write_text(path.read_text().replace("[E2](e002.md)", "[E2](wrong.md)"))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(generate_status.main(["--root", str(self.root), "--check"]), 1)
        self.assertEqual(output.getvalue(), "stale generated summary: docs/evidence/README.md\n")

    def test_invalid_identity_paths_and_unknown_references_are_rejected(self):
        original = copy.deepcopy(self.index)
        for key, value in (("id", "E1"), ("file", "../outside.md"), ("reconstructed", "yes")):
            with self.subTest(key=key):
                self.index = copy.deepcopy(original)
                self.index["entries"][1][key] = value
                self.write_sources()
                with self.assertRaises(ValueError):
                    generate_status.generated_files(self.root)
        self.index = original
        self.data["capabilities"][0]["evidence"] = "[E99](#e99-unknown)"
        self.write_sources()
        with self.assertRaisesRegex(ValueError, "unknown evidence"):
            generate_status.generated_files(self.root)

    def test_missing_history_and_changed_record_heading_fail_closed(self):
        self.index["entries"].pop(0)
        self.write_sources()
        with self.assertRaisesRegex(ValueError, "contiguous"):
            generate_status.generated_files(self.root)
        self.index["entries"][0]["id"] = "E1"
        self.write_sources()
        with self.assertRaisesRegex(ValueError, "heading mismatch"):
            generate_status.generated_files(self.root)

    def test_reconstructed_records_cannot_be_promoted_by_metadata(self):
        entry = self.index["entries"][1]
        entry["id"] = "E63"
        self.write_sources()
        (self.root / "docs/evidence/e002.md").write_text("# E63: An offline check\n")
        with self.assertRaisesRegex(ValueError, "reconstructed provenance"):
            generate_status.generated_files(self.root)

    def test_removing_last_index_entry_cannot_hide_a_record(self):
        self.index["entries"].pop()
        self.write_sources()
        with self.assertRaisesRegex(ValueError, "orphaned records"):
            generate_status.generated_files(self.root)

    def test_multiple_generated_blocks_are_rejected_before_any_write(self):
        path = self.root / "docs/architecture.md"
        path.write_text(path.read_text() + "<!-- BEGIN progress-summary: duplicate -->")
        before = (self.root / "docs/status.md").read_bytes()
        with self.assertRaisesRegex(ValueError, "exactly one"):
            generate_status.generated_files(self.root)
        self.assertEqual((self.root / "docs/status.md").read_bytes(), before)

    def test_catalog_missing_duplicate_and_reversed_markers_fail_before_any_write(self):
        path = self.root / "docs/evidence/README.md"
        original = path.read_text()
        malformed = [
            original.replace("<!-- END evidence-catalog -->", ""),
            original + "<!-- BEGIN evidence-catalog: duplicate -->",
            "<!-- END evidence-catalog -->\n<!-- BEGIN evidence-catalog: reversed -->",
        ]
        before = (self.root / "docs/status.md").read_bytes()
        for content in malformed:
            with self.subTest(content=content):
                path.write_text(content)
                with self.assertRaisesRegex(ValueError, "evidence catalog"):
                    generate_status.generated_files(self.root)
                self.assertEqual((self.root / "docs/status.md").read_bytes(), before)


class SummaryAgainstTheReviewedRowsTests(unittest.TestCase):
    """The status summary's sentences against this checkout's reviewed rows (2026-12-06).

    From 2026-11-28 to 2026-12-06 the summary said nothing camera-derived had been displayed, while the reviewed
    row of the camera label display said from E109's registration (#136) that it had been shown on the Frame. The
    reviewed capability rows in ``docs/status-data.json`` are what this reads: they are the reviewed statement of
    what was shown, which an evidence title is not.
    """

    ROOT = Path(__file__).resolve().parents[1]
    DENIALS = re.compile(r"nothing camera-derived|not (yet )?been (displayed|shown)|never (been )?(displayed|shown)",
                         re.IGNORECASE)

    def test_the_summary_does_not_deny_a_display_that_a_reviewed_row_records(self):
        data, entries = generate_status.load_sources(self.ROOT)
        summary = generate_status.render_status(data, entries).split("\n## Capability matrix", 1)[0]
        shown = [row["capability"] for row in data["capabilities"] if row["state"].startswith("Shown on Frame")]
        # The camera label display was shown on the Frame (E109); that stays history, so a reviewed row says it.
        self.assertIn("Camera label display (`camera_hud`)", shown)
        denial = self.DENIALS.search(" ".join(summary.split()))
        self.assertIsNone(denial, f"the summary denies a display that the reviewed rows record ({shown}): "
                                  f"{denial and denial.group(0)!r}")
        self.assertIn("[E109](evidence/e109.md)", summary)  # And it names the run that showed it.


if __name__ == "__main__":
    unittest.main()
