"""Session management for cli-anything-openlist.

Handles state persistence, file locking, and session operations.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Session:
    """OpenList CLI session state.

    Maintains connection state including API URL, auth token,
    current path, and other session-level information.
    """

    def __init__(self, session_file: Optional[str] = None):
        """Initialize session.

        Args:
            session_file: Path to session file. Defaults to ~/.cli-anything-openlist/session.json.
        """
        if session_file:
            self.session_file = Path(session_file).expanduser()
        else:
            self.session_file = Path.home() / ".cli-anything-openlist" / "session.json"

        self.base_url: str = ""
        self.token: str = ""
        self.current_path: str = "/"
        self.user_info: Dict[str, Any] = {}
        self._loaded = False

    def _ensure_dir(self) -> None:
        """Ensure session directory exists."""
        self.session_file.parent.mkdir(parents=True, exist_ok=True)

    def _locked_save(self) -> None:
        """Save session with file locking."""
        self._ensure_dir()

        data = {
            "base_url": self.base_url,
            "token": self.token,
            "current_path": self.current_path,
            "user_info": self.user_info,
        }

        try:
            f = open(self.session_file, "r+")
        except FileNotFoundError:
            f = open(self.session_file, "w")

        with f:
            _locked = False
            try:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX)
                _locked = True
            except (ImportError, OSError):
                pass

            try:
                f.seek(0)
                f.truncate()
                json.dump(data, f, indent=2)
                f.flush()
            finally:
                if _locked:
                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)

    def _locked_load(self) -> bool:
        """Load session with file locking.

        Returns:
            True if session was loaded, False if file doesn't exist.
        """
        if not self.session_file.exists():
            return False

        try:
            f = open(self.session_file, "r")
        except FileNotFoundError:
            return False

        with f:
            _locked = False
            try:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_SH)
                _locked = True
            except (ImportError, OSError):
                pass

            try:
                data = json.load(f)
            finally:
                if _locked:
                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)

        self.base_url = data.get("base_url", "")
        self.token = data.get("token", "")
        self.current_path = data.get("current_path", "/")
        self.user_info = data.get("user_info", {})
        self._loaded = True
        return True

    def save(self) -> None:
        """Save session to file."""
        self._locked_save()

    def load(self) -> bool:
        """Load session from file.

        Returns:
            True if session was loaded, False otherwise.
        """
        return self._locked_load()

    def is_authenticated(self) -> bool:
        """Check if session has valid authentication.

        Returns:
            True if token is present.
        """
        return bool(self.token)

    def clear(self) -> None:
        """Clear session data."""
        self.base_url = ""
        self.token = ""
        self.current_path = "/"
        self.user_info = {}
        if self.session_file.exists():
            self.session_file.unlink()

    def get_client_kwargs(self) -> Dict[str, Any]:
        """Get kwargs for OpenListClient.

        Returns:
            Dict with base_url and token.
        """
        return {
            "base_url": self.base_url or "http://localhost:5244",
            "token": self.token,
        }

    def set_url(self, url: str) -> None:
        """Set base URL.

        Args:
            url: OpenList instance URL.
        """
        self.base_url = url.rstrip("/")

    def set_token(self, token: str) -> None:
        """Set auth token.

        Args:
            token: JWT token.
        """
        self.token = token

    def set_path(self, path: str) -> None:
        """Set current path.

        Args:
            path: Current directory path.
        """
        self.current_path = path

    def cd(self, path: str) -> str:
        """Change directory.

        Args:
            path: New path (absolute or relative).

        Returns:
            Resolved path.
        """
        if path.startswith("/"):
            self.current_path = path
        else:
            # Relative path
            if self.current_path == "/":
                self.current_path = "/" + path
            else:
                self.current_path = self.current_path + "/" + path

        # Normalize path
        parts = []
        for part in self.current_path.split("/"):
            if part == ".." and parts:
                parts.pop()
            elif part and part != ".":
                parts.append(part)

        self.current_path = "/" + "/".join(parts)
        return self.current_path

    def info(self) -> Dict[str, Any]:
        """Get session info.

        Returns:
            Session information dict.
        """
        return {
            "base_url": self.base_url,
            "authenticated": self.is_authenticated(),
            "current_path": self.current_path,
            "user": self.user_info.get("username", "anonymous"),
            "role": "admin" if self.user_info.get("role") == 2 else "user",
        }
