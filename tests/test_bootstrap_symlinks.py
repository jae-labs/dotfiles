import os
from pathlib import Path
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "bootstrap/40-symlink/main.sh"
THEME = Path(".config/eza/theme.yml")
EDITOR = Path("Library/Application Support/Code/User/settings.json")
LOCAL_THEME = "local_theme: keep me\n"


class BootstrapSymlinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="dotfiles-test-")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "synthetic home"
        self.home.mkdir()

    def run_bootstrap(self, command, path=os.defpath, script=SCRIPT):
        return subprocess.run(
            ["bash", str(script), command],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": path, "LC_ALL": "C"},
            text=True,
            capture_output=True,
            timeout=10,
        )

    def create_local_theme(self):
        target = self.home / THEME
        target.parent.mkdir(parents=True)
        target.write_text(LOCAL_THEME, encoding="utf-8")
        return target

    def assert_link_to_repo(self, path):
        target = self.home / path
        self.assertTrue(target.is_symlink(), target)
        self.assertEqual(target.resolve(), (REPO / path).resolve())
        self.assertEqual(target.read_bytes(), (REPO / path).read_bytes())

    def test_install_links_nested_files_and_can_be_repeated(self):
        for _ in range(2):
            result = self.run_bootstrap("install")
            self.assertEqual(result.returncode, 0, result.stderr)
            for path in (THEME, EDITOR):
                with self.subTest(path=path):
                    self.assert_link_to_repo(path)
                    self.assertEqual(list((self.home / path).parent.glob("*.bak.*")), [])

    def test_install_refuses_to_replace_a_local_file(self):
        target = self.create_local_theme()

        result = self.run_bootstrap("install")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(target), result.stderr)
        self.assertFalse(target.is_symlink())
        self.assertEqual(target.read_text(encoding="utf-8"), LOCAL_THEME)
        self.assertEqual(list(target.parent.iterdir()), [target])

    def test_force_install_does_not_change_home_if_a_later_source_is_missing(self):
        target = self.create_local_theme()
        checkout = self.home.parent / "synthetic checkout"
        script = checkout / SCRIPT.relative_to(REPO)
        script.parent.mkdir(parents=True)
        script.write_bytes(SCRIPT.read_bytes())
        theme_source = checkout / THEME
        theme_source.parent.mkdir(parents=True)
        theme_source.write_text("checkout theme\n", encoding="utf-8")
        missing = checkout / ".config/gh/config.yml"
        before = set(self.home.rglob("*"))

        result = self.run_bootstrap("force-install", script=script)

        self.assertFalse(target.is_symlink(), "force-install replaced the original file")
        self.assertEqual(target.read_text(encoding="utf-8"), LOCAL_THEME)
        self.assertEqual(set(self.home.rglob("*")), before)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"Missing dotfile source: {missing}", result.stderr)

    def test_force_install_keeps_a_backup_of_the_replaced_file(self):
        target = self.create_local_theme()

        result = self.run_bootstrap("force-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_link_to_repo(THEME)
        backups = list(target.parent.glob(f"{target.name}.bak.*"))
        self.assertEqual(len(backups), 1)
        self.assertFalse(backups[0].is_symlink())
        self.assertEqual(backups[0].read_text(encoding="utf-8"), LOCAL_THEME)

    def test_install_refuses_to_replace_a_dangling_symlink(self):
        target = self.home / THEME
        target.parent.mkdir(parents=True)
        previous = Path("missing-theme.yml")
        target.symlink_to(previous)

        result = self.run_bootstrap("install")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(target), result.stderr)
        self.assertEqual(target.readlink(), previous)
        self.assertEqual(list(target.parent.iterdir()), [target])

    def test_force_install_backs_up_the_link_without_touching_its_referent(self):
        target = self.home / THEME
        target.parent.mkdir(parents=True)
        previous = target.with_name("custom-theme.yml")
        previous.write_text(LOCAL_THEME, encoding="utf-8")
        target.symlink_to(previous.name)

        result = self.run_bootstrap("force-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_link_to_repo(THEME)
        backups = list(target.parent.glob(f"{target.name}.bak.*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].readlink(), Path(previous.name))
        self.assertEqual(previous.read_text(encoding="utf-8"), LOCAL_THEME)

    def test_dry_run_reports_work_without_creating_links_or_backups(self):
        target = self.create_local_theme()
        before = set(self.home.rglob("*"))

        result = self.run_bootstrap("dry-run")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"[DRY RUN] BAK {target} -> {target}.bak.", result.stdout)
        self.assertIn(f"[DRY RUN] NEW {self.home / EDITOR} -> {REPO / EDITOR}", result.stdout)
        self.assertEqual(set(self.home.rglob("*")), before)
        self.assertFalse(target.is_symlink())
        self.assertEqual(target.read_text(encoding="utf-8"), LOCAL_THEME)

    def test_force_install_preserves_existing_backup_with_same_timestamp(self):
        target = self.create_local_theme()
        original_backup = target.with_name(f"{target.name}.bak.123")
        original_backup.write_text("older backup\n", encoding="utf-8")
        bin_dir = self.home / "bin"
        bin_dir.mkdir()
        date = bin_dir / "date"
        date.write_text("#!/bin/sh\nprintf '123\\n'\n", encoding="utf-8")
        date.chmod(0o755)

        result = self.run_bootstrap("force-install", path=f"{bin_dir}:{os.defpath}")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_link_to_repo(THEME)
        self.assertEqual(original_backup.read_text(encoding="utf-8"), "older backup\n")
        backups = set(target.parent.glob(f"{target.name}.bak.*")) - {original_backup}
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups.pop().read_text(encoding="utf-8"), LOCAL_THEME)
