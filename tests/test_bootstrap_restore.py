import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "bootstrap/90-restore/main.sh"
REQUIRED_FOLDERS = (
    ".aws", ".oci", ".config", ".oh-my-zsh", ".ssh",
    "Desktop", "Documents", "mackup",
)


class BootstrapRestoreTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="dotfiles-restore-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.home = root / "synthetic home"
        self.home.mkdir()
        self.backup = root / "synthetic backup"
        for folder in REQUIRED_FOLDERS:
            (self.backup / folder).mkdir(parents=True)
        self.document = self.backup / "Documents" / "example.txt"
        self.document.write_text("backup content", encoding="utf-8")

    def run_restore(self, confirmation="", backup=None, path=os.defpath):
        return subprocess.run(
            ["bash", str(SCRIPT)],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": path, "LC_ALL": "C"},
            input=f"{self.backup if backup is None else backup}\n{confirmation}\n",
            text=True,
            capture_output=True,
            timeout=10,
        )

    def test_requires_confirmation_before_writing_anything(self):
        result = self.run_restore()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Restore cancelled.", result.stdout)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_missing_required_folders_prevent_partial_restore(self):
        (self.backup / ".ssh").rmdir()
        (self.backup / "mackup").rmdir()

        result = self.run_restore("y")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("required folders", result.stdout)
        self.assertIn("  - .ssh\n", result.stdout)
        self.assertIn("  - mackup\n", result.stdout)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_accepts_an_existing_symlink_to_a_destination_folder(self):
        actual = self.home / "fixture-documents"
        actual.mkdir()
        destination = self.home / "Documents"
        destination.symlink_to(actual)

        result = self.run_restore("y")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(destination.readlink(), actual)
        self.assertEqual((actual / self.document.name).read_text(encoding="utf-8"), "backup content")

    def test_restore_copies_binary_files_and_skips_a_symlink(self):
        unusual = self.backup / "Documents" / "nested folder" / "notes 2026.txt"
        unusual.parent.mkdir()
        unusual.write_bytes(b"synthetic document\x00body\n")
        active = self.home / "active.txt"
        active.write_text("current content", encoding="utf-8")
        destination = self.home / "Documents" / self.document.name
        destination.parent.mkdir()
        destination.symlink_to(active)

        result = self.run_restore("Y")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Restore complete.", result.stdout)
        restored = self.home / unusual.relative_to(self.backup)
        self.assertEqual(restored.read_bytes(), unusual.read_bytes())
        self.assertEqual(destination.readlink(), active)
        self.assertEqual(active.read_text(encoding="utf-8"), "current content")

    def test_copy_failure_stops_restore_without_reporting_success(self):
        later_file = self.backup / "mackup" / "later.txt"
        later_file.write_text("later backup content", encoding="utf-8")
        bin_dir = self.home.parent / "bin"
        bin_dir.mkdir()
        copy = bin_dir / "cp"
        copy.write_text(
            "#!/bin/sh\n"
            'printf "%s\\n" "Synthetic copy failure: $1" >&2\n'
            "exit 1\n",
            encoding="utf-8",
        )
        copy.chmod(0o755)

        result = self.run_restore("y", path=f"{bin_dir}:{os.defpath}")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"Synthetic copy failure: {self.document}", result.stderr)
        self.assertNotIn("Restore complete.", result.stdout)
        self.assertFalse((self.home / "Documents" / self.document.name).exists())
        self.assertFalse((self.home / "mackup").exists())
