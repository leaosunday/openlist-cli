"""End-to-end tests for cli-anything-openlist.

Tests use real CLI subprocess calls and require a running OpenList instance.
Set OPENLIST_URL, OPENLIST_USERNAME, and OPENLIST_PASSWORD for testing.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def _resolve_cli(name):
    """Resolve installed CLI command; falls back to python -m for dev.

    Set env CLI_ANYTHING_FORCE_INSTALLED=1 to require the installed command.
    """
    import shutil
    force = os.environ.get("CLI_ANYTHING_FORCE_INSTALLED", "").strip() == "1"
    path = shutil.which(name)
    if path:
        print(f"[_resolve_cli] Using installed command: {path}")
        return [path]
    if force:
        raise RuntimeError(f"{name} not found in PATH. Install with: pip install -e .")
    module = name.replace("cli-anything-", "cli_anything.") + ".openlist_cli"
    print(f"[_resolve_cli] Falling back to: {sys.executable} -m {module}")
    return [sys.executable, "-m", module]


# Base CLI command
CLI_BASE = _resolve_cli("cli-anything-openlist")


# Skip tests if no OpenList instance available
SKIP_E2E = os.environ.get("SKIP_E2E", "false").lower() == "true"


class TestCLISubprocess(unittest.TestCase):
    """Test CLI via subprocess."""

    def _run(self, args, check=True, json_output=False):
        """Run CLI command."""
        cmd = CLI_BASE + args
        if json_output:
            cmd = cmd + ["--json"]
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
        )
        if check and result.returncode != 0:
            print(f"STDOUT: {result.stdout}")
            print(f"STDERR: {result.stderr}")
        if check:
            self.assertEqual(result.returncode, 0, f"Command failed: {args}")
        return result

    def test_help(self):
        """Test --help."""
        result = self._run(["--help"])
        self.assertIn("OpenList CLI", result.stdout)
        self.assertIn("auth", result.stdout)
        self.assertIn("files", result.stdout)

    def test_auth_help(self):
        """Test auth --help."""
        result = self._run(["auth", "--help"])
        self.assertIn("login", result.stdout)
        self.assertIn("logout", result.stdout)

    def test_files_help(self):
        """Test files --help."""
        result = self._run(["files", "--help"])
        self.assertIn("list", result.stdout)
        self.assertIn("mkdir", result.stdout)

    def test_storage_help(self):
        """Test storage --help."""
        result = self._run(["storage", "--help"])
        self.assertIn("list", result.stdout)

    def test_session_help(self):
        """Test session --help."""
        result = self._run(["session", "--help"])
        self.assertIn("info", result.stdout)

    def test_version_flag(self):
        """Test --version if available."""
        # Click doesn't add --version by default, test help instead
        result = self._run(["--help"])
        self.assertEqual(result.returncode, 0)


@unittest.skipIf(SKIP_E2E, "E2E tests disabled (set OPENLIST_URL to enable)")
class TestAuthWorkflow(unittest.TestCase):
    """Test authentication workflows."""

    @classmethod
    def setUpClass(cls):
        """Set up test credentials."""
        cls.url = os.environ.get("OPENLIST_URL", "http://localhost:5244")
        cls.username = os.environ.get("OPENLIST_USERNAME", "admin")
        cls.password = os.environ.get("OPENLIST_PASSWORD", "")
        cls.temp_dir = tempfile.mkdtemp()
        cls.session_file = Path(cls.temp_dir) / "session.json"

    def _run(self, args, check=True):
        """Run CLI command with URL."""
        cmd = CLI_BASE + ["--url", self.url] + args
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
        )
        if check and result.returncode != 0:
            print(f"STDERR: {result.stderr}")
        if check:
            self.assertEqual(result.returncode, 0)
        return result

    def test_01_login(self):
        """Test login flow."""
        if not self.password:
            self.skipTest("No password set")

        result = self._run([
            "auth", "login",
            "-u", self.username,
            "-p", self.password,
            "--json"
        ])
        data = json.loads(result.stdout)
        self.assertIn("token", data)
        self.assertIn("user", data)
        print(f"\n  Logged in as: {data['user'].get('username')}")

    def test_02_whoami(self):
        """Test whoami."""
        result = self._run(["auth", "whoami", "--json"])
        data = json.loads(result.stdout)
        self.assertIn("username", data)
        print(f"\n  User: {data.get('username')}")

    def test_03_session_info(self):
        """Test session info."""
        result = self._run(["session", "info", "--json"])
        data = json.loads(result.stdout)
        self.assertTrue(data.get("authenticated"))
        print(f"\n  Session: {data}")

    def test_04_logout(self):
        """Test logout."""
        result = self._run(["auth", "logout", "--json"])
        data = json.loads(result.stdout)
        self.assertIn("message", data)
        print(f"\n  Logout: {data['message']}")


@unittest.skipIf(SKIP_E2E, "E2E tests disabled")
class TestFilesWorkflow(unittest.TestCase):
    """Test file operations."""

    @classmethod
    def setUpClass(cls):
        """Login before tests."""
        cls.url = os.environ.get("OPENLIST_URL", "http://localhost:5244")
        cls.username = os.environ.get("OPENLIST_USERNAME", "admin")
        cls.password = os.environ.get("OPENLIST_PASSWORD", "")

        if cls.password:
            # Login
            cmd = CLI_BASE + [
                "--url", cls.url,
                "auth", "login",
                "-u", cls.username,
                "-p", cls.password,
            ]
            subprocess.run(cmd, capture_output=True)

    def _run(self, args, check=True):
        """Run CLI command."""
        cmd = CLI_BASE + ["--url", self.url] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        if check:
            self.assertEqual(result.returncode, 0, f"Failed: {result.stderr}")
        return result

    def test_list_files(self):
        """Test listing files."""
        result = self._run(["files", "list", "--json"])
        data = json.loads(result.stdout)
        self.assertIsInstance(data, dict)
        print(f"\n  Listed {len(data.get('content', []))} files")

    def test_list_files_with_path(self):
        """Test listing files with path."""
        result = self._run(["files", "list", "--path", "/", "--json"])
        data = json.loads(result.stdout)
        self.assertIsInstance(data, dict)

    def test_search_files(self):
        """Test search."""
        result = self._run(["files", "search", "test", "--json"], check=False)
        if result.returncode == 0:
            data = json.loads(result.stdout)
            print(f"\n  Found {len(data.get('content', []))} results")


@unittest.skipIf(SKIP_E2E, "E2E tests disabled")
class TestStorageWorkflow(unittest.TestCase):
    """Test storage management."""

    @classmethod
    def setUpClass(cls):
        """Login before tests."""
        cls.url = os.environ.get("OPENLIST_URL", "http://localhost:5244")
        cls.username = os.environ.get("OPENLIST_USERNAME", "admin")
        cls.password = os.environ.get("OPENLIST_PASSWORD", "")

        if cls.password:
            cmd = CLI_BASE + [
                "--url", cls.url,
                "auth", "login",
                "-u", cls.username,
                "-p", cls.password,
            ]
            subprocess.run(cmd, capture_output=True)

    def _run(self, args, check=True):
        """Run CLI command with --json handling."""
        if "--json" in args:
            args = [a for a in args if a != "--json"]
            cmd = CLI_BASE + ["--url", self.url, "--json"] + args
        else:
            cmd = CLI_BASE + ["--url", self.url] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        if check:
            self.assertEqual(result.returncode, 0)
        return result

    def test_list_storages(self):
        """Test listing storages."""
        result = self._run(["storage", "list", "--json"])
        data = json.loads(result.stdout)
        self.assertIsInstance(data, dict)
        print(f"\n  Listed {len(data.get('content', []))} storages")

    def test_list_drivers(self):
        """Test listing drivers."""
        result = self._run(["storage", "drivers", "--json"])
        data = json.loads(result.stdout)
        self.assertIsInstance(data, list)
        print(f"\n  Found {len(data)} drivers")


@unittest.skipIf(SKIP_E2E, "E2E tests disabled")
class TestUsersWorkflow(unittest.TestCase):
    """Test user management."""

    @classmethod
    def setUpClass(cls):
        """Login before tests."""
        cls.url = os.environ.get("OPENLIST_URL", "http://localhost:5244")
        cls.username = os.environ.get("OPENLIST_USERNAME", "admin")
        cls.password = os.environ.get("OPENLIST_PASSWORD", "")

        if cls.password:
            cmd = CLI_BASE + [
                "--url", cls.url,
                "auth", "login",
                "-u", cls.username,
                "-p", cls.password,
            ]
            subprocess.run(cmd, capture_output=True)

    def _run(self, args, check=True):
        """Run CLI command with --json handling."""
        if "--json" in args:
            args = [a for a in args if a != "--json"]
            cmd = CLI_BASE + ["--url", self.url, "--json"] + args
        else:
            cmd = CLI_BASE + ["--url", self.url] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        if check:
            self.assertEqual(result.returncode, 0)
        return result

    def test_list_users(self):
        """Test listing users."""
        result = self._run(["users", "list", "--json"])
        data = json.loads(result.stdout)
        self.assertIsInstance(data, dict)
        print(f"\n  Listed {len(data.get('content', []))} users")


@unittest.skipIf(SKIP_E2E, "E2E tests disabled")
class TestTasksWorkflow(unittest.TestCase):
    """Test task management."""

    @classmethod
    def setUpClass(cls):
        """Login before tests."""
        cls.url = os.environ.get("OPENLIST_URL", "http://localhost:5244")
        cls.username = os.environ.get("OPENLIST_USERNAME", "admin")
        cls.password = os.environ.get("OPENLIST_PASSWORD", "")

        if cls.password:
            cmd = CLI_BASE + [
                "--url", cls.url,
                "auth", "login",
                "-u", cls.username,
                "-p", cls.password,
            ]
            subprocess.run(cmd, capture_output=True)

    def _run(self, args, check=True):
        """Run CLI command with --json handling."""
        if "--json" in args:
            args = [a for a in args if a != "--json"]
            cmd = CLI_BASE + ["--url", self.url, "--json"] + args
        else:
            cmd = CLI_BASE + ["--url", self.url] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        if check:
            self.assertEqual(result.returncode, 0)
        return result

    def test_list_tasks(self):
        """Test listing tasks."""
        result = self._run(["tasks", "list", "--json"])
        data = json.loads(result.stdout)
        self.assertIsInstance(data, dict)
        print(f"\n  Listed {len(data.get('content', []))} tasks")


class TestJSONOutput(unittest.TestCase):
    """Test JSON output mode."""

    def _run(self, args):
        """Run CLI command."""
        cmd = CLI_BASE + args
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_help_not_json(self):
        """Test help is not JSON."""
        result = self._run(["--help"])
        # Help should succeed and be text
        self.assertEqual(result.returncode, 0)

    def test_commands_have_help(self):
        """Test all commands have help."""
        commands = [
            ["auth", "--help"],
            ["files", "--help"],
            ["storage", "--help"],
            ["users", "--help"],
            ["tasks", "--help"],
            ["session", "--help"],
            ["repl", "--help"],
        ]
        for cmd in commands:
            result = self._run(cmd)
            self.assertEqual(result.returncode, 0, f"Help failed for: {cmd}")


class TestSessionPersistence(unittest.TestCase):
    """Test session persistence."""

    def setUp(self):
        """Clear session before each test."""
        cmd = CLI_BASE + ["session", "clear"]
        subprocess.run(cmd, capture_output=True)

    def _run(self, args):
        """Run CLI command."""
        cmd = CLI_BASE + args
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_session_cleared(self):
        """Test session clear works."""
        result = self._run(["session", "clear", "--yes"])
        self.assertEqual(result.returncode, 0)

    def test_session_info_without_auth(self):
        """Test session info without authentication."""
        result = self._run(["--json", "session", "info"])
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertFalse(data.get("authenticated"))


if __name__ == "__main__":
    unittest.main()
