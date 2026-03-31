"""File operations for cli-anything-openlist."""

import os
from typing import Any, Dict, List

from cli_anything.openlist.utils.openlist_backend import OpenListClient, OpenListError


def list_files(
    session,
    path: str = "",
    password: str = "",
    page: int = 1,
    per_page: int = 20,
    refresh: bool = False,
) -> Dict[str, Any]:
    """List files in a directory.

    Args:
        session: Session object.
        path: Directory path (default: current path).
        password: Optional password.
        page: Page number.
        per_page: Items per page.
        refresh: Force refresh.

    Returns:
        File listing.
    """
    if not session.base_url:
        raise OpenListError("Not connected. Use 'auth login' first.")

    target_path = path if path else session.current_path

    client = OpenListClient(session.base_url, session.token)
    result = client.list_files(
        path=target_path,
        password=password,
        page=page,
        per_page=per_page,
        refresh=refresh,
    )

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to list files"))

    return result["data"]


def get_file(session, path: str, password: str = "") -> Dict[str, Any]:
    """Get file info.

    Args:
        session: Session object.
        path: File path.
        password: Optional password.

    Returns:
        File info.
    """
    if not session.base_url:
        raise OpenListError("Not connected. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.get_file(path, password)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to get file info"))

    return result["data"]


def mkdir(session, path: str) -> Dict[str, Any]:
    """Create a directory.

    Args:
        session: Session object.
        path: Directory path.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.mkdir(path)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to create directory"))

    return {"success": True, "path": path}


def rename(session, path: str, name: str) -> Dict[str, Any]:
    """Rename a file or directory.

    Args:
        session: Session object.
        path: Current path.
        name: New name.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.rename(path, name)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to rename"))

    return {"success": True, "path": path, "new_name": name}


def move(session, src_dir: str, dst_dir: str, names: List[str]) -> Dict[str, Any]:
    """Move files or directories.

    Args:
        session: Session object.
        src_dir: Source directory.
        dst_dir: Destination directory.
        names: Names to move.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.move(src_dir, dst_dir, names)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to move"))

    return {"success": True, "moved": names, "to": dst_dir}


def copy(session, src_dir: str, dst_dir: str, names: List[str]) -> Dict[str, Any]:
    """Copy files or directories.

    Args:
        session: Session object.
        src_dir: Source directory.
        dst_dir: Destination directory.
        names: Names to copy.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.copy(src_dir, dst_dir, names)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to copy"))

    return {"success": True, "copied": names, "to": dst_dir}


def remove(session, dir: str, names: List[str]) -> Dict[str, Any]:
    """Delete files or directories.

    Args:
        session: Session object.
        dir: Directory containing items.
        names: Names to delete.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.remove(dir, names)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to delete"))

    return {"success": True, "deleted": names}


def search(
    session,
    keywords: str,
    scope: str = "",
    parent: str = "",
    page: int = 1,
    per_page: int = 20,
) -> Dict[str, Any]:
    """Search files.

    Args:
        session: Session object.
        keywords: Search keywords.
        scope: Search scope.
        parent: Parent directory.
        page: Page number.
        per_page: Items per page.

    Returns:
        Search results.
    """
    if not session.base_url:
        raise OpenListError("Not connected. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.search(keywords, scope, parent, page, per_page)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Search failed"))

    return result["data"]
