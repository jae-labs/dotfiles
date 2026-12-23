import os
from pathlib import Path
import socket
import subprocess
import tempfile
import unittest


HELPER = Path(__file__).resolve().parents[1] / ".local/bin/git-ssh-sign"
PUBLIC_KEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestKey"


class TestGitSshSign(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="git-sign-", dir="/tmp")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.bin = self.home / "bin"
        self.bin.mkdir()
        self.key = self.home / "signing key.pub"
        self.key.write_text(PUBLIC_KEY + " comment\n")
        self.stub("ssh-add", """#!/bin/sh
case "$SSH_AUTH_SOCK" in
    "$MATCHING_SOCKET") echo 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestKey agent-comment';;
    *) exit 1;;
esac
""")
        self.stub("ssh-keygen", """#!/bin/sh
printf '%s\\n' "${SSH_AUTH_SOCK:-unset}"
printf '%s\\n' "$@"
""")
        self.env = os.environ.copy()
        self.env.update(HOME=str(self.home), PATH=f"{self.bin}:/usr/bin:/bin",
                        SSH_AUTH_SOCK=str(self.home / "selected.sock"))
        self.env.pop("MATCHING_SOCKET", None)

    def stub(self, name, content):
        path = self.bin / name
        path.write_text(content)
        path.chmod(0o755)

    def bitwarden_socket(self, relative_path=".bitwarden-ssh-agent.sock"):
        path = self.home / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        sock = socket.socket(socket.AF_UNIX)
        self.addCleanup(sock.close)
        sock.bind(str(path))
        return str(path)

    def run_helper(self, *args):
        return subprocess.run([str(HELPER), *args], env=self.env,
                              text=True, capture_output=True, timeout=5)

    def test_existing_install_link_still_invokes_signer(self):
        installed = self.bin / "git-ssh-sign"
        installed.symlink_to(HELPER)
        args = ("-Y", "find-principals", "fixture with spaces")
        for path in (installed, HELPER.with_suffix(".sh")):
            with self.subTest(path=path):
                result = subprocess.run([str(path), *args], env=self.env,
                                        text=True, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(),
                                 [self.env["SSH_AUTH_SOCK"], *args])

    def test_selected_agent_with_key_is_preferred(self):
        self.env["MATCHING_SOCKET"] = self.env["SSH_AUTH_SOCK"]
        result = self.run_helper("-Y", "sign", "-n", "git", "-f", str(self.key))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], self.env["SSH_AUTH_SOCK"])
        self.assertEqual(result.stdout.splitlines()[1:], ["-Y", "sign", "-n", "git", "-f", str(self.key)])

    def test_falls_back_to_matching_bitwarden_agent(self):
        bitwarden = self.bitwarden_socket()
        self.env["MATCHING_SOCKET"] = bitwarden
        result = self.run_helper("-Y", "sign", "-f", str(self.key))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], bitwarden)

    def test_falls_back_to_1password_agent_before_bitwarden(self):
        bitwarden = self.bitwarden_socket()
        onepassword = self.bitwarden_socket(
            "Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock")
        self.env["MATCHING_SOCKET"] = onepassword
        result = self.run_helper("-Y", "sign", "-f", str(self.key))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], onepassword)
        self.assertNotEqual(onepassword, bitwarden)

    def test_falls_back_to_store_socket_when_first_has_no_key(self):
        self.bitwarden_socket()
        bitwarden = self.bitwarden_socket(
            "Library/Containers/com.bitwarden.desktop/Data/.bitwarden-ssh-agent.sock")
        self.env["MATCHING_SOCKET"] = bitwarden
        result = self.run_helper("-Y", "sign", "-f", str(self.key))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], bitwarden)

    @unittest.skipIf(os.access("/Applications/1Password.app/Contents/MacOS/op-ssh-sign",
                               os.X_OK), "local 1Password signer is installed")
    def test_missing_key_fails_instead_of_invoking_signer(self):
        self.bitwarden_socket()
        result = self.run_helper("-Y", "sign", "-f", str(self.key))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("no configured SSH agent, 1Password agent or Bitwarden agent exposes", result.stderr)

    def test_private_key_and_other_operations_are_passed_through(self):
        self.key.write_text("-----BEGIN OPENSSH PRIVATE KEY-----\n")
        for args in (("-Y", "sign", "-f", str(self.key)), ("-Y", "verify")):
            with self.subTest(args=args):
                result = self.run_helper(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(),
                                 [self.env["SSH_AUTH_SOCK"], *args])


    def test_incomplete_or_missing_key_file_is_passed_through(self):
        for key_file in (self.key, self.home / "missing.pub"):
            with self.subTest(key_file=key_file):
                self.key.write_text("ssh-ed25519\n")
                args = ("-Y", "sign", "-f", str(key_file))
                result = self.run_helper(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(),
                                 [self.env["SSH_AUTH_SOCK"], *args])

    @unittest.skipIf(os.access("/Applications/1Password.app/Contents/MacOS/op-ssh-sign",
                               os.X_OK), "local 1Password signer is installed")
    def test_non_signing_without_agent_is_passed_to_ssh_keygen(self):
        self.env.pop("SSH_AUTH_SOCK")
        result = self.run_helper("-Y", "verify")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["unset", "-Y", "verify"])


if __name__ == "__main__":
    unittest.main()
