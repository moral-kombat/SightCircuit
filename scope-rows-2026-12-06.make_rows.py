"""Build the scope page's rows for the owner's answers of 2026-12-06 from the saved dialog record, so that every
question, answer and option text is copied, not retyped."""
import pathlib
import re
import sys

S = pathlib.Path("/tmp/claude-0/-home-user-SightCircuit/b215c1d9-cc42-5727-8976-b68dc0646adc/scratchpad")
src = (S / "owner-answers-2026-12-06.md").read_text()
items = {}
for match in re.finditer(r'^(\w+)\. [^\n]*\n   Q: "(.*?)"\n   A: "(.*?)"\n   Option text: "(.*?)"\n', src, re.M | re.S):
    key, q, a, opt = match.groups()
    assert key not in items, key
    items[key] = {"q": q, "a": a, "opt": opt}
want = ["1", "2", "3", "4", "5", "6", "7", "8", "12", "9", "10", "11", "12b", "9b", "S", "13", "14", "14b", "15"]
assert sorted(items) == sorted(want), sorted(items)
for value in items.values():
    for text in value.values():
        assert "|" not in text and "\n" not in text, text[:60]


def asked(key, lead="Asked in the coordinator's session"):
    item = items[key]
    return f'{lead} "{item["q"]}", the owner answered "{item["a"]}", the option that read "{item["opt"]}"'


