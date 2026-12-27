"""The SightCircuit icon (work-order item L45): ``scripts/install_app_icon.sh`` and ``scripts/start_app.sh``.

Both run from a copy in a temporary checkout, under a temporary home, with a
stand-in for the venv's Python that records its arguments: no app is started.
"""
import json
import os
from pathlib import Path
import shutil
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
# Records what it was started with; with HOLD in the environment it then stays until that file is gone.
PYTHON = f"""#!{sys.executable} -IS
import json, os, sys, time
from pathlib import Path
Path(os.environ["RECORD"]).write_text(json.dumps({{"arguments": sys.argv[1:], "folder": os.getcwd(),
                                                  "locale": os.environ.get("LC_ALL")}}))
print("the app's output", flush=True)
print("the app's errors", file=sys.stderr, flush=True)
while os.environ.get("HOLD") and os.path.exists(os.environ["HOLD"]):
    time.sleep(0.02)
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
        self.home, self.runtime, self.programs = (self.folder / name for name in ("home", "runtime", "programs"))
        for path in (self.checkout / "scripts", self.home, self.runtime, self.programs):
            path.mkdir(parents=True)
        for name in ("install_app_icon.sh", "start_app.sh"):
            shutil.copy(ROOT / "scripts" / name, self.checkout / "scripts" / name)
        (self.checkout / "scripts/camera_hud.py").write_text("raise SystemExit('never run here')\n")
        executable(self.checkout / ".venv-replay/bin/python", PYTHON)
        self.files = self.checkout / "artifacts/camera-hud"
        self.settings, self.log = self.files / "app-settings", self.files / "app/app.log"
        self.share = self.home / ".local/share"
        self.record, self.said = self.folder / "record.json", self.folder / "said"
        # The tests may run as root, on a machine with or without a desktop: neither may matter.
        executable(self.programs / "id", "#!/bin/sh\necho ${FAKE_UID:-1000}\n")
        executable(self.programs / "kdialog", '#!/bin/sh\nprintf "%s\\n" "$@" >"$SAID"\n')
        self.environment = {"PATH": f"{self.programs}:/usr/bin:/bin", "HOME": str(self.home),
                            "XDG_RUNTIME_DIR": str(self.runtime), "RECORD": str(self.record), "SAID": str(self.said)}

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
        self.installed("--longest", "600")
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
            "--pictures": ("", "Shared", "shared,copies", "shared\nLONGEST=300", "shown"),
            "--longest": ("0", "99", "1801", "0600", "600.5", "-600", "1e3", "600|id", "99999999999999999999"),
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
    def test_the_app_gets_its_settings(self):
        for extra in ((), ("--pictures", "shared"), ("--pictures", "copies", "--longest", "1800")):
            with self.subTest(extra=extra):
                self.installed(*extra)
                done = self.start(LC_ALL="C")
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))
                self.assertEqual(json.loads(self.record.read_text()),
                                 {"arguments": [*STARTED, *extra], "folder": str(self.checkout), "locale": "C"})
        self.assertFalse(self.said.exists())

    def test_the_output_goes_to_a_private_log_and_one_older_is_kept(self):
        self.installed()
        self.assertEqual(self.start().returncode, 0)
        self.assertEqual(self.log.read_text(), "the app's output\nthe app's errors\n")
        self.assertEqual(stat.S_IMODE(self.log.stat().st_mode), 0o600)
        for text in ("second", "third"):
            self.log.write_text(text)
            self.assertEqual(self.start().returncode, 0)
        self.assertEqual(sorted(path.name for path in self.log.parent.iterdir()), ["app.log", "app.log.1"])
        self.assertEqual(self.log.with_name("app.log.1").read_text(), "third")

    def test_one_app_at_a_time(self):
        self.installed()
        hold = self.folder / "hold"
        for name, environment in (("runtime directory", {}), ("no runtime directory", {"XDG_RUNTIME_DIR": ""})):
            with self.subTest(name):
                hold.touch()
                first = subprocess.Popen(["bash", str(self.checkout / "scripts/start_app.sh")],
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                         env={**self.environment, **environment, "HOLD": str(hold)})
                try:
                    deadline = time.monotonic() + 20
                    while "errors" not in (self.log.read_text() if self.log.exists() else ""):
                        self.assertLess(time.monotonic(), deadline, "the first start never came up")
                        time.sleep(0.02)
                    self.record.unlink()
                    self.refused_start("SightCircuit is already open.", **environment)
                    self.assertIn("the app's output", self.log.read_text(), "the running app's log was moved")
                finally:
                    hold.unlink(missing_ok=True)
                    first.wait(timeout=20)
                self.assertEqual(first.returncode, 0)
                self.assertEqual(self.start(**environment).returncode, 0, "the lock outlived the app")
                self.record.unlink()
                self.log.unlink()

    def test_what_is_missing_is_said(self):
        self.refused_start("settings are missing")
        self.assertEqual(self.said.read_text().splitlines()[:3], ["--title", "SightCircuit", "--sorry"])
        self.assertIn("settings are missing", self.said.read_text())
        self.installed()
        (self.checkout / MANIFEST).unlink()
        self.refused_start("record of the checked programs is missing")
        (self.checkout / ".venv-replay/bin/python").unlink()
        self.refused_start("programs are not installed")
        self.assertFalse(self.log.exists())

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
