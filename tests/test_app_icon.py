"""The SightCircuit icon (work-order item L45): ``scripts/install_app_icon.sh`` and ``scripts/start_app.sh``.

Both run from a copy in a temporary checkout, under a temporary home, with a
stand-in for the venv's Python that records its arguments: no app is started.
"""
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
REGION, ROTATION, ALIGNMENT = "0.07,0.33,0.93,0.97", "90", "1.09,0.87,0.01,-0.03,0"
VALUES = ("--region", REGION, "--rotation", ROTATION, "--alignment", ALIGNMENT)
MANIFEST = "artifacts/camera-hud/checkpoint-manifest.json"
STARTED = ["scripts/camera_hud.py", "--app", "--manifest", MANIFEST, "--region", REGION, "--rotation", ROTATION,
           f"--alignment={ALIGNMENT}"]
MARK = "X-SightCircuit=1"
# Records what it was started with. With HOLD in the environment it stays until that file is gone, and like the app it
# notes a signal and ends in its own time, when the file goes. Its exit code is CODE's; KILLED is a signal it dies of.
PYTHON = f"""#!{sys.executable} -IS
import json, os, signal, sys, time
from pathlib import Path
hold, noted = os.environ.get("HOLD"), Path(os.environ["RECORD"] + ".signals")
def note(number, frame):
    with noted.open("a") as file:
        file.write(signal.Signals(number).name + "\\n")
untouched = signal.getsignal(signal.SIGINT) is signal.default_int_handler
if hold:
    for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(number, note)
Path(os.environ["RECORD"]).write_text(json.dumps({{"arguments": sys.argv[1:], "folder": os.getcwd(),
                                                  "locale": os.environ.get("LC_ALL"), "interruptible": untouched}}))
print("the app's output", flush=True)
print("the app's errors", file=sys.stderr, flush=True)
while hold and os.path.exists(hold):
    time.sleep(0.02)
if hold:
    print("the app's last words", flush=True)
if os.environ.get("KILLED"):
    os.kill(os.getpid(), int(os.environ["KILLED"]))
sys.exit(int(os.environ.get("CODE", "0")))
"""


def executable(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)


