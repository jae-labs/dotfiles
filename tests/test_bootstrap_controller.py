import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CONTROLLER = Path(__file__).resolve().parents[1] / "bootstrap" / "main.sh"
HELPERS = ("10-brew", "20-mise", "30-gh_extension", "40-symlink", "50-backup")
HELPER_SCRIPT = """#!/usr/bin/env bash
set -eu
helper=${0%/*}
helper=${helper##*/}
printf '%s %s\\n' "$helper" "$1" >> "$HOME/trace"
if [[ "$helper" == "$FAIL_HELPER" ]]; then
  printf '%s\\n' 'Synthetic Mise setup failed' >&2
  exit 73
fi
"""


class BootstrapControllerTest(unittest.TestCase):
    def run_install(self, fail_helper="", *, action="install"):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            home = root / "home"
            home.mkdir()
            bootstrap = root / "bootstrap"
            bootstrap.mkdir()
            controller = bootstrap / "main.sh"
            shutil.copyfile(CONTROLLER, controller)
            for name in HELPERS:
                helper_dir = bootstrap / name
                helper_dir.mkdir()
                helper = helper_dir / "main.sh"
                helper.write_text(HELPER_SCRIPT, encoding="utf-8")
                helper.chmod(0o755)
            result = subprocess.run(
                ["bash", "./bootstrap/main.sh", action],
                cwd=root,
                env={"PATH": os.defpath, "HOME": str(home), "FAIL_HELPER": fail_helper},
                capture_output=True,
                text=True,
                timeout=10,
            )
            trace = (home / "trace").read_text(encoding="utf-8").splitlines()
            return result, trace

    def test_install_stops_at_failed_helper(self):
        result, trace = self.run_install(fail_helper="20-mise")

        self.assertEqual(result.returncode, 73)
        self.assertIn("Synthetic Mise setup failed", result.stderr)
        self.assertNotIn("completed successfully", result.stdout)
        self.assertEqual(trace, ["10-brew install", "20-mise install"])

    def test_install_runs_all_helpers_on_success(self):
        result, trace = self.run_install()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("completed successfully", result.stdout)
        self.assertEqual(
            trace,
            [f"{name} install" for name in HELPERS[:-1]] + ["50-backup backup"],
        )

    def test_force_install_passes_force_only_to_the_symlink_helper(self):
        result, trace = self.run_install(action="force-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Bootstrap force installation completed successfully!", result.stdout)
        self.assertEqual(
            trace,
            [
                "10-brew install",
                "20-mise install",
                "30-gh_extension install",
                "40-symlink force-install",
                "50-backup backup",
            ],
        )
