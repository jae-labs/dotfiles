import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "bootstrap/50-backup/main.sh"
PREVIOUS = 'apps:\n  - name: "Previously saved"\n    copyright: "Original value"\n'


class BootstrapBackupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="dotfiles-backup-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.home = root / "synthetic home"
        self.home.mkdir()
        self.script = root / "synthetic checkout" / "main.sh"
        self.script.parent.mkdir()
        self.script.write_bytes(SCRIPT.read_bytes())
        self.inventory = self.script.parent / "data/macos-apps.yaml"
        self.inventory.parent.mkdir()
        self.inventory.write_text(PREVIOUS, encoding="utf-8")
        self.inventory.chmod(0o644)
        self.bin = root / "bin"
        self.bin.mkdir()
        self.stub("find", """#!/bin/sh
printf '%s\\n' '/Applications/First Fixture.app'
if [ "${FAIL_LIST:-0}" = "1" ]; then
  printf '%s\\n' 'Synthetic directory listing error' >&2
  exit 1
fi
printf '%s\\n' '/Applications/Second Fixture.app'
""")
        self.stub("mdls", """#!/bin/sh
case "$4" in
  *First*) printf '%s\\n' 'Fixture Copyright' ;;
  *Second*)
    if [ "${FAIL_METADATA:-0}" = "1" ]; then
      printf '%s\\n' 'Synthetic metadata read error' >&2
      exit 1
    fi
    printf '%s\\n' '(null)'
    ;;
  *) exit 2 ;;
esac
""")
        self.stub("mackup", """#!/bin/sh
printf '%s\\n' "$@" > "$HOME/mackup.log"
if [ "${FAIL_MACKUP:-0}" = "1" ]; then
  printf '%s\\n' 'Synthetic Mackup failure' >&2
  exit 23
fi
""")

    def stub(self, name, source):
        path = self.bin / name
        path.write_text(source, encoding="utf-8")
        path.chmod(0o755)

    def run_backup(self, **fixture):
        return subprocess.run(
            ["bash", "-c", 'umask 027; exec bash "$@"', "backup-fixture", str(self.script), "backup"],
            cwd=self.home,
            env={"HOME": str(self.home), "PATH": f"{self.bin}:{os.defpath}", "LC_ALL": "C", **fixture},
            text=True,
            capture_output=True,
            timeout=10,
        )

    def test_directory_at_inventory_destination_is_not_used_for_staging(self):
        self.inventory.unlink()
        self.inventory.mkdir()

        result = self.run_backup()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(self.inventory), result.stderr)
        self.assertEqual(list(self.inventory.iterdir()), [])
        self.assertEqual(list(self.inventory.parent.iterdir()), [self.inventory])
        self.assertFalse((self.home / "mackup.log").exists())

    def test_successful_inventory_replaces_snapshot_and_invokes_mackup(self):
        result = self.run_backup()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.inventory.read_text(encoding="utf-8"),
            'apps:\n  - name: "First Fixture"\n    copyright: "Fixture Copyright"\n'
            '  - name: "Second Fixture"\n    copyright: "Unknown"\n',
        )
        self.assertEqual(list(self.inventory.parent.iterdir()), [self.inventory])
        self.assertEqual(self.inventory.stat().st_mode & 0o777, 0o644)
        self.assertEqual((self.home / "mackup.log").read_text(encoding="utf-8"), "backup\n--force\n")

    def test_new_inventory_uses_caller_umask(self):
        self.inventory.unlink()

        result = self.run_backup()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.inventory.stat().st_mode & 0o777, 0o640)
        self.assertEqual(list(self.inventory.parent.iterdir()), [self.inventory])

    def test_inventory_errors_stop_before_mackup(self):
        for flag, message in (
            ("FAIL_LIST", "Synthetic directory listing error"),
            ("FAIL_METADATA", "Synthetic metadata read error"),
        ):
            with self.subTest(flag=flag):
                result = self.run_backup(**{flag: "1"})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertNotIn("Backed up app list", result.stdout)
                self.assertFalse((self.home / "mackup.log").exists())

    def test_backup_propagates_mackup_failure_after_inventory_export(self):
        result = self.run_backup(FAIL_MACKUP="1")

        self.assertEqual(result.returncode, 23, result.stdout + result.stderr)
        self.assertIn("Synthetic Mackup failure", result.stderr)
        self.assertEqual((self.home / "mackup.log").read_text(encoding="utf-8"), "backup\n--force\n")
        self.assertIn('  - name: "Second Fixture"\n', self.inventory.read_text(encoding="utf-8"))
