"""Unit tests for cli-anything-openlist core modules.

Tests use synthetic data and mock API responses.
No external dependencies required.
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open

# Ensure we can import the package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cli_anything.openlist.core.session import Session
from cli_anything.openlist.core import auth, files, storage
from cli_anything.openlist.utils.openlist_backend import (
    OpenListClient,
    OpenListError,
    AuthenticationError,
)


class TestSession(unittest.TestCase):
    """Test Session module."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.session_file = Path(self.temp_dir) / "test_session.json"

    def tearDown(self):
        """Clean up test fixtures."""
        if self.session_file.exists():
            self.session_file.unlink()
        os.rmdir(self.temp_dir)

    def test_session_init_default_path(self):
        """Test Session init with default path."""
        session = Session()
        self.assertIn(".cli-anything-openlist", str(session.session_file))

    def test_session_init_custom_path(self):
        """Test Session init with custom path."""
        session = Session(str(self.session_file))
        self.assertEqual(session.session_file, self.session_file)

    def test_session_ensure_dir(self):
        """Test _ensure_dir creates directory."""
        session = Session(str(self.session_file))
        session._ensure_dir()
        self.assertTrue(self.session_file.parent.exists())

    def test_session_save_and_load(self):
        """Test save and load with file locking."""
        session = Session(str(self.session_file))
        session.base_url = "http://test.example.com"
        session.token = "test_token_123"
        session.current_path = "/test/path"
        session.user_info = {"username": "testuser"}

        session.save()

        # Load in new session
        new_session = Session(str(self.session_file))
        loaded = new_session.load()

        self.assertTrue(loaded)
        self.assertEqual(new_session.base_url, "http://test.example.com")
        self.assertEqual(new_session.token, "test_token_123")
        self.assertEqual(new_session.current_path, "/test/path")
        self.assertEqual(new_session.user_info["username"], "testuser")

    def test_session_is_authenticated_true(self):
        """Test is_authenticated returns True with token."""
        session = Session()
        session.token = "valid_token"
        self.assertTrue(session.is_authenticated())

    def test_session_is_authenticated_false(self):
        """Test is_authenticated returns False without token."""
        session = Session()
        session.token = ""
        self.assertFalse(session.is_authenticated())

    def test_session_clear(self):
        """Test clear removes all data."""
        session = Session(str(self.session_file))
        session.base_url = "http://test.example.com"
        session.token = "test_token"
        session.save()

        session.clear()

        self.assertEqual(session.base_url, "")
        self.assertEqual(session.token, "")
        self.assertEqual(session.current_path, "/")
        self.assertFalse(self.session_file.exists())

    def test_session_cd_absolute(self):
        """Test cd with absolute path."""
        session = Session()
        result = session.cd("/absolute/path")
        self.assertEqual(result, "/absolute/path")
        self.assertEqual(session.current_path, "/absolute/path")

    def test_session_cd_relative(self):
        """Test cd with relative path."""
        session = Session()
        session.current_path = "/home"
        result = session.cd("documents")
        self.assertEqual(result, "/home/documents")

    def test_session_cd_parent(self):
        """Test cd with parent directory."""
        session = Session()
        session.current_path = "/home/user/docs"
        result = session.cd("..")
        self.assertEqual(result, "/home/user")

    def test_session_cd_complex(self):
        """Test cd with complex path."""
        session = Session()
        session.current_path = "/home/user"
        result = session.cd("../other/./file")
        self.assertEqual(result, "/home/other/file")

    def test_session_info(self):
        """Test info returns correct data."""
        session = Session()
        session.base_url = "http://test.com"
        session.token = "token"
        session.current_path = "/test"
        session.user_info = {"username": "testuser", "role": 2}

        info = session.info()

        self.assertEqual(info["base_url"], "http://test.com")
        self.assertTrue(info["authenticated"])
        self.assertEqual(info["current_path"], "/test")
        self.assertEqual(info["user"], "testuser")
        self.assertEqual(info["role"], "admin")

    def test_session_get_client_kwargs(self):
        """Test get_client_kwargs."""
        session = Session()
        session.base_url = "http://test.com"
        session.token = "token123"

        kwargs = session.get_client_kwargs()

        self.assertEqual(kwargs["base_url"], "http://test.com")
        self.assertEqual(kwargs["token"], "token123")


