import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ALIASES = Path(__file__).resolve().parents[1] / ".aliases.d/file.zsh"


class ClipboardHelperTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="dotfiles-pbc-")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.clipboard = self.home / "clipboard"
        self.clipboard.write_bytes(b"existing clipboard")
        pbcopy = self.home / "pbcopy"
        pbcopy.write_text('#!/bin/sh\ncat > "$HOME/clipboard"\n', encoding="utf-8")
        pbcopy.chmod(0o755)

    def pbc(self, *args, data=b""):
        return subprocess.run(
            ["zsh", "-f", "-c", 'source "$1"; shift; pbc "$@"', "pbc-test", str(ALIASES), *args],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": f"{self.home}:{os.defpath}", "LC_ALL": "C"},
            input=data,
            capture_output=True,
            timeout=10,
        )

    def test_invalid_file_leaves_existing_clipboard_unchanged(self):
        (self.home / "directory").mkdir()
        for name in ("missing file", "directory"):
            with self.subTest(name=name):
                result = self.pbc(name)

                self.assertEqual(result.returncode, 1)
                self.assertIn(f"pbc: not a readable file: {name}".encode(), result.stderr)
                self.assertEqual(self.clipboard.read_bytes(), b"existing clipboard")

    def test_extra_arguments_leave_existing_clipboard_unchanged(self):
        (self.home / "first").write_bytes(b"not authorized to copy")
        result = self.pbc("first", "extra")

        self.assertEqual(result.returncode, 2)
        self.assertIn(b"Usage: pbc [file|-]", result.stderr)
        self.assertEqual(self.clipboard.read_bytes(), b"existing clipboard")

    def test_copies_file_or_stdin_bytes(self):
        data = b"fixture data\x00\n"
        (self.home / "file with spaces").write_bytes(data)
        for args, stdin in ((("file with spaces",), b""), ((), data), (("-",), data)):
            with self.subTest(args=args):
                self.clipboard.write_bytes(b"prior contents")
                result = self.pbc(*args, data=stdin)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.clipboard.read_bytes(), data)