@unittest.skipUnless(sys.platform == "linux", "the icon is for the headset's Linux desktop")
class IconHarness(unittest.TestCase):
    CHECKOUT = "check out"  # A path with a space, everywhere.

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="sightcircuit-icon-")
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()
        self.checkout = self.folder / self.CHECKOUT
        self.home, self.programs = self.folder / "home", self.folder / "programs"
        for path in (self.checkout / "scripts", self.home, self.programs):
            path.mkdir(parents=True)
        for name in ("install_app_icon.sh", "start_app.sh"):
            shutil.copy(ROOT / "scripts" / name, self.checkout / "scripts" / name)
        (self.checkout / "scripts/camera_hud.py").write_text("raise SystemExit('never run here')\n")
        executable(self.checkout / ".venv-replay/bin/python", PYTHON)
        self.files = self.checkout / "artifacts/camera-hud"
        self.settings, self.logs = self.files / "app-settings", self.files / "app"
        self.share = self.home / ".local/share"
        self.record, self.said = self.folder / "record.json", self.folder / "said"
        # The tests may run as root, on a machine with or without a desktop: neither may matter.
        executable(self.programs / "id", "#!/bin/sh\necho ${FAKE_UID:-1000}\n")
        executable(self.programs / "kdialog", '#!/bin/sh\nprintf "%s\\n" "$@" >"$SAID"\n')
        self.environment = {"PATH": f"{self.programs}:/usr/bin:/bin", "HOME": str(self.home),
                            "RECORD": str(self.record), "SAID": str(self.said)}

    @property
    def icon(self):
        return self.share / "icons/hicolor/scalable/apps/sightcircuit.svg"

    @property
    def entry(self):
        return self.share / "applications/sightcircuit.desktop"

    def run_script(self, name, *arguments, **environment):
        return subprocess.run(["bash", str(self.checkout / "scripts" / name), *arguments], text=True, timeout=30,
                              capture_output=True, stdin=subprocess.DEVNULL, cwd=self.folder,
                              env={**self.environment, **environment})

    def install(self, *arguments, **environment):
        return self.run_script("install_app_icon.sh", *arguments, **environment)

    def installed(self, *extra):
        done = self.install(*VALUES, *extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.files.mkdir(parents=True, exist_ok=True)
        (self.checkout / MANIFEST).write_text("{}")
        return done

    def start(self, *arguments, **environment):
        return self.run_script("start_app.sh", *arguments, **environment)

    def refused_start(self, words, **environment):
        self.said.unlink(missing_ok=True)
        done = self.start(**environment)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(words, done.stderr)
        self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
        self.assertFalse(self.record.exists(), "the app was started")
        return done


class InstallTests(IconHarness):
    def test_it_writes_the_settings_the_icon_and_the_entry(self):
        done = self.installed("--pictures", "shared-shown", "--longest", "600")
        for path in (self.settings, self.icon, self.entry):
            self.assertIn(f"Wrote: {path}", done.stdout)
            self.assertEqual([other.name for other in path.parent.iterdir() if other.name.startswith(path.name + ".")],
                             [], "a staged file was left behind")
        self.assertEqual(self.settings.read_text().splitlines(),
                         [MARK, f"REGION={REGION}", f"ROTATION={ROTATION}", f"ALIGNMENT={ALIGNMENT}",
                          "PICTURES=shared-shown", "LONGEST=600"])
        self.assertEqual(stat.S_IMODE(self.settings.stat().st_mode), 0o600)
        self.assertEqual(self.entry.read_text().splitlines(), [
            "[Desktop Entry]", "Type=Application", "Version=1.0", "Name=SightCircuit",
            "Comment=Neon boxes name what you see", f'Exec="{self.checkout}/scripts/start_app.sh"',
            f"Icon={self.icon}", "Terminal=false", "Categories=Utility;", "StartupNotify=true", MARK])
        self.assertFalse(self.record.exists(), "installing the icon started the app")

    @unittest.skipUnless(shutil.which("desktop-file-validate"), "desktop-file-validate is not here")
    def test_the_entry_validates(self):
        self.installed()
        done = subprocess.run(["desktop-file-validate", str(self.entry)], capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_the_icon_is_a_plain_drawing(self):
        self.installed()
        text = self.icon.read_text()
        names = {element.tag.rpartition("}")[2] for element in ElementTree.fromstring(text).iter()}
        self.assertEqual(names - {"svg", "defs", "linearGradient", "radialGradient", "stop", "rect", "circle", "path",
                                  "g"}, set())  # No text, picture, script or link; only what QtSvg draws.
        self.assertNotIn("href", text)
        self.assertIn("#2af0ff", text)

    def test_a_second_install_replaces_the_first(self):
        self.installed("--longest", "100")
        done = self.install("--region=0,0,1,1", "--rotation=0", "--alignment=1,1,0,0,0")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.settings.read_text(), f"{MARK}\nREGION=0,0,1,1\nROTATION=0\nALIGNMENT=1,1,0,0,0\n")

    def test_the_data_directory_can_be_elsewhere(self):
        self.share = self.folder / "other share"
        done = self.install(*VALUES, XDG_DATA_HOME=str(self.share))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(self.icon.is_file() and self.entry.is_file())
        self.assertEqual(list(self.home.iterdir()), [])

    def test_remove_takes_away_only_its_own_files(self):
        self.installed()
        beside = [self.entry.with_name("other.desktop"), self.icon.with_name("other.svg"), self.checkout / MANIFEST]
        for path in beside:
            path.write_text("another file")
        done = self.install("--remove")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(any(path.exists() for path in (self.settings, self.icon, self.entry)))
        self.assertTrue(all(path.is_file() for path in beside))
        self.assertEqual(self.install("--remove").returncode, 0, "nothing left to remove is no failure")

    def test_a_foreign_file_is_neither_replaced_nor_removed(self):
        for name in ("settings", "icon", "entry"):
            path = getattr(self, name)
            with self.subTest(file=name):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("somebody else's\n")
                done = self.install(*VALUES)
                self.assertEqual(done.returncode, 1)
                self.assertIn(f"another file at {path}", done.stderr)
                self.assertEqual([other for other in (self.settings, self.icon, self.entry) if other.exists()], [path])
                done = self.install("--remove")
                self.assertEqual(done.returncode, 1)
                self.assertIn("Left alone", done.stderr)
                self.assertEqual(path.read_text(), "somebody else's\n")
                path.unlink()

    def test_a_link_is_not_its_own_file(self):
        self.installed()
        kept = self.folder / "kept.desktop"
        self.entry.rename(kept)
        self.entry.symlink_to(kept)
        self.assertEqual(self.install(*VALUES).returncode, 1)
        self.assertEqual(self.install("--remove").returncode, 1)
        self.assertTrue(self.entry.is_symlink() and kept.is_file())

    def test_bad_values_write_nothing(self):
        good = dict(zip(VALUES[::2], VALUES[1::2]))
        bad = {
            "--region": ("", "0,0,1", "0,0,1,1,1", "0,0,1,1.5", "0.5,0,0.4,1", "0,0,0.01,1", "nan,0,1,1", "0,0,1,1;id",
                         "$(id),0,1,1", "`id`,0,1,1", "0,0,1,1\n", "0,0,1,1\nPICTURES=copies", "0, 0,1,1", "-0.1,0,1,1",
                         "0,0,1,1 --allow-hud-output", "*"),
            "--rotation": ("45", "-90", "90 ", "0\nLONGEST=300", "90;id", "360"),
            "--alignment": ("1,1,0,0", "9,1,0,0,0", "0.1,1,0,0,0", "1,1,1.5,0,0", "1,1,0,-1.01,0", "1,1,0,0,45",
                            "1,1,0,0,inf", "1,1,0,0,0'", "1,1,0,0,0&", "1,1,0,0,\n0"),
            "--pictures": ("", "Shared", "shared,copies", "shared\nLONGEST=300", "shown", "Vulkan", "vulkan2", "copies-in", "copies-in-turns", "copies-in-rooms",
                           "copies-by-boxes"),
            "--longest": ("600", "101", "0", "99", "1801", "0600", "600.5", "-600", "1e3", "600|id", "99999999999999999999"),
        }
        for option, values in bad.items():
            for value in values:
                arguments = [word for pair in {**good, option: value}.items() for word in pair]
                with self.subTest(option=option, value=value):
                    done = self.install(*arguments)
                    self.assertEqual(done.returncode, 1, done.stdout)
                    self.assertTrue(done.stderr)
                    self.assertEqual([path for path in self.folder.rglob("*") if path.is_file()
                                      and ("sightcircuit" in path.name or "app-settings" in path.name)], [])

    def test_a_long_run_needs_shared_pictures(self):
        for pictures, longest, taken in (("copies", "100", True), (None, "100", True), ("shared", "1800", True),
                                         ("shared-shown", "101", True), ("vulkan", "1800", True), ("copies", "101", False), (None, "600", False),
                                         ("copies-in-turn", "100", True), ("copies-in-turn", "101", False),
                                         ("copies-in-room", "100", True), ("copies-in-room", "101", False),
                                         ("copies-by-box", "100", True), ("copies-by-box", "101", False)):
            chosen = ("--pictures", pictures) if pictures else ()
            for extra in ((*chosen, "--longest", longest), ("--longest", longest, *chosen)):
                with self.subTest(extra=extra):
                    done = self.install(*VALUES, *extra)
                    self.assertEqual(done.returncode, 0 if taken else 1, done.stderr)
                    self.assertEqual("LONGEST" in done.stderr, not taken)

    def test_wrong_usage_is_refused(self):
        for arguments in ((), VALUES[:4], (*VALUES, "--other", "1"), (*VALUES, "--remove"), (*VALUES, "--longest"),
                          ("--remove", "--longest", "600")):
            with self.subTest(arguments=arguments):
                self.assertEqual(self.install(*arguments).returncode, 2)
        self.assertIn("given twice", self.install(*VALUES, "--rotation", "0").stderr)
        self.assertFalse(self.entry.exists() or self.settings.exists())

    def test_root_is_refused(self):
        done = self.install(*VALUES, FAKE_UID="0")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not as root", done.stderr)
        self.assertFalse(self.settings.exists() or self.share.exists())


class OddPathTests(IconHarness):
    CHECKOUT = 'a "b" $HOME `id` 100% \\n & é'

    def test_exec_is_quoted_by_the_desktop_entry_rules(self):
        self.installed()
        line = next(line for line in self.entry.read_text().splitlines() if line.startswith("Exec="))
        value = line.removeprefix("Exec=").replace("\\\\", "\0").replace("\0", "\\")  # The string's own escapes.
        self.assertTrue(value.startswith('"') and value.endswith('"'))
        plain, characters = "", iter(value[1:-1])
        for character in characters:
            if character == "\\":
                character = next(characters)
                self.assertIn(character, '"`$\\')
            else:
                self.assertNotIn(character, '"`$')
            plain += character
        self.assertEqual(plain.replace("%%", "%"), f"{self.checkout}/scripts/start_app.sh")
        self.assertEqual(plain.count("%"), 2)
        done = self.start()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(self.record.read_text())["folder"], str(self.checkout))


