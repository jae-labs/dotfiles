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
    def run_controller(self, fail_helper="", *, action="install"):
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
        result, trace = self.run_controller(fail_helper="20-mise")

        self.assertEqual(result.returncode, 73)
        self.assertIn("Synthetic Mise setup failed", result.stderr)
        self.assertNotIn("completed successfully", result.stdout)
        self.assertEqual(trace, ["10-brew install", "20-mise install"])

    def test_install_runs_all_helpers_on_success(self):
        result, trace = self.run_controller()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("completed successfully", result.stdout)
        self.assertEqual(
            trace,
            [f"{name} install" for name in HELPERS[:-1]] + ["50-backup backup"],
        )

    def test_force_install_passes_force_only_to_the_symlink_helper(self):
        result, trace = self.run_controller(action="force-install")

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


    def test_upgrade_refreshes_links_without_backing_up_or_forcing_them(self):
        result, trace = self.run_controller(action="upgrade")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Bootstrap upgrade completed successfully!", result.stdout)
        self.assertEqual(
            trace,
            [
                "10-brew upgrade",
                "20-mise upgrade",
                "30-gh_extension upgrade",
                "40-symlink install",
            ],
        )

    def test_cleanup_only_passes_cleanup_to_brew_and_mise(self):
        result, trace = self.run_controller(action="cleanup")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Bootstrap cleanup completed successfully!", result.stdout)
        self.assertEqual(trace, ["10-brew cleanup", "20-mise cleanup"])
