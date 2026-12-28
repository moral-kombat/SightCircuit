"""Generate capability summaries and an evidence catalog from reviewed sources."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
PROGRESS_START = "<!-- BEGIN progress-summary:"
PROGRESS_END = "<!-- END progress-summary -->"
CATALOG_START = "<!-- BEGIN evidence-catalog:"
CATALOG_END = "<!-- END evidence-catalog -->"
ACCOUNT_START = "<!-- BEGIN current-account:"
ACCOUNT_END = "<!-- END current-account -->"
ACCOUNT_KEYS = {"reviewed", "active_input", "display", "last_device_outcome", "open_rows", "open_rows_status",
                "stopped"}
OUTCOME_KEYS = {"evidence", "date", "summary"}


def load_sources(root: Path) -> tuple[dict, list[dict]]:
    data = json.loads((root / "docs/status-data.json").read_text())
    index = json.loads((root / "docs/evidence/index.json").read_text())
    if data.get("schema_version") != 1 or index.get("schema_version") != 1:
        raise ValueError("unsupported evidence source schema")
    entries = index["entries"]
    numbers: set[int] = set()
    filenames: set[str] = set()
    for entry in entries:
        number = re.fullmatch(r"E([1-9][0-9]*)", entry["id"])
        filename = entry["file"]
        title = entry["title"]
        if (not number or int(number[1]) in numbers or filename in filenames
                or Path(filename).name != filename or not filename.endswith(".md")
                or not isinstance(title, str) or not title or "\n" in title or "|" in title):
            raise ValueError("duplicate or invalid evidence identity/path")
        numbers.add(int(number[1]))
        filenames.add(filename)
        if entry["kind"] not in {"device_report", "offline", "mixed", "source_review"}:
            raise ValueError("unsupported evidence provenance")
        if type(entry["reconstructed"]) is not bool:
            raise ValueError("reconstructed must be a boolean")
        heading = f"# {entry['id']}: {entry['title']}"
        text = (root / "docs/evidence" / filename).read_text()
        if text.splitlines()[0] != heading:
            raise ValueError(f"evidence heading mismatch: {filename}")
        if 63 <= int(number[1]) <= 71 and not entry["reconstructed"]:
            raise ValueError("E63-E71 must retain reconstructed provenance")
    entries = sorted(entries, key=lambda entry: int(entry["id"][1:]))
    if not entries or numbers != set(range(1, max(numbers) + 1)):
        raise ValueError("evidence IDs must remain contiguous; do not silently drop history")
    recorded_files = {path.name for path in (root / "docs/evidence").glob("e[0-9]*.md")}
    if recorded_files != filenames:
        raise ValueError("numbered evidence files and index disagree; do not leave orphaned records")
    capabilities = data["capabilities"]
    names = [row["capability"] for row in capabilities]
    if len(set(names)) != len(names):
        raise ValueError("duplicate capability")
    for row in capabilities:
        if set(row) != {"capability", "state", "evidence"}:
            raise ValueError("invalid capability row")
        for value in row.values():
            if not isinstance(value, str) or not value or "\n" in value or "|" in value:
                raise ValueError("invalid capability table cell")
        for evidence_id in re.findall(r"\[(E[0-9]+)\]", row["evidence"]):
            if int(evidence_id[1:]) not in numbers:
                raise ValueError(f"unknown evidence reference: {evidence_id}")
    if any(name not in names for name in data["architecture_capabilities"]):
        raise ValueError("unknown architecture capability")
    groups = data["capability_groups"]
    if not isinstance(groups, list) or not groups:
        raise ValueError("capability groups must be a nonempty list")
    group_titles: set[str] = set()
    grouped_names: list[str] = []
    for group in groups:
        if not isinstance(group, dict) or set(group) != {"title", "capabilities"}:
            raise ValueError("invalid capability group")
        title = group["title"]
        members = group["capabilities"]
        if (not isinstance(title, str) or not title.strip() or "\n" in title or "|" in title
                or title in group_titles or not isinstance(members, list) or not members
                or any(not isinstance(name, str) or name not in names for name in members)):
            raise ValueError("invalid or duplicate capability group")
        group_titles.add(title)
        grouped_names.extend(members)
    if len(grouped_names) != len(set(grouped_names)) or set(grouped_names) != set(names):
        raise ValueError("capability groups must include every capability exactly once")
    check_account(root, data, entries)
    return data, entries


def single_line(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and "\n" not in value and "<!--" not in value


def check_account(root: Path, data: dict, entries: list[dict]) -> None:
    """The reviewed current account: its fields, a last device outcome that a device report in the catalog holds,
    and open rows that the work order's acceptance table names."""
    account = data.get("current_account")
    if not isinstance(account, dict) or set(account) != ACCOUNT_KEYS:
        raise ValueError("invalid current account")
    outcome = account["last_device_outcome"]
    if not isinstance(outcome, dict) or set(outcome) != OUTCOME_KEYS:
        raise ValueError("invalid last device outcome")
    for value in (account["active_input"], account["display"], account["stopped"], account["open_rows_status"],
                  outcome["summary"]):
        if not single_line(value):
            raise ValueError("current account fields must be nonempty single lines")
    for value in (account["reviewed"], outcome["date"]):
        if not isinstance(value, str) or not re.fullmatch(r"20[0-9]{2}-[01][0-9]-[0-3][0-9]", value):
            raise ValueError("the current account's dates must be ISO dates")
    entry = next((entry for entry in entries if entry["id"] == outcome["evidence"]), None)
    if entry is None or entry["kind"] != "device_report":
        raise ValueError("the last device outcome must cite a device report in the evidence catalog")
    newest = [entry for entry in entries if entry["kind"] == "device_report"][-1]  # ``entries`` are in ID order.
    if newest["id"] != entry["id"]:
        raise ValueError(f"{newest['id']} is a newer device report than the current account's last device outcome "
                         f"({entry['id']}): update current_account in docs/status-data.json (the outcome, the open "
                         "rows, what is stopped) in the same change that registers the report")
    rows = account["open_rows"]
    gates = (root / "docs/live-capture.md").read_text()
    if (not isinstance(rows, list) or not rows or len(set(rows)) != len(rows)
            or any(not isinstance(row, str) or not re.fullmatch(r"G[0-9]+", row) or f"\n| {row}. " not in gates
                   for row in rows)):
        raise ValueError("open rows must name acceptance rows of the work order")
    for row in rows:
        line = gates.split(f"\n| {row}. ", 1)[1].split("\n", 1)[0]
        if line.rstrip().rstrip("|").rsplit("|", 1)[-1].strip().startswith("Met"):
            raise ValueError(f"{row} is met in the work order's gate table: it is not an open row")