class TestAuthModule(unittest.TestCase):
    """Test auth module."""

    @patch("cli_anything.openlist.core.auth.OpenListClient")
    def test_login_success(self, mock_client_class):
        """Test successful login."""
        mock_client = MagicMock()
        mock_client.login.return_value = "new_token_123"
        mock_client.get_current_user.return_value = {
            "code": 200,
            "data": {"username": "testuser", "role": 2}
        }
        mock_client_class.return_value = mock_client

        session = Session()
        result = auth.login(session, "testuser", "password123", "http://test.com")

        self.assertEqual(result["token"], "new_token_123")
        self.assertEqual(result["user"]["username"], "testuser")
        self.assertEqual(session.token, "new_token_123")
        self.assertEqual(session.base_url, "http://test.com")

    @patch("cli_anything.openlist.core.auth.OpenListClient")
    def test_login_failure(self, mock_client_class):
        """Test failed login."""
        mock_client = MagicMock()
        mock_client.login.side_effect = AuthenticationError("Invalid credentials")
        mock_client_class.return_value = mock_client

        session = Session()
        with self.assertRaises(OpenListError):
            auth.login(session, "testuser", "wrongpass")

    @patch("cli_anything.openlist.core.auth.OpenListClient")
    def test_logout(self, mock_client_class):
        """Test logout."""
        mock_client = MagicMock()
        mock_client.logout.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "existing_token"
        session.base_url = "http://test.com"

        result = auth.logout(session)

        self.assertEqual(session.token, "")
        self.assertIn("message", result)

    @patch("cli_anything.openlist.core.auth.OpenListClient")
    def test_whoami_success(self, mock_client_class):
        """Test whoami success."""
        mock_client = MagicMock()
        mock_client.get_current_user.return_value = {
            "code": 200,
            "data": {"username": "testuser", "role": 2}
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid_token"
        session.base_url = "http://test.com"

        result = auth.whoami(session)

        self.assertEqual(result["username"], "testuser")

    def test_whoami_not_authenticated(self):
        """Test whoami without token."""
        session = Session()
        session.token = ""

        with self.assertRaises(OpenListError) as context:
            auth.whoami(session)

        self.assertIn("Not authenticated", str(context.exception))

    @patch("cli_anything.openlist.core.auth.OpenListClient")
    def test_check_auth_valid(self, mock_client_class):
        """Test check_auth with valid token."""
        mock_client = MagicMock()
        mock_client.get_current_user.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        self.assertTrue(auth.check_auth(session))

    @patch("cli_anything.openlist.core.auth.OpenListClient")
    def test_check_auth_invalid(self, mock_client_class):
        """Test check_auth with invalid token."""
        mock_client = MagicMock()
        mock_client.get_current_user.side_effect = OpenListError("Invalid token")
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "invalid"
        session.base_url = "http://test.com"

        self.assertFalse(auth.check_auth(session))


class TestFilesModule(unittest.TestCase):
    """Test files module."""

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_list_files_success(self, mock_client_class):
        """Test list_files success."""
        mock_client = MagicMock()
        mock_client.list_files.return_value = {
            "code": 200,
            "data": {
                "content": [
                    {"name": "file1.txt", "size": 100, "is_dir": False},
                    {"name": "folder1", "size": 0, "is_dir": True}
                ],
                "total": 2
            }
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.base_url = "http://test.com"

        result = files.list_files(session, "/")

        self.assertEqual(len(result["content"]), 2)
        self.assertEqual(result["content"][0]["name"], "file1.txt")

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_list_files_error(self, mock_client_class):
        """Test list_files error."""
        mock_client = MagicMock()
        mock_client.list_files.return_value = {
            "code": 500,
            "message": "Server error"
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.base_url = "http://test.com"

        with self.assertRaises(OpenListError):
            files.list_files(session, "/")

    def test_list_files_no_url(self):
        """Test list_files without base_url."""
        session = Session()
        session.base_url = ""

        with self.assertRaises(OpenListError) as context:
            files.list_files(session, "/")

        self.assertIn("Not connected", str(context.exception))

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_mkdir_success(self, mock_client_class):
        """Test mkdir success."""
        mock_client = MagicMock()
        mock_client.mkdir.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = files.mkdir(session, "/new/folder")

        self.assertTrue(result["success"])
        self.assertEqual(result["path"], "/new/folder")

    def test_mkdir_not_authenticated(self):
        """Test mkdir without authentication."""
        session = Session()
        session.token = ""

        with self.assertRaises(OpenListError) as context:
            files.mkdir(session, "/test")

        self.assertIn("Not authenticated", str(context.exception))

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_rename_success(self, mock_client_class):
        """Test rename success."""
        mock_client = MagicMock()
        mock_client.rename.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = files.rename(session, "/old/name", "new_name")

        self.assertTrue(result["success"])

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_move_success(self, mock_client_class):
        """Test move success."""
        mock_client = MagicMock()
        mock_client.move.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = files.move(session, "/src", "/dst", ["file1.txt", "file2.txt"])

        self.assertTrue(result["success"])
        self.assertEqual(len(result["moved"]), 2)

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_copy_success(self, mock_client_class):
        """Test copy success."""
        mock_client = MagicMock()
        mock_client.copy.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = files.copy(session, "/src", "/dst", ["file.txt"])

        self.assertTrue(result["success"])

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_remove_success(self, mock_client_class):
        """Test remove success."""
        mock_client = MagicMock()
        mock_client.remove.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = files.remove(session, "/parent", ["file1.txt", "file2.txt"])

        self.assertTrue(result["success"])
        self.assertEqual(len(result["deleted"]), 2)

    @patch("cli_anything.openlist.core.files.OpenListClient")
    def test_search_success(self, mock_client_class):
        """Test search success."""
        mock_client = MagicMock()
        mock_client.search.return_value = {
            "code": 200,
            "data": {
                "content": [
                    {"name": "report.pdf", "path": "/docs"},
                    {"name": "report.txt", "path": "/notes"}
                ],
                "total": 2
            }
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.base_url = "http://test.com"

        result = files.search(session, "report")

        self.assertEqual(len(result["content"]), 2)


class TestStorageModule(unittest.TestCase):
    """Test storage module."""

    @patch("cli_anything.openlist.core.storage.OpenListClient")
    def test_list_storages_success(self, mock_client_class):
        """Test list_storages success."""
        mock_client = MagicMock()
        mock_client.list_storages.return_value = {
            "code": 200,
            "data": {
                "content": [
                    {"id": 1, "driver": "Local", "mount_path": "/local", "disabled": False},
                    {"id": 2, "driver": "Aliyundrive", "mount_path": "/cloud", "disabled": True}
                ]
            }
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = storage.list_storages(session)

        self.assertEqual(len(result["content"]), 2)

    @patch("cli_anything.openlist.core.storage.OpenListClient")
    def test_get_storage_success(self, mock_client_class):
        """Test get_storage success."""
        mock_client = MagicMock()
        mock_client.get_storage.return_value = {
            "code": 200,
            "data": {"id": 1, "driver": "Local", "mount_path": "/local"}
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = storage.get_storage(session, 1)

        self.assertEqual(result["id"], 1)

    @patch("cli_anything.openlist.core.storage.OpenListClient")
    def test_enable_storage_success(self, mock_client_class):
        """Test enable_storage success."""
        mock_client = MagicMock()
        mock_client.enable_storage.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = storage.enable_storage(session, 1)

        self.assertTrue(result["success"])

    @patch("cli_anything.openlist.core.storage.OpenListClient")
    def test_disable_storage_success(self, mock_client_class):
        """Test disable_storage success."""
        mock_client = MagicMock()
        mock_client.disable_storage.return_value = {"code": 200}
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = storage.disable_storage(session, 1)

        self.assertTrue(result["success"])

    @patch("cli_anything.openlist.core.storage.OpenListClient")
    def test_list_drivers_success(self, mock_client_class):
        """Test list_drivers success."""
        mock_client = MagicMock()
        mock_client.list_drivers.return_value = {
            "code": 200,
            "data": [
                {"name": "Local", "description": "Local storage"},
                {"name": "S3", "description": "Amazon S3"}
            ]
        }
        mock_client_class.return_value = mock_client

        session = Session()
        session.token = "valid"
        session.base_url = "http://test.com"

        result = storage.list_drivers(session)

        self.assertEqual(len(result), 2)


class TestOpenListClient(unittest.TestCase):
    """Test OpenListClient."""

    def test_client_init(self):
        """Test client initialization."""
        client = OpenListClient("http://test.com")
        self.assertEqual(client.base_url, "http://test.com")
        self.assertIsNone(client.token)

    def test_client_init_with_token(self):
        """Test client initialization with token."""
        client = OpenListClient("http://test.com", "token123")
        self.assertEqual(client.base_url, "http://test.com")
        self.assertEqual(client.token, "token123")

    @patch("urllib.request.urlopen")
    def test_login_success(self, mock_urlopen):
        """Test login success."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "code": 200,
            "data": {"token": "jwt_token_123"}
        }).encode()
        mock_urlopen.return_value.__enter__.return_value = mock_response

        client = OpenListClient("http://test.com")
        token = client.login("user", "pass")

        self.assertEqual(token, "jwt_token_123")

    @patch("urllib.request.urlopen")
    def test_login_failure(self, mock_urlopen):
        """Test login failure."""
        from urllib.error import HTTPError

        mock_urlopen.side_effect = HTTPError(
            "http://test.com/api/auth/login",
            401,
            "Unauthorized",
            {},
            None
        )

        client = OpenListClient("http://test.com")
        with self.assertRaises(AuthenticationError):
            client.login("user", "wrongpass")

    @patch("urllib.request.urlopen")
    def test_list_files(self, mock_urlopen):
        """Test list_files API call."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "code": 200,
            "data": {"content": [], "total": 0}
        }).encode()
        mock_urlopen.return_value.__enter__.return_value = mock_response

        client = OpenListClient("http://test.com", "token")
        result = client.list_files("/")

        self.assertEqual(result["code"], 200)

    def test_find_openlist_default(self):
        """Test find_openlist with defaults."""
        from cli_anything.openlist.utils.openlist_backend import find_openlist

        # Without env var or explicit URL
        with patch.dict(os.environ, {}, clear=True):
            url = find_openlist()
            self.assertEqual(url, "http://localhost:5244")

    def test_find_openlist_from_env(self):
        """Test find_openlist from environment."""
        from cli_anything.openlist.utils.openlist_backend import find_openlist

        with patch.dict(os.environ, {"OPENLIST_URL": "http://custom.com"}):
            url = find_openlist()
            self.assertEqual(url, "http://custom.com")

    def test_find_openlist_explicit(self):
        """Test find_openlist with explicit URL."""
        from cli_anything.openlist.utils.openlist_backend import find_openlist

        url = find_openlist("http://explicit.com/")
        self.assertEqual(url, "http://explicit.com")


class TestOpenListErrors(unittest.TestCase):
    """Test OpenList error classes."""

    def test_openlist_error(self):
        """Test OpenListError."""
        err = OpenListError("Test error", 500, {"detail": "info"})
        self.assertEqual(str(err), "Test error")
        self.assertEqual(err.status_code, 500)
        self.assertEqual(err.response["detail"], "info")

    def test_authentication_error(self):
        """Test AuthenticationError."""
        err = AuthenticationError("Login failed")
        self.assertEqual(str(err), "Login failed")
        self.assertIsInstance(err, OpenListError)


if __name__ == "__main__":
    unittest.main()
