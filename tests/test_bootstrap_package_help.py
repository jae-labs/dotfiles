import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


BOOTSTRAP = Path(__file__).resolve().parents[1] / "bootstrap"
HELPERS = ("10-brew", "20-mise")


class BootstrapPackageHelperTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="dotfiles-package-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.home = root / "synthetic home"
        self.home.mkdir()
        self.log = self.home / "calls.log"
        self.bin = root / "bin"
        self.bin.mkdir()
        self.checkout = root / "synthetic checkout"
        self.bash = shutil.which("bash", path=os.defpath)
        self.assertIsNotNone(self.bash)
        for command in ("cat", "dirname", "basename"):
            executable = shutil.which(command, path=os.defpath)
            self.assertIsNotNone(executable, command)
            (self.bin / command).symlink_to(executable)
        for helper in HELPERS:
            script = self.checkout / helper / "main.sh"
            script.parent.mkdir(parents=True)
            script.write_bytes((BOOTSTRAP / helper / "main.sh").read_bytes())
        self.brewfile = self.checkout / "10-brew" / "data/Brewfile"
        self.brewfile.parent.mkdir()
        self.brewfile.write_text("# Synthetic package list\n", encoding="utf-8")
        self.stub("curl", """#!/bin/sh
printf '%s\\n' dependency-bootstrap >> "$HOME/calls.log"
printf '%s\\n' 'exit 73'
""")
        self.stub("sh", "#!/bin/sh\nexit 73\n")

    def stub(self, name, source):
        path = self.bin / name
        path.write_text(source, encoding="utf-8")
        path.chmod(0o755)

    def run_helper(self, helper, *args):
        return subprocess.run(
            [self.bash, str(self.checkout / helper / "main.sh"), *args],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": str(self.bin), "LC_ALL": "C"},
            text=True,
            capture_output=True,
            timeout=10,
        )

    def test_usage_and_invalid_commands_do_not_bootstrap_missing_tools(self):
        for helper in HELPERS:
            for args in ((), ("help",), ("-h",), ("--help",), ("unsupported",)):
                with self.subTest(helper=helper, args=args):
                    self.log.unlink(missing_ok=True)

                    result = self.run_helper(helper, *args)

                    self.assertFalse(self.log.exists(), "an informational command tried to bootstrap")
                    self.assertEqual(result.returncode, 1 if args == ("unsupported",) else 0)
                    self.assertIn("Usage:", result.stdout)
                    if args == ("unsupported",):
                        self.assertIn("Unknown command: unsupported", result.stderr)

    def test_explicit_install_still_bootstraps_a_missing_tool(self):
        for helper in HELPERS:
            with self.subTest(helper=helper):
                self.log.unlink(missing_ok=True)

                result = self.run_helper(helper, "install")

                self.assertEqual(result.returncode, 73)
                self.assertEqual(self.log.read_text(encoding="utf-8"), "dependency-bootstrap\n")

    def test_explicit_install_with_available_tools_preserves_arguments(self):
        for tool in ("brew", "mise"):
            self.stub(tool, '#!/bin/sh\nprintf "%s\\n" "$@" >> "$HOME/calls.log"\n')

        self.assertEqual(self.run_helper("10-brew", "install").returncode, 0)
        self.assertEqual(self.run_helper("20-mise", "install").returncode, 0)
        self.assertEqual(
            self.log.read_text(encoding="utf-8").splitlines(),
            ["bundle", "install", f"--file={self.brewfile}", "--no-upgrade", "install"],
        )

    def test_missing_brewfile_stops_install_and_upgrade_before_using_brew(self):
        self.brewfile.unlink()
        for brew_available in (False, True):
            if brew_available:
                self.stub("brew", '#!/bin/sh\nprintf "%s\\n" brew >> "$HOME/calls.log"\nexit 99\n')
            for action in ("install", "upgrade"):
                with self.subTest(brew_available=brew_available, action=action):
                    self.log.unlink(missing_ok=True)
                    result = self.run_helper("10-brew", action)

                    self.assertFalse(self.log.exists(), "missing input tried to use or install brew")
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr, f"Brewfile not found: {self.brewfile}\n")

    def test_brew_upgrade_backup_and_cleanup_preserve_arguments(self):
        self.stub("brew", '#!/bin/sh\nprintf "%s\\n" "$@" >> "$HOME/calls.log"\n')

        self.assertEqual(self.run_helper("10-brew", "upgrade").returncode, 0)
        self.brewfile.unlink()
        self.assertEqual(self.run_helper("10-brew", "backup").returncode, 0)
        self.assertEqual(self.run_helper("10-brew", "cleanup").returncode, 0)

        self.assertEqual(
            self.log.read_text(encoding="utf-8").splitlines(),
            [
                "bundle", "upgrade", f"--file={self.brewfile}", "upgrade",
                "bundle", "dump", f"--file={self.brewfile}", "--force",
                "cleanup",
            ],
        )