def provenance(entry: dict) -> str:
    kinds = {"device_report": "Device report", "offline": "Offline record",
             "mixed": "Mixed source record", "source_review": "Source review"}
    label = kinds[entry["kind"]]
    if entry["reconstructed"]:
        label += "; reconstructed, original unknowns preserved"
    return label


def render_status(data: dict, entries: list[dict]) -> str:
    lines = [
        "# Project status and evidence", "",
        "<!-- BEGIN status-summary: generated by scripts/generate_status.py; edit docs/status-data.json and docs/evidence/ -->",
        f"Documentation review: {data['review_date']}. This page summarizes the evidence",
        "committed to this repository. The review date is not a device-test date.", "",
        "Recorded replay, bounded mirror recognition and bounded recognition from the",
        "Arcturus SDK camera have Frame results. Camera-derived boxes have been",
        "displayed in the headset on six days, in attended, bounded runs under",
        "one-run records, outside the acceptance order: one run on 2026-11-28, at",
        "whose end SteamVR's compositor crashed ([E109](evidence/e109.md)); four",
        "runs on 2026-12-22 ([E118](evidence/e118.md)) and seven of the app on",
        "2026-12-24 ([E119](evidence/e119.md), [E120](evidence/e120.md)), through",
        "which SteamVR's compositor and server stayed the same processes; two on",
        "2026-12-25, in the second of which the compositor was killed, from what is",
        "not known ([E121](evidence/e121.md)); and two on 2026-12-26 UTC",
        "([E122](evidence/e122.md)) and three on 2026-12-28",
        "([E123](evidence/e123.md)) with the same processes throughout, all by the",
        "Frame manager's reports.",
        "No displayed step has been accepted (rows G8 to G10 are open: G9's step",
        "ran in two acceptance sittings, G8 and G10 have had no acceptance run),",
        "and every gate in `sightcircuit/gates.py` is closed. The",
        "capture-provider track is paused.",
        "See [current work](live-capture.md#current-work-order) for the next",
        "steps and pending reports, or the [evidence catalog](evidence/README.md#catalog)",
        "to inspect a result.", "",
        "## Capability matrix", "",
        "Each row separates what was demonstrated from what remains unverified.",
        "Cloud tests, CI, user reports and physical headset recovery are different",
        "kinds of evidence. Unknown dates, revisions and runtime versions stay unknown.", "",
    ]
    rows = {row["capability"]: row for row in data["capabilities"]}
    for group in data["capability_groups"]:
        lines.extend([f"### {group['title']}", "", "| Capability | State | Evidence and limits |",
                      "| --- | --- | --- |"])
        for name in group["capabilities"]:
            row = rows[name]
            lines.append(f"| {name} | {row['state']} | {row['evidence']} |")
        lines.append("")
    lines.extend([
        "Process reaping and successful API cleanup do not",
        "establish physical headset recovery. Production live HUD gates remain closed.", "",
        "## Evidence record", "",
        "These historical headings preserve existing links. Browse the",
        "[catalog](evidence/README.md#catalog) for newest record IDs first. IDs reflect",
        "recording order, not execution dates. E63–E71 retain their reconstructed",
        "provenance and original uncertainty.", "",
    ])
    for entry in entries:
        lines.extend([f"### {entry['id']}: {entry['title']}", "",
                      f"[Full evidence](evidence/{entry['file']}). {provenance(entry)}.", ""])
    lines.extend([
        "## Maintaining the evidence", "",
        "The coordinator checks pending allocations before assigning an evidence ID and adds its record",
        "and metadata to `docs/evidence/index.json`. Record execution date, platform,",
        "runtime, revision, procedure, observations and limits; mark unavailable fields",
        "unknown. Update reviewed capabilities in `docs/status-data.json`, then run:", "",
        "```bash", "python3 scripts/generate_status.py",
        "python3 scripts/generate_status.py --check", "```", "",
        "The generator updates this file, the evidence catalog, the marked architecture progress block and the",
        "current account in the README and the architecture overview.",
        "[Live capture](live-capture.md) owns next tasks; the",
        "[documentation plan](documentation-plan.md) owns maintenance conventions.",
        "<!-- END status-summary -->", "",
    ])
    return "\n".join(lines)