class StartTests(IconHarness):
    def written(self):
        """The logs, oldest first."""
        return sorted(self.logs.glob("*")) if self.logs.exists() else []

    def until(self, reached, what):
        deadline = time.monotonic() + 20
        while not reached():
            self.assertLess(time.monotonic(), deadline, what)
            time.sleep(0.02)

    def running(self, **environment):
        """A start whose app stays until ``self.hold`` is gone; returned once the app is up, with its log."""
        self.hold = self.folder / "hold"
        self.hold.touch()
        self.record.unlink(missing_ok=True)
        before = set(self.written())
        started = subprocess.Popen(["bash", str(self.checkout / "scripts/start_app.sh")], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
                                   env={**self.environment, "HOLD": str(self.hold), **environment})
        self.addCleanup(started.stderr.close)
        self.addCleanup(started.wait, 20)
        self.addCleanup(self.hold.unlink, missing_ok=True)
        self.until(lambda: any("errors" in log.read_text() for log in set(self.written()) - before),
                   "the app never came up")
        (log,) = set(self.written()) - before
        return started, log

    def test_the_app_gets_its_settings(self):
        for extra in ((), ("--pictures", "shared"), ("--pictures", "copies", "--longest", "100"),
                      ("--pictures", "shared-shown", "--longest", "1800"), ("--pictures", "vulkan", "--longest", "600")):
            with self.subTest(extra=extra):
                self.installed(*extra)
                done = self.start(LC_ALL="C")
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))
                self.assertEqual(json.loads(self.record.read_text()),
                                 {"arguments": [*STARTED, *extra], "folder": str(self.checkout), "locale": "C",
                                  "interruptible": True})
        self.assertFalse(self.said.exists())

    def test_each_start_has_a_private_log_and_the_last_two_are_kept(self):
        self.installed()
        self.logs.mkdir()
        beside = self.logs / "run-20261227T000000Z-report.json"
        beside.write_text("the app's own file")
        seen = []
        for count in range(1, 5):
            self.assertEqual(self.start().returncode, 0)
            logs = [path for path in self.written() if path != beside]
            self.assertEqual(len(logs), min(count, 2))
            self.assertEqual(logs[:-1], seen[-1:])
            seen.append(logs[-1])
            self.assertRegex(logs[-1].name, r"^app-\d{8}T\d{6}\.\d{9}Z-\d+\.log$")
            self.assertEqual(logs[-1].read_text(), "the app's output\nthe app's errors\n")
            self.assertEqual(stat.S_IMODE(logs[-1].stat().st_mode), 0o600)
        self.assertTrue(beside.is_file())

    def test_the_apps_exit_code_is_the_scripts(self):
        self.installed()
        for environment, code, words in (({"CODE": "1"}, 1, None), ({"CODE": "130"}, 130, None),
                                         ({"CODE": "127"}, 127, None), ({"KILLED": "9"}, 137, None),
                                         ({"CODE": "2"}, 2, "The app could not open. Ask the Frame manager to look at "
                                                            "its log."),
                                         ({"CODE": "3"}, 3, "SightCircuit is already open.")):
            with self.subTest(environment=environment):
                self.said.unlink(missing_ok=True)
                done = self.start(**environment)
                self.assertEqual(done.returncode, code, done.stderr)
                self.assertEqual(done.stderr, f"SightCircuit: {words}\n" if words else "")
                self.assertEqual(self.said.read_text().splitlines() if self.said.exists() else None,
                                 ["--title", "SightCircuit", "--sorry", words] if words else None)

    def test_signals_are_passed_on_and_the_app_is_waited_for(self):
        self.installed()
        noted = Path(f"{self.record}.signals")
        for code in ("0", "143", "2"):
            with self.subTest(code=code):
                noted.unlink(missing_ok=True)
                started, log = self.running(CODE=code)
                sent = []
                for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
                    started.send_signal(number)
                    sent.append(number.name)
                    self.until(lambda: noted.exists() and noted.read_text().split() == sent, f"{number.name} was lost")
                with self.assertRaises(subprocess.TimeoutExpired, msg="it did not wait for the app"):
                    started.wait(timeout=0.3)
                self.hold.unlink()
                self.assertEqual(started.wait(timeout=20), int(code))
                self.assertEqual(noted.read_text().split(), sent)
                self.assertTrue(log.read_text().endswith("the app's last words\n"))

    def test_other_starts_leave_a_running_apps_log_alone(self):
        self.installed()
        started, log = self.running()
        for code in ("3", "2", "2", "2", "3"):  # Already open, and starts that fail before they could tell.
            self.assertEqual(self.start(CODE=code).returncode, int(code))
        logs = self.written()
        self.assertEqual((logs[0], len(logs)), (log, 3))  # Its own, and the last two.
        self.assertEqual(log.read_text(), "the app's output\nthe app's errors\n")
        self.hold.unlink()
        self.assertEqual(started.wait(timeout=20), 0)
        self.assertTrue(log.read_text().endswith("the app's last words\n"), "it no longer wrote to its log")
        self.assertIn(log, self.written())

    def test_what_is_missing_is_said(self):
        self.refused_start("settings are missing")
        self.assertEqual(self.said.read_text().splitlines()[:3], ["--title", "SightCircuit", "--sorry"])
        self.assertIn("settings are missing", self.said.read_text())
        self.installed()
        (self.checkout / MANIFEST).unlink()
        self.refused_start("record of the checked programs is missing")
        (self.checkout / ".venv-replay/bin/python").unlink()
        self.refused_start("programs are not installed")
        self.assertEqual(self.written(), [])

    def test_without_a_dialog_a_notification_and_without_both_the_error_output(self):
        executable(self.programs / "kdialog", "#!/bin/sh\nexit 1\n")  # As without a display.
        executable(self.programs / "notify-send", '#!/bin/sh\nprintf "%s\\n" "$@" >"$SAID"\n')
        self.refused_start("settings are missing")
        self.assertIn("settings are missing", self.said.read_text())
        executable(self.programs / "notify-send", "#!/bin/sh\nexit 1\n")
        self.refused_start("settings are missing")

    def test_changed_settings_are_refused_and_never_run(self):
        self.installed()
        good, trap = self.settings.read_text(), self.folder / "trap"
        for name, text in (
                ("a command", f"{good}touch '{trap}'\n"), ("a substitution", f"{good}LONGEST=$(touch '{trap}')\n"),
                ("an unknown key", f"{good}PATH=/nowhere\n"), ("a key twice", f"{good}ROTATION=0\n"),
                ("a bad value", good.replace(REGION, "0,0,1,2")), ("a flag", f"{good}PICTURES=--allow-hud-output\n"),
                ("an array index", f"{good}LONGEST=a[$(touch '{trap}')]\n"), ("no mark", good.replace(MARK + "\n", "")),
                ("a missing value", good.replace(f"ROTATION={ROTATION}\n", "")), ("nothing", "")):
            with self.subTest(name):
                self.settings.write_text(text)
                self.refused_start("settings cannot be used")
                self.assertFalse(trap.exists())

    def test_it_takes_no_arguments_for_the_app(self):
        self.installed()
        self.assertEqual(self.start("--allow-hud-output").returncode, 2)
        self.assertFalse(self.record.exists())


del IconHarness  # Its own cases are the subclasses'.


class ScriptTests(unittest.TestCase):
    def test_the_scripts_are_whole_and_executable(self):
        for name in ("install_app_icon.sh", "start_app.sh"):
            path = ROOT / "scripts" / name
            with self.subTest(script=name):
                self.assertTrue(os.access(path, os.X_OK), "the icon runs it directly")
                self.assertEqual(subprocess.run(["bash", "-n", str(path)], timeout=30).returncode, 0)


if __name__ == "__main__":
    unittest.main()
