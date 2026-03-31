# OpenList CLI Harness SOP

**Software:** OpenList (https://github.com/OpenListTeam/OpenList)
**CLI Package:** cli-anything-openlist
**Version:** 1.0.0

## Overview

OpenList is a file management platform that aggregates multiple cloud storage backends (Aliyundrive, OneDrive, Google Drive, S3, etc.) into a unified web interface. This CLI provides a command-line interface for managing OpenList instances via their REST API.

## Architecture

### Backend Engine

OpenList is built with:
- **Go** - Backend server using Gin framework
- **REST API** - JSON-based HTTP API
- **SQLite/MySQL/PostgreSQL** - Database for metadata
- **JWT Authentication** - Token-based auth

### CLI Architecture

The CLI follows the cli-anything methodology:

```
cli_anything/openlist/
├── __init__.py           # Package init
├── __main__.py           # python -m entry point
├── openlist_cli.py       # Main Click CLI with REPL
├── README.md             # User documentation
├── skills/
│   └── SKILL.md          # AI-discoverable skill definition
├── core/
│   ├── session.py        # State persistence with file locking
│   ├── auth.py           # Authentication operations
│   ├── files.py          # File CRUD operations
│   ├── storage.py        # Storage management
│   ├── users.py          # User management
│   └── tasks.py          # Task management
├── utils/
│   ├── openlist_backend.py  # HTTP API client
│   └── repl_skin.py      # Unified REPL skin
└── tests/
    ├── TEST.md           # Test plan and results
    ├── test_core.py      # Unit tests (45 tests)
    └── test_full_e2e.py  # E2E tests (21 tests)
```

## Key API Endpoints

### Authentication
- POST `/api/auth/login` - Login with username/password
- GET `/api/auth/logout` - Logout
- GET `/api/me` - Get current user

### Files
- GET `/api/fs/list` - List directory contents
- GET `/api/fs/get` - Get file info
- POST `/api/fs/mkdir` - Create directory
- POST `/api/fs/rename` - Rename file/directory
- POST `/api/fs/move` - Move files
- POST `/api/fs/copy` - Copy files
- POST `/api/fs/remove` - Delete files
- GET `/api/fs/search` - Search files

### Storage Management
- GET `/api/admin/storage/list` - List storages
- POST `/api/admin/storage/get` - Get storage by ID
- POST `/api/admin/storage/create` - Create storage
- POST `/api/admin/storage/update` - Update storage
- POST `/api/admin/storage/delete` - Delete storage
- POST `/api/admin/storage/enable` - Enable storage
- POST `/api/admin/storage/disable` - Disable storage

### User Management
- GET `/api/admin/user/list` - List users
- POST `/api/admin/user/get` - Get user by ID
- POST `/api/admin/user/create` - Create user
- POST `/api/admin/user/update` - Update user
- POST `/api/admin/user/delete` - Delete user

### Tasks
- GET `/api/task/list` - List tasks
- POST `/api/task/cancel` - Cancel task
- POST `/api/task/delete` - Delete task
- POST `/api/task/retry` - Retry task

## CLI Command Groups

```bash
# Authentication
cli-anything-openlist auth login -u <user> -p <pass>
cli-anything-openlist auth logout
cli-anything-openlist auth whoami

# File Operations
cli-anything-openlist files list [--path <path>]
cli-anything-openlist files mkdir <path>
cli-anything-openlist files rename <path> <name>
cli-anything-openlist files move <src> <dst> <names...>
cli-anything-openlist files copy <src> <dst> <names...>
cli-anything-openlist files remove <dir> <names...>
cli-anything-openlist files search <keywords>

# Storage Management
cli-anything-openlist storage list
cli-anything-openlist storage get <id>
cli-anything-openlist storage enable <id>
cli-anything-openlist storage disable <id>
cli-anything-openlist storage delete <id>
cli-anything-openlist storage drivers

# User Management
cli-anything-openlist users list
cli-anything-openlist users get <id>
cli-anything-openlist users delete <id>

# Task Management
cli-anything-openlist tasks list [--type <type>] [--status <status>]
cli-anything-openlist tasks cancel <id>
cli-anything-openlist tasks delete <id> [--delete-transfer]

# Session
cli-anything-openlist session info
cli-anything-openlist session clear

# Interactive REPL
cli-anything-openlist repl
```

## State Model

### Session Persistence

Session data is stored in `~/.cli-anything-openlist/session.json`:

```json
{
  "base_url": "http://localhost:5244",
  "token": "jwt_token_here",
  "current_path": "/documents",
  "user_info": {
    "username": "admin",
    "role": 2
  }
}
```

File locking is used for safe concurrent access.

### Session Navigation

The REPL maintains a current path state:
- `cd <path>` - Change directory (absolute or relative)
- `pwd` - Show current path
- Path normalization handles `..` and `.`

## Output Formats

### Human-Readable (default)

```
Type  Name              Size      Modified
----  ----              ----      --------
D     documents         -         2024-01-15 10:30:00
F     report.pdf        2.5 MB    2024-01-15 10:30:00
```

### JSON (--json flag)

```json
{
  "content": [
    {"name": "documents", "size": 0, "is_dir": true},
    {"name": "report.pdf", "size": 2621440, "is_dir": false}
  ],
  "total": 2
}
```

## Testing

### Unit Tests

```bash
python -m unittest cli_anything.openlist.tests.test_core -v
# 45 tests, all passing
```

### E2E Tests

```bash
export OPENLIST_URL=http://localhost:5244
export OPENLIST_USERNAME=admin
export OPENLIST_PASSWORD=secret
python -m unittest cli_anything.openlist.tests.test_full_e2e -v
# 21 tests (11 require OpenList instance)
```

## Implementation Notes

### HTTP Client

Uses `urllib.request` (no external dependencies) with:
- Timeout: 30 seconds
- Automatic JSON parsing
- Error handling for 401/403/404/500

### Authentication Flow

1. Login sends username/password to `/api/auth/login`
2. JWT token returned in response
3. Token stored in session file
4. Token sent as `Authorization` header on subsequent requests
5. Logout clears session data

### File Locking

Session save uses `fcntl.flock` for exclusive locking:
```python
f = open(path, "r+")  # No truncation on open
fcntl.flock(f.fileno(), fcntl.LOCK_EX)
f.truncate()  # Truncate INSIDE the lock
json.dump(data, f)
```

### REPL Mode

- Uses `prompt_toolkit` for enhanced input
- Command history stored in `~/.cli-anything-openlist/history`
- Auto-detected SKILL.md path for agent discovery
- Unified skin with branded colors and messages

## Dependencies

- Python >= 3.10
- click >= 8.0.0
- prompt-toolkit >= 3.0.0

## Success Criteria

✅ All core modules implemented
✅ CLI supports both one-shot commands and REPL mode
✅ `--json` output mode works for all commands
✅ All tests pass (100% unit test pass rate)
✅ Subprocess tests use `_resolve_cli()` and pass
✅ TEST.md contains both plan and results
✅ README.md documents installation and usage
✅ SKILL.md is generated with proper YAML frontmatter
✅ setup.py is created and local installation works
✅ CLI is available in PATH as `cli-anything-openlist`

## Future Enhancements

Potential improvements:
- File upload/download support
- Progress bars for large operations
- Batch operations
- Export/import storage configurations
- WebSocket support for real-time updates
- Shell completion scripts
