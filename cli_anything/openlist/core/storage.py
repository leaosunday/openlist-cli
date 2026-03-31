"""Storage management for cli-anything-openlist."""

from typing import Any, Dict, List

from cli_anything.openlist.utils.openlist_backend import OpenListClient, OpenListError


def list_storages(session, page: int = 1, per_page: int = 0) -> Dict[str, Any]:
    """List all storages.

    Args:
        session: Session object.
        page: Page number.
        per_page: Items per page (0 for all).

    Returns:
        Storage listing.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.list_storages(page, per_page)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to list storages"))

    return result["data"]


def get_storage(session, id: int) -> Dict[str, Any]:
    """Get storage by ID.

    Args:
        session: Session object.
        id: Storage ID.

    Returns:
        Storage info.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.get_storage(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to get storage"))

    return result["data"]


def create_storage(session, data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new storage.

    Args:
        session: Session object.
        data: Storage configuration.

    Returns:
        Created storage.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.create_storage(data)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to create storage"))

    return result["data"]


def update_storage(session, data: Dict[str, Any]) -> Dict[str, Any]:
    """Update a storage.

    Args:
        session: Session object.
        data: Storage configuration.

    Returns:
        Updated storage.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.update_storage(data)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to update storage"))

    return result["data"]


def delete_storage(session, id: int) -> Dict[str, Any]:
    """Delete a storage.

    Args:
        session: Session object.
        id: Storage ID.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.delete_storage(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to delete storage"))

    return {"success": True, "id": id}


def enable_storage(session, id: int) -> Dict[str, Any]:
    """Enable a storage.

    Args:
        session: Session object.
        id: Storage ID.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.enable_storage(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to enable storage"))

    return {"success": True, "id": id}


def disable_storage(session, id: int) -> Dict[str, Any]:
    """Disable a storage.

    Args:
        session: Session object.
        id: Storage ID.

    Returns:
        Operation result.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.disable_storage(id)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to disable storage"))

    return {"success": True, "id": id}


def list_drivers(session) -> List[Dict[str, Any]]:
    """List available storage drivers.

    Args:
        session: Session object.

    Returns:
        List of driver info.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.list_drivers()

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to list drivers"))

    return result.get("data", [])


def get_driver_info(session, driver: str) -> Dict[str, Any]:
    """Get driver configuration info.

    Args:
        session: Session object.
        driver: Driver name.

    Returns:
        Driver configuration schema.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.get_driver_info(driver)

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to get driver info"))

    return result.get("data", {})
