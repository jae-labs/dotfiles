import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "bootstrap/30-gh_extension/main.sh"


class BootstrapGhExtensionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="dotfiles-gh-extensions-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.home = root / "synthetic home"
        self.home.mkdir()
        self.log = self.home / "extensions.log"
        self.script = root / "synthetic checkout" / "main.sh"
        self.script.parent.mkdir()
        self.script.write_bytes(SCRIPT.read_bytes())
        self.entries = self.script.parent / "data/extensions.txt"
        self.entries.parent.mkdir()

        self.bash = shutil.which("bash", path=os.defpath)
        dirname = shutil.which("dirname", path=os.defpath)
        self.assertIsNotNone(self.bash)
        self.assertIsNotNone(dirname)
        self.bin = root / "bin"
        self.bin.mkdir()
        (self.bin / "dirname").symlink_to(dirname)
        gh = self.bin / "gh"
        gh.write_text("""#!/bin/sh
[ "$#" -eq 3 ] && [ "$1" = extension ] && [ "$2" = install ] || exit 99
printf '%s\\n' "$3" >> "$HOME/extensions.log"
if [ "$3" = "${FAIL_EXTENSION:-}" ]; then
  printf '%s\\n' 'Synthetic install failure' >&2
  exit 73
fi
""", encoding="utf-8")
        gh.chmod(0o755)

    def run_install(self, content, **fixture):
        self.entries.write_text(content, encoding="utf-8")
        return subprocess.run(
            [self.bash, str(self.script), "install"],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": str(self.bin), "LC_ALL": "C", **fixture},
            text=True,
            capture_output=True,
            timeout=10,
        )

    def test_installs_final_entry_without_newline_and_preserves_line_policy(self):
        result = self.run_install("# comment\n\nfixture/first\n  fixture/spaces  \nfixture/final")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.log.read_text(encoding="utf-8").splitlines(),
            ["fixture/first", "  fixture/spaces  ", "fixture/final"],
        )
        self.assertIn("GitHub CLI extensions installed successfully!", result.stdout)

    def test_failed_install_of_final_entry_propagates_instead_of_reporting_success(self):
        result = self.run_install("fixture/first\nfixture/final", FAIL_EXTENSION="fixture/final")

        self.assertEqual(result.returncode, 73)
        self.assertEqual(self.log.read_text(encoding="utf-8").splitlines(), ["fixture/first", "fixture/final"])
        self.assertIn("Synthetic install failure", result.stderr)
        self.assertNotIn("GitHub CLI extensions installed successfully!", result.stdout)
