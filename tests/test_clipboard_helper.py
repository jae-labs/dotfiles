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

    def test_copies_file_or_stdin_bytes(self):
        data = b"fixture data\x00\n"
        (self.home / "file with spaces").write_bytes(data)
        for args, stdin in ((("file with spaces",), b""), ((), data), (("-",), data)):
            with self.subTest(args=args):
                self.clipboard.write_bytes(b"prior contents")
                result = self.pbc(*args, data=stdin)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.clipboard.read_bytes(), data)