def render_catalog(entries: list[dict]) -> str:
    lines = [
        "<!-- BEGIN evidence-catalog: generated by scripts/generate_status.py; edit docs/evidence/index.json -->",
        "| Record | Subject | Provenance |",
        "| --- | --- | --- |",
    ]
    for entry in reversed(entries):
        lines.append(f"| [{entry['id']}]({entry['file']}) | {entry['title']} | {provenance(entry)} |")
    lines.append(CATALOG_END)
    return "\n".join(lines)


def render_progress(data: dict) -> str:
    rows = {row["capability"]: row for row in data["capabilities"]}
    lines = [
        "<!-- BEGIN progress-summary: generated by scripts/generate_status.py; edit docs/status-data.json and docs/evidence/ -->",
        "Generated from reviewed capability rows and per-entry evidence. The",
        "[historical dashboard](https://claude.ai/artifact/XNPpBHVFUy5Q8JQV9aLaKq)",
        "was a dated snapshot; this table has a reproducible repository source.",
        "[Status](status.md) owns evidence and",
        "[live capture](live-capture.md#current-work-order) owns current work.", "",
        "| Area | State | Evidence and limits |", "| --- | --- | --- |",
    ]
    for name in data["architecture_capabilities"]:
        row = rows[name]
        evidence = row["evidence"].replace("](#", "](status.md#")
        lines.append(f"| {name} | {row['state']} | {evidence} |")
    lines.extend([
        "", "The fixed edge HUD has offline validation, and since 2026-11-16 the",
        "Arcturus SDK camera is the display's input in place of the mirror; since",
        "2026-11-24 boxes on a head-fixed panel are the phase's display. The",
        "presence stop is met in a run without display (row G7, 2026-11-28).",
        "Camera boxes were first shown on the Frame on 2026-11-28, outside the",
        "acceptance order; SteamVR's compositor crashed as that run ended. Since",
        "then camera runs and every displayed step are stopped except what the",
        "owner reopens: the first such run, the teardown check (synthetic boxes",
        "without the camera), ran on 2026-12-03, and two sessions, each reopened",
        "by the owner's click, showed camera boxes again: four short runs on",
        "2026-12-22 and six runs of the app on 2026-12-24, one of them ended by",
        "taking the headset off; by the Frame manager's reports SteamVR's",
        "compositor and server stayed the same processes through them.",
        "Coexistence without feedback, physical expiry and the 60-second headset",
        "acceptance run remain separate gates (rows G8 to G10).",
        "World-locked labels, the capture-provider track, depth and splats stay",
        "deferred.", PROGRESS_END,
    ])
    return "\n".join(lines)


