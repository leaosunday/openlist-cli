"""OpenList backend API client.

This module provides a Python client for the OpenList REST API.
"""

import json
import os
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple


class OpenListError(Exception):
    """Base exception for OpenList API errors."""

    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class AuthenticationError(OpenListError):
    """Raised when authentication fails."""
    pass


class NotFoundError(OpenListError):
    """Raised when a resource is not found."""
    pass


class PermissionError(OpenListError):
    """Raised when permission is denied."""
    pass


class OpenListClient:
    """HTTP client for OpenList API."""

    def __init__(self, base_url: str, token: Optional[str] = None):
        """Initialize the client.

        Args:
            base_url: The OpenList instance URL (e.g., http://localhost:5244).
            token: Optional JWT token for authenticated requests.
        """
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _request(
        self,
        method: str,
        path: str,
        data: Optional[dict] = None,
        params: Optional[dict] = None,
        headers: Optional[dict] = None,
    ) -> dict:
        """Make an HTTP request to the API.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API path (without base URL).
            data: Optional JSON body.
            params: Optional query parameters.
            headers: Optional additional headers.

        Returns:
            Parsed JSON response.

        Raises:
            OpenListError: If the request fails.
        """
        url = f"{self.base_url}{path}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"

        req_headers = {"Content-Type": "application/json"}
        if self.token:
            req_headers["Authorization"] = self.token
        if headers:
            req_headers.update(headers)

        req_data = None
        if data:
            req_data = json.dumps(data).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=req_data,
            headers=req_headers,
            method=method,
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result
        except urllib.error.HTTPError as e:
            try:
                error_body = json.loads(e.read().decode("utf-8"))
            except:
                error_body = {}

            if e.code == 401:
                raise AuthenticationError(
                    error_body.get("message", "Authentication failed"),
                    status_code=e.code,
                    response=error_body,
                )
            elif e.code == 403:
                raise PermissionError(
                    error_body.get("message", "Permission denied"),
                    status_code=e.code,
                    response=error_body,
                )
            elif e.code == 404:
                raise NotFoundError(
                    error_body.get("message", "Resource not found"),
                    status_code=e.code,
                    response=error_body,
                )
            else:
                raise OpenListError(
                    error_body.get("message", f"HTTP {e.code}"),
                    status_code=e.code,
                    response=error_body,
                )
        except urllib.error.URLError as e:
            raise OpenListError(f"Connection failed: {e.reason}")
        except json.JSONDecodeError as e:
            raise OpenListError(f"Invalid JSON response: {e}")

    def get(self, path: str, params: Optional[dict] = None) -> dict:
        """Make a GET request."""
        return self._request("GET", path, params=params)

    def post(self, path: str, data: Optional[dict] = None) -> dict:
        """Make a POST request."""
        return self._request("POST", path, data=data)

    def put(self, path: str, data: Optional[dict] = None) -> dict:
        """Make a PUT request."""
        return self._request("PUT", path, data=data)

    def delete(self, path: str) -> dict:
        """Make a DELETE request."""
        return self._request("DELETE", path)

    # Authentication
    def login(self, username: str, password: str) -> str:
        """Login and return JWT token.

        Args:
            username: Username.
            password: Password.

        Returns:
            JWT token string.
        """
        result = self.post("/api/auth/login", {"username": username, "password": password})
        if result.get("code") != 200:
            raise AuthenticationError(result.get("message", "Login failed"))
        return result["data"]["token"]

    def logout(self) -> dict:
        """Logout current user."""
        return self.get("/api/auth/logout")

    def get_current_user(self) -> dict:
        """Get current user info."""
        return self.get("/api/me")

    # File Operations
    def list_files(
        self,
        path: str = "/",
        password: str = "",
        page: int = 1,
        per_page: int = 20,
        refresh: bool = False,
    ) -> dict:
        """List files in a directory.

        Args:
            path: Directory path.
            password: Optional password for protected paths.
            page: Page number.
            per_page: Items per page.
            refresh: Force refresh from storage.

        Returns:
            File listing response.
        """
        params = {
            "path": path,
            "page": page,
            "per_page": per_page,
            "refresh": refresh,
        }
        if password:
            params["password"] = password
        return self.get("/api/fs/list", params)

    def get_file(self, path: str, password: str = "") -> dict:
        """Get file info.

        Args:
            path: File path.
            password: Optional password.

        Returns:
            File info response.
        """
        params = {"path": path}
        if password:
            params["password"] = password
        return self.get("/api/fs/get", params)

    def mkdir(self, path: str) -> dict:
        """Create a directory.

        Args:
            path: Directory path to create.

        Returns:
            API response.
        """
        return self.post("/api/fs/mkdir", {"path": path})

    def rename(self, path: str, name: str) -> dict:
        """Rename a file or directory.

        Args:
            path: Current path.
            name: New name.

        Returns:
            API response.
        """
        return self.post("/api/fs/rename", {"path": path, "name": name})

    def move(self, src_dir: str, dst_dir: str, names: List[str]) -> dict:
        """Move files or directories.

        Args:
            src_dir: Source directory.
            dst_dir: Destination directory.
            names: List of names to move.

        Returns:
            API response.
        """
        return self.post("/api/fs/move", {
            "src_dir": src_dir,
            "dst_dir": dst_dir,
            "names": names,
        })

    def copy(self, src_dir: str, dst_dir: str, names: List[str]) -> dict:
        """Copy files or directories.

        Args:
            src_dir: Source directory.
            dst_dir: Destination directory.
            names: List of names to copy.

        Returns:
            API response.
        """
        return self.post("/api/fs/copy", {
            "src_dir": src_dir,
            "dst_dir": dst_dir,
            "names": names,
        })

    def remove(self, dir: str, names: List[str]) -> dict:
        """Delete files or directories.

        Args:
            dir: Directory containing items.
            names: List of names to delete.

        Returns:
            API response.
        """
        return self.post("/api/fs/remove", {"dir": dir, "names": names})

    def remove_empty_directory(self, path: str) -> dict:
        """Remove an empty directory.

        Args:
            path: Directory path.

        Returns:
            API response.
        """
        return self.post("/api/fs/remove_empty_directory", {"path": path})

    # Storage Management
    def list_storages(self, page: int = 1, per_page: int = 0) -> dict:
        """List all storages.

        Args:
            page: Page number.
            per_page: Items per page (0 for all).


        Returns:
            Storage listing response.
        """
        return self.get("/api/admin/storage/list", {"page": page, "per_page": per_page})

    def get_storage(self, id: int) -> dict:
        """Get storage by ID.

        Args:
            id: Storage ID.

        Returns:
            Storage info.
        """
        return self.post("/api/admin/storage/get", {"id": id})

    def create_storage(self, data: dict) -> dict:
        """Create a new storage.

        Args:
            data: Storage configuration.

        Returns:
            Created storage info.
        """
        return self.post("/api/admin/storage/create", data)

    def update_storage(self, data: dict) -> dict:
        """Update a storage.

        Args:
            data: Storage configuration.

        Returns:
            Updated storage info.
        """
        return self.post("/api/admin/storage/update", data)

    def delete_storage(self, id: int) -> dict:
        """Delete a storage.

        Args:
            id: Storage ID.

        Returns:
            API response.
        """
        return self.post("/api/admin/storage/delete", {"id": id})

    def enable_storage(self, id: int) -> dict:
        """Enable a storage.

        Args:
            id: Storage ID.

        Returns:
            API response.
        """
        return self.post("/api/admin/storage/enable", {"id": id})

    def disable_storage(self, id: int) -> dict:
        """Disable a storage.

        Args:
            id: Storage ID.

        Returns:
            API response.
        """
        return self.post("/api/admin/storage/disable", {"id": id})

    def list_drivers(self) -> dict:
        """List available storage drivers.

        Returns:
            List of driver info.
        """
        return self.get("/api/admin/driver/list")

    def get_driver_info(self, driver: str) -> dict:
        """Get driver configuration info.

        Args:
            driver: Driver name.

        Returns:
            Driver configuration schema.
        """
        return self.get("/api/admin/driver/info", {"driver": driver})

    # User Management
    def list_users(self, page: int = 1, per_page: int = 0) -> dict:
        """List all users.

        Args:
            page: Page number.
            per_page: Items per page (0 for all).

        Returns:
            User listing.
        """
        return self.get("/api/admin/user/list", {"page": page, "per_page": per_page})

    def get_user(self, id: int) -> dict:
        """Get user by ID.

        Args:
            id: User ID.

        Returns:
            User info.
        """
        return self.post("/api/admin/user/get", {"id": id})

    def create_user(self, data: dict) -> dict:
        """Create a new user.

        Args:
            data: User configuration.

        Returns:
            Created user info.
        """
        return self.post("/api/admin/user/create", data)

    def update_user(self, data: dict) -> dict:
        """Update a user.

        Args:
            data: User configuration.

        Returns:
            Updated user info.
        """
        return self.post("/api/admin/user/update", data)

    def delete_user(self, id: int) -> dict:
        """Delete a user.

        Args:
            id: User ID.

        Returns:
            API response.
        """
        return self.post("/api/admin/user/delete", {"id": id})

    # Task Management
    def list_tasks(
        self,
        type: str = "",
        status: str = "",
        page: int = 1,
        per_page: int = 0,
    ) -> dict:
        """List tasks.

        Args:
            type: Task type (down, transfer, upload, copy, etc.).
            status: Task status.
            page: Page number.
            per_page: Items per page.

        Returns:
            Task listing.
        """
        params = {"page": page, "per_page": per_page}
        if type:
            params["type"] = type
        if status:
            params["status"] = status
        return self.get("/api/task/list", params)

    def cancel_task(self, id: str) -> dict:
        """Cancel a task.

        Args:
            id: Task ID.

        Returns:
            API response.
        """
        return self.post("/api/task/cancel", {"id": id})

    def delete_task(self, id: str, delete_transfer: bool = False) -> dict:
        """Delete a task.

        Args:
            id: Task ID.
            delete_transfer: Whether to delete associated transfer.

        Returns:
            API response.
        """
        return self.post("/api/task/delete", {
            "id": id,
            "delete_transfer": delete_transfer,
        })

    def retry_task(self, id: str) -> dict:
        """Retry a failed task.

        Args:
            id: Task ID.

        Returns:
            API response.
        """
        return self.post("/api/task/retry", {"id": id})

    # Search
    def search(
        self,
        keywords: str,
        scope: str = "",
        parent: str = "",
        page: int = 1,
        per_page: int = 20,
    ) -> dict:
        """Search files.

        Args:
            keywords: Search keywords.
            scope: Search scope.
            parent: Parent directory.
            page: Page number.
            per_page: Items per page.

        Returns:
            Search results.
        """
        params = {
            "keywords": keywords,
            "page": page,
            "per_page": per_page,
        }
        if scope:
            params["scope"] = scope
        if parent:
            params["parent"] = parent
        return self.get("/api/fs/search", params)

    # Settings
    def get_public_settings(self) -> dict:
        """Get public settings.

        Returns:
            Public settings.
        """
        return self.get("/api/public/settings")

    def get_settings(self) -> dict:
        """Get all settings (admin only).

        Returns:
            Settings.
        """
        return self.get("/api/admin/setting/list")


def find_openlist(base_url: Optional[str] = None) -> str:
    """Find OpenList instance URL.

    Args:
        base_url: Optional explicit URL.

    Returns:
        OpenList instance URL.

    Raises:
        RuntimeError: If OpenList URL cannot be determined.
    """
    if base_url:
        return base_url.rstrip("/")

    # Check environment
    env_url = os.environ.get("OPENLIST_URL")
    if env_url:
        return env_url.rstrip("/")

    # Default localhost
    return "http://localhost:5244"
