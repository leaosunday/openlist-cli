"""Task management for cli-anything-openlist."""

from typing import Any, Dict, List

from cli_anything.openlist.utils.openlist_backend import OpenListClient, OpenListError


def list_tasks(
    session,
    type: str = "",
    status: str = "",
    page: int = 1,
    per_page: int = 0,
) -> Dict[str, Any]:
    """List tasks.

    Args:
        session: Session object.
        type: Task type (down, transfer, upload, copy, move).
        status: Task status (pending, running, succeeded, canceled, errored).
        page: Page number.
        per_page: Items per page.

    Returns:
        Task listing.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.list_tasks(type, status, page, per_page)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to list tasks"))

    return result["data"]


def cancel_task(session, id: str) -> Dict[str, Any]:
    """Cancel a task.

    Args:
        session: Session object.
        id: Task ID.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.cancel_task(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to cancel task"))

    return {"success": True, "id": id}


def delete_task(session, id: str, delete_transfer: bool = False) -> Dict[str, Any]:
    """Delete a task.

    Args:
        session: Session object.
        id: Task ID.
        delete_transfer: Whether to delete associated transfer.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.delete_task(id, delete_transfer)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to delete task"))

    return {"success": True, "id": id}


def retry_task(session, id: str) -> Dict[str, Any]:
    """Retry a failed task.

    Args:
        session: Session object.
        id: Task ID.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.retry_task(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to retry task"))

    return {"success": True, "id": id}
