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

    def run_restore(self, confirmation="", backup=None):
        return subprocess.run(
            ["bash", str(SCRIPT)],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": os.defpath, "LC_ALL": "C"},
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

    def test_end_of_input_at_confirmation_cancels_without_writing(self):
        stub_bin = self.home.parent / "stub-bin"
        stub_bin.mkdir()
        calls = self.home.parent / "unexpected-command"
        for name in ("mkdir", "find", "cp"):
            stub = stub_bin / name
            stub.write_text(
                '#!/bin/sh\nprintf "%s\\n" "$0" >> "$HOME/../unexpected-command"\nexit 99\n',
                encoding="utf-8",
            )
            stub.chmod(0o755)
        for partial_answer in ("", "y"):
            with self.subTest(partial_answer=partial_answer):
                result = subprocess.run(
                    ["bash", str(SCRIPT)],
                    cwd=self.home,
                    env={"HOME": str(self.home), "PATH": f"{stub_bin}:{os.defpath}", "LC_ALL": "C"},
                    input=f"{self.backup}\n{partial_answer}",
                    text=True,
                    capture_output=True,
                    timeout=10,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("Restore cancelled.", result.stdout)
                self.assertEqual(result.stderr, "")
                self.assertFalse(calls.exists())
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

    def test_accepts_a_backup_directory_with_trailing_whitespace(self):
        spaced = self.backup.with_name(self.backup.name + " ")
        self.backup.rename(spaced)

        result = self.run_restore("y", backup=spaced)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            (self.home / "Documents" / self.document.name).read_text(encoding="utf-8"),
            "backup content",
        )

    def test_blocked_destination_folder_prevents_changes_to_earlier_folders(self):
        earlier = self.home / "Desktop" / "keep.txt"
        earlier.parent.mkdir()
        earlier.write_text("current desktop content", encoding="utf-8")
        (self.backup / "Desktop" / earlier.name).write_text("backup desktop content", encoding="utf-8")
        conflict = self.home / "Documents"
        conflict.write_text("file blocking the destination", encoding="utf-8")
        before = set(self.home.rglob("*"))

        result = self.run_restore("y")

        self.assertEqual(earlier.read_text(encoding="utf-8"), "current desktop content")
        self.assertEqual(conflict.read_text(encoding="utf-8"), "file blocking the destination")
        self.assertEqual(set(self.home.rglob("*")), before)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"Cannot restore {conflict}: destination is not a directory", result.stderr)
        self.assertNotIn("Restore complete.", result.stdout)

    def test_accepts_an_existing_symlink_to_a_destination_folder(self):
        actual = self.home / "fixture-documents"
        actual.mkdir()
        destination = self.home / "Documents"
        destination.symlink_to(actual)

        result = self.run_restore("y")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(destination.readlink(), actual)
        self.assertEqual((actual / self.document.name).read_text(encoding="utf-8"), "backup content")

    def test_existing_directory_at_file_destination_stops_restore(self):
        conflict = self.home / "Documents" / self.document.name
        conflict.mkdir(parents=True)
        existing = conflict / "keep.txt"
        existing.write_text("current content", encoding="utf-8")
        later = self.backup / "mackup" / "later.txt"
        later.write_text("later backup content", encoding="utf-8")

        result = self.run_restore("y")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot restore Documents/example.txt: destination is a directory", result.stderr)
        self.assertNotIn("Restore complete.", result.stdout)
        self.assertEqual(list(conflict.iterdir()), [existing])
        self.assertEqual(existing.read_text(encoding="utf-8"), "current content")
        self.assertFalse((self.home / later.relative_to(self.backup)).exists())

    def test_restore_copies_files_with_literal_whitespace_and_skips_a_symlink(self):
        unusual = self.backup / "Documents" / "nested folder" / "notes\n2026.txt "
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
