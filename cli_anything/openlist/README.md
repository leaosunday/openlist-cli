# cli-anything-openlist

A command-line interface for managing OpenList file management platform.

## Installation

### Prerequisites

- Python 3.10+
- An OpenList instance (local or remote)

### Install from source

```bash
cd agent-harness
pip install -e .
```

### Verify installation

```bash
which cli-anything-openlist
cli-anything-openlist --help
```

## Usage

### Quick Start

```bash
# Login to your OpenList instance
cli-anything-openlist auth login -u admin -p password --url http://localhost:5244

# Or set environment variable
export OPENLIST_URL=http://localhost:5244
cli-anything-openlist auth login -u admin -p password

# List files
cli-anything-openlist files list

# Enter interactive REPL
cli-anything-openlist
```

### Authentication

```bash
# Login
cli-anything-openlist auth login -u <username> -p <password> [--url <url>]

# Check current user
cli-anything-openlist auth whoami

# Logout
cli-anything-openlist auth logout
```

### File Operations

```bash
# List files in a directory
cli-anything-openlist files list [--path /some/path] [--page 1] [--per-page 20]

# Create a directory
cli-anything-openlist files mkdir /path/to/new/directory

# Rename a file or directory
cli-anything-openlist files rename /old/path /new/name

# Move files
cli-anything-openlist files move /source/dir /dest/dir file1 file2

# Copy files
cli-anything-openlist files copy /source/dir /dest/dir file1 file2

# Delete files
cli-anything-openlist files remove /parent/dir file1 file2

# Search files
cli-anything-openlist files search "keywords" [--scope <scope>] [--parent <parent>]
```

### Storage Management

```bash
# List all storages
cli-anything-openlist storage list

# Get storage details
cli-anything-openlist storage get <id>

# Enable/disable storage
cli-anything-openlist storage enable <id>
cli-anything-openlist storage disable <id>

# Delete storage
cli-anything-openlist storage delete <id>

# List available drivers
cli-anything-openlist storage drivers
```

### User Management

```bash
# List users
cli-anything-openlist users list

# Get user details
cli-anything-openlist users get <id>

# Delete user
cli-anything-openlist users delete <id>
```

### Task Management

```bash
# List tasks
cli-anything-openlist tasks list [--type <type>] [--status <status>]

# Cancel a task
cli-anything-openlist tasks cancel <id>

# Delete a task
cli-anything-openlist tasks delete <id> [--delete-transfer]
```

### Session Management

```bash
# Show session info
cli-anything-openlist session info

# Clear session
cli-anything-openlist session clear
```

### REPL Mode

Enter interactive mode for an enhanced experience:

```bash
cli-anything-openlist repl
# or simply
cli-anything-openlist
```

REPL commands:
- `auth login <user> <pass>` - Login
- `auth logout` - Logout
- `auth whoami` - Current user
- `files list [path]` - List files
- `files mkdir <path>` - Create directory
- `files rename <path> <name>` - Rename
- `files remove <dir> <name>...` - Remove
- `files search <keywords>` - Search
- `storage list` - List storages
- `storage get <id>` - Get storage
- `storage enable|disable <id>` - Toggle storage
- `users list` - List users
- `tasks list` - List tasks
- `session info` - Session info
- `cd <path>` - Change directory
- `pwd` - Show current path
- `help` - Show help
- `quit` or `exit` - Exit REPL

### JSON Output

All commands support JSON output with the `--json` flag:

```bash
cli-anything-openlist --json files list
cli-anything-openlist --json storage list
```

## Environment Variables

- `OPENLIST_URL`: Default OpenList instance URL
- `CLI_ANYTHING_NO_COLOR`: Disable colored output

## Session File

Session data is stored at `~/.cli-anything-openlist/session.json` with file locking
for safe concurrent access.

## Testing

```bash
# Run all tests
pytest cli_anything/openlist/tests/ -v

# Run with force-installed mode
CLI_ANYTHING_FORCE_INSTALLED=1 pytest cli_anything/openlist/tests/ -v -s
```

## API Reference

This CLI interacts with the OpenList REST API. See the OpenList documentation
for API details: https://doc.oplist.org

## License

AGPL-3.0 (same as OpenList)
