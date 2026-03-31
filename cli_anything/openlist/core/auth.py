"""Authentication operations for cli-anything-openlist."""

from typing import Any, Dict

from cli_anything.openlist.utils.openlist_backend import OpenListClient, OpenListError, find_openlist


def login(session, username: str, password: str, base_url: str = "") -> Dict[str, Any]:
    """Login to OpenList.

    Args:
        session: Session object.
        username: Username.
        password: Password.
        base_url: Optional base URL override.

    Returns:
        Login result with user info.

    Raises:
        OpenListError: If login fails.
    """
    url = base_url or session.base_url or find_openlist()
    client = OpenListClient(url)

    token = client.login(username, password)

    # Update session
    session.base_url = url
    session.token = token

    # Get user info
    auth_client = OpenListClient(url, token)
    user_info = auth_client.get_current_user()

    if user_info.get("code") == 200:
        session.user_info = user_info["data"]

    session.save()

    return {
        "token": token,
        "user": session.user_info,
        "base_url": url,
    }


def logout(session) -> Dict[str, Any]:
    """Logout from OpenList.

    Args:
        session: Session object.

    Returns:
        Logout result.
    """
    if not session.is_authenticated():
        return {"message": "Not logged in"}

    try:
        client = OpenListClient(session.base_url, session.token)
        result = client.logout()
    except OpenListError:
        pass  # Ignore errors during logout

    # Clear session
    session.clear()

    return {"message": "Logged out successfully"}


def whoami(session) -> Dict[str, Any]:
    """Get current user info.

    Args:
        session: Session object.

    Returns:
        User info.

    Raises:
        OpenListError: If not authenticated.
    """
    if not session.is_authenticated():
        raise OpenListError("Not authenticated. Use 'auth login' first.")

    client = OpenListClient(session.base_url, session.token)
    result = client.get_current_user()

    if result.get("code") != 200:
        raise OpenListError(result.get("message", "Failed to get user info"))

    return result["data"]


def check_auth(session) -> bool:
    """Check if authenticated.

    Args:
        session: Session object.

    Returns:
        True if authenticated, False otherwise.
    """
    if not session.is_authenticated():
        return False

    try:
        # Try to get user info to validate token
        client = OpenListClient(session.base_url, session.token)
        result = client.get_current_user()
        return result.get("code") == 200
    except OpenListError:
        return False