SECTION = "[Stable version 1](live-capture.md#stable-version-1)"
rows = [
    ("The goal: stable version 1 (2026-12-06)",
     'On 2026-12-06 the owner told the coordinator: "Make a goal to get to a stable version of the application that '
     f'runs as quickly as possible." The coordinator wrote the work order\'s section {SECTION} from it and, after the '
     'owner wrote "Ask me the open questions now" that day, put its decisions to the owner by dialog; this row and the '
     'fourteen after it hold the answers. The work order\'s section and the rows and guides these answers change are '
     'to be brought up to date by their own reviewed change. '
     f'{asked("5")} So the section\'s goal and what it means by stable, as the question summarised them, its reading '
     'of the instruction (stable first, the speed measured and reported beside the earlier figures with no new speed '
     'pass line, making it faster the first work after the tag) and the one-build rule of its criterion SV7 (every '
     'counted run on one build of ours and one platform; an update of SteamOS or SteamVR between counted runs means '
     'repeating the earlier ones) are accepted (its decisions 1 and 7). The answer opens no gate, accepts no row and '
     'approves no run.'),
    ("The acceptance sitting's order (2026-12-06)",
     f'{asked("6")} So the order in the acceptance sitting is the synthetic boxes (L-D3), the canary (L-D2), the '
     'alignment targets (B4), the first camera boxes (L-D4) and the 60-second run (L-D5), where the order recorded '
     'with the decision of 2026-11-28 had the canary first (decision 2 of the section).'),
    ("A run ended by the wearer's Stop (2026-12-06)",
     f'{asked("7")} So the acceptance sitting gets one short run of synthetic boxes, no camera, that the wearer ends '
     'with the window\'s Stop, under its own one-run record and on the owner\'s word at the time in the Frame '
     'manager\'s session (decision 10). It counts toward no acceptance row.'),
    ("No version 1.1 for now (2026-12-06)",
     f'{asked("8")} So the lift (work-order row L13) is not prepared, every run of stable version 1 keeps its one-run '
     'record, and the question is put again after the tag (decision 6).'),
    ("The camera provider and the camera checks after a re-install (2026-12-06)",
     'By the Frame manager\'s reports, the camera provider\'s socket had been absent since the Arcturus application '
     f'updated on 2026-12-01. {asked("1")} {asked("2", "Asked next")} So the remedy is the owner\'s own re-install of '
     'the camera service in the vendor\'s application, in which nothing of ours runs, the Frame manager first telling '
     'the owner what the logs showed and recording the state before and after; and the two camera checks reopened on '
     '2026-12-04 may follow that re-install in the same sitting, also after a crash that the application\'s closing '
     'brings, once the application is closed, at least five minutes have passed, the session is up and the owner '
     'sees passthrough as normal (decision 5). For that sitting this sets aside the probe guide\'s line that it does not '
     'authorise running the Arcturus Vision Camera app in the same sitting; its precondition "The Arcturus Vision '
     'Camera app is not running." stays. Each check still runs only on the owner\'s word at the time in the Frame '
     'manager\'s session, and a crash or a change in passthrough during a run of ours or its watch stops the camera '
     'track and every displayed step until the owner reopens them, as before. Two things learned after the question '
     'was put, from the Frame manager\'s reports of that day: its checkers corrected the reading of 2026-11-18: the '
     'application itself had asked for a SteamVR restart after a calibration, and the compositor\'s crash line fell '
     'inside that stop, so that only on 2026-11-24 did the session crash and restart after the application closed '
     'without such a request; and on 2026-12-06 the owner opened and closed the application, first answering '
     'that they had re-installed the camera service and then that they had only opened and closed it; the camera '
     'service was restarted from the application\'s own bundle 1.4 s after the application started, which the Frame '
     'manager reads as the application\'s own doing; the provider\'s socket came back, and the journal showed no '
     'crash and no restart. Whether the owner\'s answer on the same sitting also covers this return without a '
     're-install is the owner\'s to confirm in the Frame manager\'s session before any check. These are the Frame '
     'manager\'s and the owner\'s reports, not checked from the cloud.'),
    ("Updates held until the tag (2026-12-06)",
     f'{asked("3")} {asked("4", "Asked next")} So until the stable version is tagged the owner is to hold the '
     'Arcturus application\'s updates in Steam, which reverses the choice of 2026-11-07 to leave its automatic '
     'updates on ([E85](evidence/e085.md)), and SteamOS and SteamVR updates where Steam allows it (decision 8). The '
     'settings are the owner\'s to change and nothing of ours touches them; this row does not record whether they '
     'are set (by the Frame manager\'s report the application\'s setting had not been changed by 12:40 EST that '
     'day).'),
    ("A positions run through the larger region (2026-12-06)",
     f'{asked("12")} {asked("12b", "Asked afterwards")} So the camera is reopened for one more run that displays '
     'nothing: one guided positions run (`camera_guide --script positions`, the script of '
     '[E105](evidence/e105.md)) through the region the acceptance sitting\'s camera steps are drafted to use, in the '
     'same sitting as the two camera checks and after both, on the owner\'s word at the time; if its window ends '
     'before the camera is opened, the window may be opened once more in that sitting, after the Frame manager has '
     'told the coordinator what happened, again on the owner\'s word at the time. The run saves counts, labels, '
     'scores, boxes, timings and format metadata, and no image. The coordinator proposes the sitting\'s region to '
     'the owner on its result.'),
    ("Which record shows that the box went (2026-12-06)",
     f'{asked("9")} The option showed both rows before and after: L-D4 now "the box gone within about 2 s of each '
     'turn-away by the wearer and `frame_expired`", then "the box gone within about 2 s of each turn-away, by the '
     'wearer and the label\'s shown intervals against the turn-away cues (an interval that ends later than the bound '
     'after its cue leaves the clause to the wearer\'s answer)"; G10 now "by `frame_expired`, the presence watch and '
     'the wearer", then "by the label\'s shown intervals against the out-of-view cue (an interval that ends later '
     'than the bound after its cue leaves the clause to the wearer\'s answer), the presence watch and the wearer". '
     'So both rows take that wording by a reviewed edit before the runs it applies to (decision 11, both parts). The '
     'condition itself, the box gone within its bound of the bottle leaving view, is unchanged; as the section\'s '
     'decision 11 has it, `frame_expired` stays in the report, counted, and is no pass line in L-D4.'),
    ("The build of the counted runs, deferred (2026-12-06)",
     f'{asked("10")} So decision 9 stays open: the coordinator puts it again with the verdict of the check the '
     'question names. By the Frame manager\'s report, the pause observation had already run on 357b45b that day.'),
    ("The acceptance sitting's steps reopened (2026-12-06)",
     f'{asked("11")} So the stop of 2026-11-28 is lifted for one acceptance sitting: the synthetic boxes (L-D3), the '
     'canary (L-D2), the alignment targets (B4), the first camera boxes (L-D4), the 60-second run (L-D5) and the '
     'short run ended by Stop, each under its own one-run record and only on the owner\'s word at the time, and the '
     'four camera steps only once the camera provider is back and the two camera checks are done (decision 3). A '
     'change in passthrough during a run or its watch, or a crash, stops them again. Nothing starts by this answer '
     'and no gate opens: the sitting\'s card goes to the Frame manager only when the build question (decision 9) is '
     'settled and the camera checks are in, and if the camera steps move to a later sitting the owner is asked '
     'again.'),
    ("The region of the camera steps, deferred (2026-12-06)",
     f'{asked("9b")} So decision 12 stays open until the positions run through the larger region has been read; the '
     'coordinator asks again with its result, before the acceptance sitting.'),
    ("The acceptance sitting's rules (2026-12-06)",
     f'{asked("S")} So the six rules hold for the acceptance sitting as the question put them, and the Frame manager '
     'follows them without asking the owner each time, each run still starting only on the owner\'s word at the '
     'time; they are the rules of what follows what in the section\'s route step 6, with the run ended by Stop '
     'last.'),
    ("The camera helper's notice and its lock file (2026-12-06)",
     f'{asked("13")} The question was not exact in one point: the probe guide does mention the helper\'s lock, in '
     'two places, but not that it is a file. So the probe guide is to say, by a documentation change, that the helper '
     'creates one empty lock file in the session\'s runtime folder, holding no camera data, in place of its "writes '
     'no file"; and the notices\' sentence is corrected at the next rebuild of the helper, its new wording put to the '
     'owner first. There is no rebuild for this alone.'),
    ("Scheduled checks on the Frame (2026-12-06)",
     f'{asked("14")} {asked("14b", "Asked next")} So the old task is to be switched off and kept stored, and the new '
     'read-only check is wanted. By the coordinator\'s account it could not switch off a task it did not create, so '
     'that is left to the owner. The new check is proposed to the owner by the Frame manager in its own session and '
     'set up only on the owner\'s confirmation there: read-only look-ups, no pull, no update, nothing started.'),
    ("The engineering assessment's pull request (2026-12-06)",
     f'{asked("15")} So pull request 155 was reviewed against main that day by two independent reviewers, each '
     'verified, and merged with its check green. The coordinator could not find its author session, so the review\'s '
     'five small corrections went into a change of the coordinator\'s own (#181), merged the same day, and not to '
     'that session.'),
]
out = "".join(f"| {topic} | {text} |\n" for topic, text in rows)
assert out.count("\n") == 15
target = pathlib.Path(sys.argv[1])
page = target.read_text()
anchor = "| The camera checks after the updates of 2026-12-03 (2026-12-04) |"
lines = page.split("\n")
index = [i for i, line in enumerate(lines) if line.startswith(anchor)]
assert len(index) == 1, index
assert lines[index[0] + 1].startswith("| D8. Tests and CI |"), lines[index[0] + 1][:40]
lines[index[0] + 1:index[0] + 1] = out.rstrip("\n").split("\n")
target.write_text("\n".join(lines))
(S / "ans" / "rows.md").write_text(out)
print("rows:", len(rows), "chars:", len(out))
