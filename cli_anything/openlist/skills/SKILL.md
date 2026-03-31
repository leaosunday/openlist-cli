---
name: cli-anything-openlist
description: CLI for managing OpenList file management platform via REST API
triggers:
  - openlist
  - cli-anything-openlist
  - file management
  - storage management
---

# cli-anything-openlist

A command-line interface for managing OpenList instances via their REST API.

## Installation

```bash
pip install cli-anything-openlist
```

Prerequisites:
- Python 3.10+
- An OpenList instance (local or remote)

## Quick Start

```bash
# Login to your OpenList instance
cli-anything-openlist auth login -u admin -p password --url http://localhost:5244

# Or use environment variable
export OPENLIST_URL=http://localhost:5244

# List files
cli-anything-openlist files list

# Enter interactive mode
cli-anything-openlist
```

## Command Groups

### Authentication (`auth`)

| Command | Description |
|---------|-------------|
| `auth login` | Authenticate with username/password |
| `auth logout` | Clear authentication |
| `auth whoami` | Show current user info |

### File Operations (`files`)

| Command | Description |
|---------|-------------|
| `files list` | List files in directory |
| `files mkdir` | Create directory |
| `files rename` | Rename file/directory |
| `files move` | Move files/directories |
| `files copy` | Copy files/directories |
| `files remove` | Delete files/directories |
| `files search` | Search for files |

### Storage Management (`storage`)

| Command | Description |
|---------|-------------|
| `storage list` | List all storage backends |
| `storage get` | Get storage details by ID |
| `storage delete` | Delete storage |
| `storage enable` | Enable storage |
| `storage disable` | Disable storage |
| `storage drivers` | List available drivers |

### User Management (`users`)

| Command | Description |
|---------|-------------|
| `users list` | List all users |
| `users get` | Get user details by ID |
| `users delete` | Delete user |

### Task Management (`tasks`)

| Command | Description |
|---------|-------------|
| `tasks list` | List background tasks |
| `tasks cancel` | Cancel a task |
| `tasks delete` | Delete a task |

### Session Management (`session`)

| Command | Description |
|---------|-------------|
| `session info` | Show session state |
| `session clear` | Clear session data |

### Interactive Mode (`repl`)

Launch interactive REPL for enhanced experience:

```bash
cli-anything-openlist repl
```

REPL supports tab completion, command history, and a styled prompt.

## Global Flags

| Flag | Description |
|------|-------------|
| `--json` | Output in JSON format |
| `--url` | OpenList instance URL |
| `--help` | Show help for any command |

## Agent Usage

### For Scripts and Automation

Use `--json` for machine-parseable output:

```bash
# Get JSON output for processing
cli-anything-openlist --json files list

# Extract specific fields with jq
cli-anything-openlist --json files list | jq '.content[].name'

# Check authentication status
cli-anything-openlist --json session info | jq '.authenticated'
```

### Common Patterns

**Check if authenticated:**
```bash
cli-anything-openlist session info --json | jq -e '.authenticated' > /dev/null 2>&1
```

**List storages and extract mount paths:**
```bash
cli-anything-openlist --json storage list | jq -r '.content[].mount_path'
```

**Search files and get paths:**
```bash
cli-anything-openlist --json files search "document" | jq -r '.content[].path'
```

**Check task status:**
```bash
cli-anything-openlist --json tasks list | jq '.content[] | select(.status == "running")'
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENLIST_URL` | Default OpenList instance URL |
| `CLI_ANYTHING_NO_COLOR` | Disable colored output |

## Session Persistence

Session data (URL, token, current path) is stored in `~/.cli-anything-openlist/session.json`
with file locking for safe concurrent access.

## Error Handling

The CLI provides clear error messages:

- Authentication errors: "Not authenticated. Use 'auth login' first."
- Connection errors: "Connection failed: ..."
- API errors: Server-provided error message

Use `--json` for consistent error format:
```json
{"error": "Not authenticated", "code": 401}
```

## REPL Commands

When in REPL mode:

```
auth login <user> <pass>     Authenticate
auth logout                  Logout
auth whoami                  Show current user
files list [path]            List files
files mkdir <path>           Create directory
files rename <path> <name>   Rename
files move <src> <dst> <names...>  Move files
files copy <src> <dst> <names...>  Copy files
files remove <dir> <names...>      Delete files
files search <keywords>      Search files
storage list                 List storages
storage get <id>             Get storage details
storage enable|disable <id>  Toggle storage
users list                   List users
tasks list                   List tasks
session info                 Show session info
cd <path>                    Change directory
pwd                          Show current path
help                         Show help
quit/exit                    Exit REPL
```

## Examples

### File Management Workflow

```bash
# Login
cli-anything-openlist auth login -u admin -p secret

# List root directory
cli-anything-openlist files list

# Create a folder
cli-anything-openlist files mkdir /newfolder

# Rename a file
cli-anything-openlist files rename /oldname.txt /newname.txt

# Search for PDF files
cli-anything-openlist files search "pdf" --json

# Logout
cli-anything-openlist auth logout
```

### Storage Management Workflow

```bash
# List all storages
cli-anything-openlist storage list --json

# Get storage details
cli-anything-openlist storage get 1 --json

# Disable a storage temporarily
cli-anything-openlist storage disable 1

# List available drivers
cli-anything-openlist storage drivers
```

### Task Monitoring Workflow

```bash
# List all running tasks
cli-anything-openlist tasks list --status running --json

# Cancel a specific task
cli-anything-openlist tasks cancel "task-id-123"

# Delete completed tasks
cli-anything-openlist tasks list --status succeeded --json | \
  jq -r '.content[].id' | \
  xargs -I {} cli-anything-openlist tasks delete {}
```

## API Reference

This CLI wraps the OpenList REST API. For API details, see:
https://doc.oplist.org

## License

AGPL-3.0