def render_account(data: dict, entries: list[dict], docs: str) -> str:
    """The current account, for a file whose links to ``docs/`` start with ``docs`` (``"docs/"`` from the root,
    ``""`` from inside ``docs/``). Every sentence keeps cloud and CI checks apart from headset results, and a
    headset result is only the cited device report's."""
    account = data["current_account"]
    outcome = account["last_device_outcome"]
    entry = next(entry for entry in entries if entry["id"] == outcome["evidence"])
    from sightcircuit import gates
    if any(gates.claims().values()):
        raise ValueError("a production gate is open: review the current account before generating it")
    rows = account["open_rows"]
    named = rows[0] if len(rows) == 1 else ", ".join(rows[:-1]) + " and " + rows[-1]
    return "\n".join([
        "<!-- BEGIN current-account: generated by scripts/generate_status.py; edit docs/status-data.json -->",
        f"Generated from the current account in the status data, reviewed on {account['reviewed']}. Cloud tests and CI",
        "runs exercise the path against stand-ins and say nothing about the headset; a result on a Steam Frame is",
        f"stated only where a device report in the [evidence catalog]({docs}evidence/README.md#catalog) holds it.", "",
        f"- **Active input:** {account['active_input']}",
        f"- **Display:** {account['display']}",
        f"- **Last device outcome:** {outcome['date']}, [{entry['id']}]({docs}evidence/{entry['file']}), a device report:"
        f" {outcome['summary']}",
        f"- **Open acceptance rows on the camera route:** {named}: {account['open_rows_status']}"
        f" ([acceptance gates]({docs}live-capture.md#edge-hud-acceptance-gates)). Every production gate is closed.",
        f"- **Stopped:** {account['stopped']}",
        f"- **Current approvals and next steps:** the [work order]({docs}live-capture.md#current-work-order).",
        ACCOUNT_END,
    ])


def generated_files(root: Path) -> dict[Path, str]:
    data, entries = load_sources(root)
    architecture_path = root / "docs/architecture.md"
    architecture = architecture_path.read_text()
    catalog_path = root / "docs/evidence/README.md"
    catalog = catalog_path.read_text()
    architecture = replace_block(architecture, PROGRESS_START, PROGRESS_END, render_progress(data),
                                 "architecture progress")
    architecture = replace_block(architecture, ACCOUNT_START, ACCOUNT_END, render_account(data, entries, ""),
                                 "architecture current account")
    readme_path = root / "README.md"
    readme = replace_block(readme_path.read_text(), ACCOUNT_START, ACCOUNT_END, render_account(data, entries, "docs/"),
                           "README current account")
    return {root / "docs/status.md": render_status(data, entries),
            architecture_path: architecture,
            readme_path: readme,
            catalog_path: replace_block(catalog, CATALOG_START, CATALOG_END,
                                        render_catalog(entries), "evidence catalog")}


def replace_block(text: str, start: str, end: str, replacement: str, label: str) -> str:
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"expected exactly one {label} block")
    begin = text.index(start)
    finish = text.index(end)
    if finish < begin:
        raise ValueError(f"reversed {label} block markers")
    finish += len(end)
    return text[:begin] + replacement + text[finish:]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated summaries are stale")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        outputs = generated_files(args.root)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    stale = [path for path, content in outputs.items() if path.read_text() != content]
    if args.check:
        for path in stale:
            print(f"stale generated summary: {path.relative_to(args.root)}")
        return int(bool(stale))
    for path in stale:
        path.write_text(outputs[path])
    print(f"Generated {len(outputs)} summaries from {len(load_sources(args.root)[1])} evidence records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
