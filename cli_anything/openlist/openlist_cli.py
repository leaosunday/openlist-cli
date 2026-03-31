"""OpenList CLI - Command-line interface for OpenList file management.

This CLI provides a stateful, interactive interface for managing
OpenList instances via their REST API.
"""

import json
import os
import sys
from typing import Any, Dict

import click

from cli_anything.openlist.core.session import Session
from cli_anything.openlist.core import auth, files, storage, users, tasks
from cli_anything.openlist.utils.repl_skin import ReplSkin
from cli_anything.openlist.utils.openlist_backend import OpenListError


# Global session instance
_session = Session()


def _output_json(data: Dict[str, Any]) -> None:
    """Output data as JSON."""
    click.echo(json.dumps(data, indent=2, default=str))


def _output_table(headers: list, rows: list) -> None:
    """Output data as a formatted table."""
    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(str(cell)))

    # Print header
    header_row = "  ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    click.echo(header_row)
    click.echo("-" * len(header_row))

    # Print rows
    for row in rows:
        click.echo("  ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)))


@click.group(invoke_without_command=True)
@click.option("--json", "json_output", is_flag=True, help="Output in JSON format.")
@click.option("--url", help="OpenList instance URL (default: http://localhost:5244).")
@click.pass_context
def cli(ctx, json_output: bool, url: str):
    """OpenList CLI - Manage files, storages, and users.

    Commands:
      auth      Authentication operations
      files     File operations (list, upload, download, etc.)
      storage   Storage management
      users     User management
      tasks     Task management
      session   Session management
      repl      Interactive REPL mode
    """
    ctx.ensure_object(dict)
    ctx.obj["json"] = json_output

    # Load session
    _session.load()

    # Override URL if provided
    if url:
        _session.set_url(url)

    # If no subcommand, enter REPL
    if ctx.invoked_subcommand is None:
        ctx.invoke(repl)


# Auth commands
@cli.group(name="auth")
def auth_group():
    """Authentication operations."""
    pass


@auth_group.command(name="login")
@click.option("--username", "-u", prompt=True, help="Username.")
@click.option("--password", "-p", prompt=True, hide_input=True, help="Password.")
@click.option("--url", help="OpenList URL (or set OPENLIST_URL env var).")
@click.pass_context
def auth_login(ctx, username: str, password: str, url: str):
    """Login to OpenList."""
    try:
        result = auth.login(_session, username, password, url)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Logged in as {result['user'].get('username', 'unknown')}")
            click.echo(f"Token: {result['token'][:20]}...")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@auth_group.command(name="logout")
@click.pass_context
def auth_logout(ctx):
    """Logout from OpenList."""
    result = auth.logout(_session)
    if ctx.obj.get("json"):
        _output_json(result)
    else:
        click.echo(result["message"])


@auth_group.command(name="whoami")
@click.pass_context
def auth_whoami(ctx):
    """Show current user info."""
    try:
        result = auth.whoami(_session)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Username: {result.get('username', 'N/A')}")
            click.echo(f"Role: {result.get('role', 'N/A')}")
            click.echo(f"Base Path: {result.get('base_path', '/')}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# File commands
@cli.group(name="files")
def files_group():
    """File operations."""
    pass


@files_group.command(name="list")
@click.option("--path", "-p", help="Directory path (default: current path).")
@click.option("--page", default=1, help="Page number.")
@click.option("--per-page", default=20, help="Items per page.")
@click.option("--refresh", is_flag=True, help="Force refresh from storage.")
@click.pass_context
def files_list(ctx, path: str, page: int, per_page: int, refresh: bool):
    """List files in a directory."""
    try:
        result = files.list_files(_session, path, page=page, per_page=per_page, refresh=refresh)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            content = result.get("content", [])
            if not content:
                click.echo("No files found.")
                return

            rows = []
            for item in content:
                size = item.get("size", 0)
                size_str = _format_size(size) if not item.get("is_dir") else "-"
                rows.append([
                    "D" if item.get("is_dir") else "F",
                    item.get("name", ""),
                    size_str,
                    str(item.get("modified", ""))[:19],
                ])
            _output_table(["Type", "Name", "Size", "Modified"], rows)
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def _format_size(size: int) -> str:
    """Format size in human-readable form."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"


@files_group.command(name="mkdir")
@click.argument("path")
@click.pass_context
def files_mkdir(ctx, path: str):
    """Create a directory."""
    try:
        result = files.mkdir(_session, path)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Created: {result['path']}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@files_group.command(name="rename")
@click.argument("path")
@click.argument("name")
@click.pass_context
def files_rename(ctx, path: str, name: str):
    """Rename a file or directory."""
    try:
        result = files.rename(_session, path, name)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Renamed: {path} -> {name}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@files_group.command(name="move")
@click.argument("src_dir")
@click.argument("dst_dir")
@click.argument("names", nargs=-1, required=True)
@click.pass_context
def files_move(ctx, src_dir: str, dst_dir: str, names: tuple):
    """Move files or directories."""
    try:
        result = files.move(_session, src_dir, dst_dir, list(names))
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Moved {len(names)} item(s) to {dst_dir}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@files_group.command(name="copy")
@click.argument("src_dir")
@click.argument("dst_dir")
@click.argument("names", nargs=-1, required=True)
@click.pass_context
def files_copy(ctx, src_dir: str, dst_dir: str, names: tuple):
    """Copy files or directories."""
    try:
        result = files.copy(_session, src_dir, dst_dir, list(names))
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Copied {len(names)} item(s) to {dst_dir}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@files_group.command(name="remove")
@click.argument("dir")
@click.argument("names", nargs=-1, required=True)
@click.pass_context
def files_remove(ctx, dir: str, names: tuple):
    """Delete files or directories."""
    try:
        result = files.remove(_session, dir, list(names))
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Deleted {len(names)} item(s)")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@files_group.command(name="search")
@click.argument("keywords")
@click.option("--scope", help="Search scope.")
@click.option("--parent", help="Parent directory.")
@click.option("--page", default=1, help="Page number.")
@click.option("--per-page", default=20, help="Items per page.")
@click.pass_context
def files_search(ctx, keywords: str, scope: str, parent: str, page: int, per_page: int):
    """Search files."""
    try:
        result = files.search(_session, keywords, scope, parent, page, per_page)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            content = result.get("content", [])
            if not content:
                click.echo("No results found.")
                return

            rows = []
            for item in content:
                rows.append([
                    item.get("name", ""),
                    item.get("path", ""),
                    _format_size(item.get("size", 0)),
                ])
            _output_table(["Name", "Path", "Size"], rows)
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# Storage commands
@cli.group(name="storage")
def storage_group():
    """Storage management."""
    pass


@storage_group.command(name="list")
@click.option("--page", default=1, help="Page number.")
@click.option("--per-page", default=0, help="Items per page (0 for all).")
@click.pass_context
def storage_list(ctx, page: int, per_page: int):
    """List all storages."""
    try:
        result = storage.list_storages(_session, page, per_page)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            items = result.get("content", [])
            if not items:
                click.echo("No storages found.")
                return

            rows = []
            for item in items:
                rows.append([
                    item.get("id", ""),
                    item.get("driver", ""),
                    item.get("mount_path", ""),
                    "✓" if not item.get("disabled") else "✗",
                ])
            _output_table(["ID", "Driver", "Mount Path", "Enabled"], rows)
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@storage_group.command(name="get")
@click.argument("id", type=int)
@click.pass_context
def storage_get(ctx, id: int):
    """Get storage by ID."""
    try:
        result = storage.get_storage(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"ID: {result.get('id')}")
            click.echo(f"Driver: {result.get('driver')}")
            click.echo(f"Mount Path: {result.get('mount_path')}")
            click.echo(f"Status: {'Enabled' if not result.get('disabled') else 'Disabled'}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@storage_group.command(name="delete")
@click.argument("id", type=int)
@click.pass_context
def storage_delete(ctx, id: int):
    """Delete a storage."""
    try:
        result = storage.delete_storage(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Deleted storage {id}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@storage_group.command(name="enable")
@click.argument("id", type=int)
@click.pass_context
def storage_enable(ctx, id: int):
    """Enable a storage."""
    try:
        result = storage.enable_storage(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Enabled storage {id}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@storage_group.command(name="disable")
@click.argument("id", type=int)
@click.pass_context
def storage_disable(ctx, id: int):
    """Disable a storage."""
    try:
        result = storage.disable_storage(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Disabled storage {id}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@storage_group.command(name="drivers")
@click.pass_context
def storage_drivers(ctx):
    """List available storage drivers."""
    try:
        result = storage.list_drivers(_session)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            if not result:
                click.echo("No drivers found.")
                return

            rows = []
            for driver in result:
                rows.append([
                    driver.get("name", ""),
                    driver.get("description", ""),
                ])
            _output_table(["Name", "Description"], rows)
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# User commands
@cli.group(name="users")
def users_group():
    """User management."""
    pass


@users_group.command(name="list")
@click.option("--page", default=1, help="Page number.")
@click.option("--per-page", default=0, help="Items per page (0 for all).")
@click.pass_context
def users_list(ctx, page: int, per_page: int):
    """List all users."""
    try:
        result = users.list_users(_session, page, per_page)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            items = result.get("content", [])
            if not items:
                click.echo("No users found.")
                return

            rows = []
            for item in items:
                role = "Admin" if item.get("role") == 2 else ("Guest" if item.get("role") == 1 else "User")
                rows.append([
                    item.get("id", ""),
                    item.get("username", ""),
                    role,
                    "✗" if item.get("disabled") else "✓",
                ])
            _output_table(["ID", "Username", "Role", "Active"], rows)
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@users_group.command(name="get")
@click.argument("id", type=int)
@click.pass_context
def users_get(ctx, id: int):
    """Get user by ID."""
    try:
        result = users.get_user(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"ID: {result.get('id')}")
            click.echo(f"Username: {result.get('username')}")
            click.echo(f"Role: {result.get('role')}")
            click.echo(f"Base Path: {result.get('base_path')}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@users_group.command(name="delete")
@click.argument("id", type=int)
@click.pass_context
def users_delete(ctx, id: int):
    """Delete a user."""
    try:
        result = users.delete_user(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Deleted user {id}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# Task commands
@cli.group(name="tasks")
def tasks_group():
    """Task management."""
    pass


@tasks_group.command(name="list")
@click.option("--type", "task_type", help="Task type (down, transfer, upload, copy, move).")
@click.option("--status", help="Task status.")
@click.option("--page", default=1, help="Page number.")
@click.option("--per-page", default=0, help="Items per page.")
@click.pass_context
def tasks_list(ctx, task_type: str, status: str, page: int, per_page: int):
    """List tasks."""
    try:
        result = tasks.list_tasks(_session, task_type, status, page, per_page)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            items = result.get("content", [])
            if not items:
                click.echo("No tasks found.")
                return

            rows = []
            for item in items:
                rows.append([
                    item.get("id", "")[:8],
                    item.get("type", ""),
                    item.get("status", ""),
                    str(item.get("progress", "0")) + "%",
                ])
            _output_table(["ID", "Type", "Status", "Progress"], rows)
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@tasks_group.command(name="cancel")
@click.argument("id")
@click.pass_context
def tasks_cancel(ctx, id: str):
    """Cancel a task."""
    try:
        result = tasks.cancel_task(_session, id)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Cancelled task {id}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@tasks_group.command(name="delete")
@click.argument("id")
@click.option("--delete-transfer", is_flag=True, help="Delete associated transfer.")
@click.pass_context
def tasks_delete(ctx, id: str, delete_transfer: bool):
    """Delete a task."""
    try:
        result = tasks.delete_task(_session, id, delete_transfer)
        if ctx.obj.get("json"):
            _output_json(result)
        else:
            click.echo(f"Deleted task {id}")
    except OpenListError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# Session commands
@cli.group(name="session")
def session_group():
    """Session management."""
    pass


@session_group.command(name="info")
@click.pass_context
def session_info(ctx):
    """Show session information."""
    info = _session.info()
    if ctx.obj.get("json"):
        _output_json(info)
    else:
        click.echo(f"Base URL: {info['base_url']}")
        click.echo(f"Authenticated: {info['authenticated']}")
        click.echo(f"Current Path: {info['current_path']}")
        click.echo(f"User: {info['user']}")
        click.echo(f"Role: {info['role']}")


@session_group.command(name="clear")
@click.confirmation_option(prompt="Clear session data?")
@click.pass_context
def session_clear(ctx):
    """Clear session data."""
    _session.clear()
    if ctx.obj.get("json"):
        _output_json({"cleared": True})
    else:
        click.echo("Session cleared.")


# REPL
@cli.command(name="repl")
def repl():
    """Interactive REPL mode."""
    skin = ReplSkin("openlist", version="1.0.0")
    skin.print_banner()

    # Load session
    _session.load()

    pt_session = skin.create_prompt_session()

    # Command dispatch
    commands = {
        "auth": "Authentication (login, logout, whoami)",
        "files": "File operations (list, mkdir, rename, move, copy, remove, search)",
        "storage": "Storage management (list, get, delete, enable, disable, drivers)",
        "users": "User management (list, get, delete)",
        "tasks": "Task management (list, cancel, delete)",
        "session": "Session info and clear",
        "help": "Show this help",
        "quit": "Exit REPL",
        "exit": "Exit REPL",
    }

    while True:
        try:
            line = skin.get_input(pt_session, context=_session.current_path)
            if not line:
                continue

            parts = line.strip().split()
            cmd = parts[0].lower()
            args = parts[1:]

            if cmd in ("quit", "exit", "q"):
                skin.print_goodbye()
                break
            elif cmd == "help":
                skin.help(commands)
            elif cmd == "auth":
                _handle_auth_repl(skin, args)
            elif cmd == "files":
                _handle_files_repl(skin, args)
            elif cmd == "storage":
                _handle_storage_repl(skin, args)
            elif cmd == "users":
                _handle_users_repl(skin, args)
            elif cmd == "tasks":
                _handle_tasks_repl(skin, args)
            elif cmd == "session":
                _handle_session_repl(skin, args)
            elif cmd == "cd":
                _handle_cd_repl(skin, args)
            elif cmd == "pwd":
                skin.info(f"Current path: {_session.current_path}")
            else:
                skin.error(f"Unknown command: {cmd}")
                skin.hint("Type 'help' for available commands")

        except KeyboardInterrupt:
            continue
        except EOFError:
            skin.print_goodbye()
            break


def _handle_auth_repl(skin, args):
    """Handle auth commands in REPL."""
    if not args:
        skin.error("Usage: auth <login|logout|whoami>")
        return

    subcmd = args[0]
    if subcmd == "login":
        if len(args) < 3:
            skin.error("Usage: auth login <username> <password> [url]")
            return
        try:
            result = auth.login(_session, args[1], args[2], args[3] if len(args) > 3 else "")
            skin.success(f"Logged in as {result['user'].get('username')}")
        except OpenListError as e:
            skin.error(str(e))
    elif subcmd == "logout":
        auth.logout(_session)
        skin.success("Logged out")
    elif subcmd == "whoami":
        try:
            result = auth.whoami(_session)
            skin.status("Username", result.get("username", "N/A"))
            skin.status("Role", result.get("role", "N/A"))
        except OpenListError as e:
            skin.error(str(e))
    else:
        skin.error(f"Unknown auth command: {subcmd}")


def _handle_files_repl(skin, args):
    """Handle files commands in REPL."""
    if not args:
        skin.error("Usage: files <list|mkdir|rename|move|copy|remove|search>")
        return

    subcmd = args[0]
    try:
        if subcmd == "list":
            path = args[1] if len(args) > 1 else ""
            result = files.list_files(_session, path)
            content = result.get("content", [])
            if not content:
                skin.info("No files found.")
                return
            rows = [["D" if i.get("is_dir") else "F", i.get("name", ""), str(i.get("size", 0))] for i in content]
            skin.table(["Type", "Name", "Size"], rows)
        elif subcmd == "mkdir":
            if len(args) < 2:
                skin.error("Usage: files mkdir <path>")
                return
            files.mkdir(_session, args[1])
            skin.success(f"Created directory: {args[1]}")
        elif subcmd == "rename":
            if len(args) < 3:
                skin.error("Usage: files rename <path> <new_name>")
                return
            files.rename(_session, args[1], args[2])
            skin.success(f"Renamed {args[1]} -> {args[2]}")
        elif subcmd == "remove":
            if len(args) < 2:
                skin.error("Usage: files remove <dir> <name>...")
                return
            dir = args[1]
            names = args[2:]
            files.remove(_session, dir, names)
            skin.success(f"Removed {len(names)} item(s)")
        elif subcmd == "search":
            if len(args) < 2:
                skin.error("Usage: files search <keywords>")
                return
            result = files.search(_session, args[1])
            content = result.get("content", [])
            if not content:
                skin.info("No results found.")
                return
            rows = [[i.get("name", ""), i.get("path", "")] for i in content]
            skin.table(["Name", "Path"], rows)
        else:
            skin.error(f"Unknown files command: {subcmd}")
    except OpenListError as e:
        skin.error(str(e))


def _handle_storage_repl(skin, args):
    """Handle storage commands in REPL."""
    if not args:
        skin.error("Usage: storage <list|get|delete|enable|disable|drivers>")
        return

    subcmd = args[0]
    try:
        if subcmd == "list":
            result = storage.list_storages(_session)
            items = result.get("content", [])
            if not items:
                skin.info("No storages found.")
                return
            rows = [[i.get("id"), i.get("driver"), i.get("mount_path"), "✓" if not i.get("disabled") else "✗"] for i in items]
            skin.table(["ID", "Driver", "Mount Path", "Enabled"], rows)
        elif subcmd == "get":
            if len(args) < 2:
                skin.error("Usage: storage get <id>")
                return
            result = storage.get_storage(_session, int(args[1]))
            skin.status("ID", str(result.get("id")))
            skin.status("Driver", result.get("driver", "N/A"))
            skin.status("Mount Path", result.get("mount_path", "N/A"))
        elif subcmd == "delete":
            if len(args) < 2:
                skin.error("Usage: storage delete <id>")
                return
            storage.delete_storage(_session, int(args[1]))
            skin.success(f"Deleted storage {args[1]}")
        elif subcmd == "enable":
            if len(args) < 2:
                skin.error("Usage: storage enable <id>")
                return
            storage.enable_storage(_session, int(args[1]))
            skin.success(f"Enabled storage {args[1]}")
        elif subcmd == "disable":
            if len(args) < 2:
                skin.error("Usage: storage disable <id>")
                return
            storage.disable_storage(_session, int(args[1]))
            skin.success(f"Disabled storage {args[1]}")
        elif subcmd == "drivers":
            result = storage.list_drivers(_session)
            rows = [[d.get("name", ""), d.get("description", "")] for d in result]
            skin.table(["Name", "Description"], rows)
        else:
            skin.error(f"Unknown storage command: {subcmd}")
    except OpenListError as e:
        skin.error(str(e))


def _handle_users_repl(skin, args):
    """Handle users commands in REPL."""
    if not args:
        skin.error("Usage: users <list|get|delete>")
        return

    subcmd = args[0]
    try:
        if subcmd == "list":
            result = users.list_users(_session)
            items = result.get("content", [])
            if not items:
                skin.info("No users found.")
                return
            rows = [[i.get("id"), i.get("username"), i.get("role"), "✗" if i.get("disabled") else "✓"] for i in items]
            skin.table(["ID", "Username", "Role", "Active"], rows)
        elif subcmd == "get":
            if len(args) < 2:
                skin.error("Usage: users get <id>")
                return
            result = users.get_user(_session, int(args[1]))
            skin.status("Username", result.get("username", "N/A"))
            skin.status("Role", str(result.get("role", "N/A")))
        elif subcmd == "delete":
            if len(args) < 2:
                skin.error("Usage: users delete <id>")
                return
            users.delete_user(_session, int(args[1]))
            skin.success(f"Deleted user {args[1]}")
        else:
            skin.error(f"Unknown users command: {subcmd}")
    except OpenListError as e:
        skin.error(str(e))


def _handle_tasks_repl(skin, args):
    """Handle tasks commands in REPL."""
    if not args:
        skin.error("Usage: tasks <list|cancel|delete>")
        return

    subcmd = args[0]
    try:
        if subcmd == "list":
            result = tasks.list_tasks(_session)
            items = result.get("content", [])
            if not items:
                skin.info("No tasks found.")
                return
            rows = [[i.get("id", "")[:8], i.get("type", ""), i.get("status", ""), str(i.get("progress", 0)) + "%"] for i in items]
            skin.table(["ID", "Type", "Status", "Progress"], rows)
        elif subcmd == "cancel":
            if len(args) < 2:
                skin.error("Usage: tasks cancel <id>")
                return
            tasks.cancel_task(_session, args[1])
            skin.success(f"Cancelled task {args[1]}")
        elif subcmd == "delete":
            if len(args) < 2:
                skin.error("Usage: tasks delete <id>")
                return
            tasks.delete_task(_session, args[1])
            skin.success(f"Deleted task {args[1]}")
        else:
            skin.error(f"Unknown tasks command: {subcmd}")
    except OpenListError as e:
        skin.error(str(e))


def _handle_session_repl(skin, args):
    """Handle session commands in REPL."""
    if not args:
        skin.error("Usage: session <info|clear>")
        return

    subcmd = args[0]
    if subcmd == "info":
        info = _session.info()
        skin.status("Base URL", info["base_url"])
        skin.status("Authenticated", str(info["authenticated"]))
        skin.status("Current Path", info["current_path"])
        skin.status("User", info["user"])
    elif subcmd == "clear":
        _session.clear()
        skin.success("Session cleared")
    else:
        skin.error(f"Unknown session command: {subcmd}")


def _handle_cd_repl(skin, args):
    """Handle cd command in REPL."""
    if not args:
        skin.error("Usage: cd <path>")
        return

    new_path = _session.cd(args[0])
    skin.info(f"Changed to: {new_path}")


def main():
    """CLI entry point."""
    cli()


if __name__ == "__main__":
    main()
