"""User management for cli-anything-openlist."""

from typing import Any, Dict, List

from cli_anything.openlist.utils.openlist_backend import OpenListClient, OpenListError


def list_users(session, page: int = 1, per_page: int = 0) -> Dict[str, Any]:
    """List all users.

    Args:
        session: Session object.
        page: Page number.
        per_page: Items per page (0 for all).

    Returns:
        User listing.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.list_users(page, per_page)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to list users"))

    return result["data"]


def get_user(session, id: int) -> Dict[str, Any]:
    """Get user by ID.

    Args:
        session: Session object.
        id: User ID.

    Returns:
        User info.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.get_user(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to get user"))

    return result["data"]


def create_user(session, data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new user.

    Args:
        session: Session object.
        data: User configuration.

    Returns:
        Created user.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.create_user(data)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to create user"))

    return result["data"]


def update_user(session, data: Dict[str, Any]) -> Dict[str, Any]:
    """Update a user.

    Args:
        session: Session object.
        data: User configuration.

    Returns:
        Updated user.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.update_user(data)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to update user"))

    return result["data"]


def delete_user(session, id: int) -> Dict[str, Any]:
    """Delete a user.

    Args:
        session: Session object.
        id: User ID.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.delete_user(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to delete user"))

    return {"success": True, "id": id}
