import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ALIASES = Path(__file__).resolve().parents[1] / ".aliases.d/file.zsh"


class ChangeDirectoryHelperTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="dotfiles-cd-")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.destination = self.home / "directory with spaces"
        self.destination.mkdir()
        self.empty_path = self.home / "empty-path"
        self.empty_path.mkdir()
        self.zsh = shutil.which("zsh", path=os.defpath)
        self.assertIsNotNone(self.zsh)

    def shell(self, script, *, interactive=False):
        flags = "-fic" if interactive else "-fc"
        return subprocess.run(
            [self.zsh, flags, 'source "$1"; shift; ' + script, "cd-test", str(ALIASES), str(self.destination)],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": str(self.empty_path), "LC_ALL": "C"},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_uses_builtin_cd_when_zoxide_is_unavailable(self):
        for interactive in (False, True):
            with self.subTest(interactive=interactive):
                result = self.shell('cd "$1" && pwd -P', interactive=interactive)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), str(self.destination.resolve()))

    def test_uses_builtin_cd_in_noninteractive_shell_even_with_zoxide(self):
        result = self.shell('z() { return 73; }; cd "$1" && pwd -P')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(self.destination.resolve()))

    def test_interactive_cd_passes_arguments_and_preserves_zoxide_status(self):
        result = self.shell(
            """z() { printf '%s\\n' "$#" "$1"; return 73; }; cd "$1" """,
            interactive=True,
        )

        self.assertEqual(result.returncode, 73, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["1", str(self.destination)])
