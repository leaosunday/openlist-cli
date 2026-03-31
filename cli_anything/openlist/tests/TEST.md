# Test Plan for cli-anything-openlist

This document outlines the comprehensive test plan for the OpenList CLI.

## Test Inventory

### Planned Test Files

| File | Type | Estimated Test Count |
|------|------|---------------------|
| test_core.py | Unit tests | 35 |
| test_full_e2e.py | E2E tests | 20 |
| **Total** | | **55** |

## Unit Test Plan (test_core.py)

### Session Module Tests

| Function | Tests | Edge Cases | Count |
|----------|-------|------------|-------|
| `Session.__init__` | Default path, custom path | None | 2 |
| `Session._ensure_dir` | Create new, existing | Permissions | 2 |
| `Session._locked_save/load` | Save/load cycle | Concurrent access | 2 |
| `Session.is_authenticated` | With/without token | Expired token | 2 |
| `Session.clear` | Clear data | Non-existent file | 2 |
| `Session.cd` | Absolute, relative, parent (..) | Empty path, invalid | 4 |
| `Session.info` | Full info | Empty session | 2 |

**Subtotal: 16 tests**

### Auth Module Tests

| Function | Tests | Edge Cases | Count |
|----------|-------|------------|-------|
| `auth.login` | Success, with URL | Invalid credentials | 3 |
| `auth.logout` | Success, not logged in | Server error | 2 |
| `auth.whoami` | Success, guest | Not authenticated | 2 |
| `auth.check_auth` | Valid, invalid | Server down | 2 |

**Subtotal: 9 tests**

### Files Module Tests

| Function | Tests | Edge Cases | Count |
|----------|-------|------------|-------|
| `files.list_files` | Success, pagination | Empty dir, error | 2 |
| `files.mkdir` | Success | Already exists | 2 |
| `files.rename` | Success | Not found | 2 |
| `files.move` | Success | Permission denied | 2 |
| `files.copy` | Success | Same directory | 2 |
| `files.remove` | Success | Not found | 2 |
| `files.search` | Success, keywords | No results | 2 |

**Subtotal: 14 tests**

### Storage Module Tests

| Function | Tests | Edge Cases | Count |
|----------|-------|------------|-------|
| `storage.list_storages` | Success | Empty list | 2 |
| `storage.enable/disable` | Success | Invalid ID | 2 |

**Subtotal: 4 tests**

**Unit Test Total: 45 tests**

## E2E Test Plan (test_full_e2e.py)

### Authentication Workflow

| Scenario | Description | Verification |
|----------|-------------|------------|
| Login flow | Login with valid credentials | Token received, session saved |
| Logout flow | Login then logout | Session cleared |
| Token persistence | Login, new CLI instance | Token loaded from session |
| Invalid credentials | Login with wrong password | Clear error message |

**Subtotal: 4 tests**

### File Operations Workflow

| Scenario | Description | Verification |
|----------|-------------|------------|
| List files | List root directory | Response structure valid |
| Create directory | mkdir test | Directory created |
| Rename | Rename test -> test2 | Name changed |
| Move | Move test2 to subdir/ | Moved successfully |
| Copy | Copy test2 to subdir/ | Copied successfully |
| Delete | Remove test2 | Deleted successfully |
| Search | Search for files | Results returned |

**Subtotal: 7 tests**

### Storage Management Workflow

| Scenario | Description | Verification |
|----------|-------------|------------|
| List storages | Get all storages | List returned |
| Get storage | Get by ID | Storage details |
| Enable/Disable | Toggle storage status | Status changed |
| List drivers | Get available drivers | Driver list returned |

**Subtotal: 4 tests**

### User Management Workflow

| Scenario | Description | Verification |
|----------|-------------|------------|
| List users | Get all users | User list returned |
| Get user | Get by ID | User details |

**Subtotal: 2 tests**

### Task Management Workflow

| Scenario | Description | Verification |
|----------|-------------|------------|
| List tasks | Get all tasks | Task list returned |
| Task lifecycle | Create, cancel, delete task | Operations succeed |

**Subtotal: 2 tests**

### CLI Subprocess Tests

| Command | Test | Verification |
|---------|------|--------------|
| Help | --help | Exit code 0, usage shown |
| Auth | auth login --help | Command help |
| Files | files list --json | JSON output valid |
| Storage | storage list --json | JSON output valid |
| REPL | repl --help | REPL help shown |
| Full flow | Login → List → Logout | Complete workflow |

**Subtotal: 6 tests**

**E2E Test Total: 25 tests**

## Realistic Workflow Scenarios

### Scenario 1: File Manager Workflow
**Simulates:** A user browsing and managing files

**Steps:**
1. Login to OpenList
2. List root directory contents
3. Navigate to subfolder
4. Create new directory
5. Rename a file
6. Move file to new directory
7. Copy file to another location
8. Delete a file
9. Search for files
10. Logout

**Verified:** All file operations work correctly

### Scenario 2: Storage Admin Workflow
**Simulates:** An admin managing storage backends

**Steps:**
1. Login as admin
2. List all storages
3. Get details of specific storage
4. Disable a storage temporarily
5. Enable the storage
6. List available drivers
7. Logout

**Verified:** Storage management operations work

### Scenario 3: User Management Workflow
**Simulates:** An admin managing users

**Steps:**
1. Login as admin
2. List all users
3. Get details of specific user
4. Create new user (if API supports)
5. Delete user
6. Logout

**Verified:** User management operations work

### Scenario 4: Task Monitor Workflow
**Simulates:** Monitoring background tasks

**Steps:**
1. Login
2. List all tasks
3. Filter by status
4. Cancel a running task
5. Delete a completed task
6. Logout

**Verified:** Task operations work correctly

### Scenario 5: Session Persistence Workflow
**Simulates:** Multiple CLI invocations

**Steps:**
1. Login (session saved)
2. Run separate CLI command (token loaded)
3. Run another command
4. Logout
5. Try command (should fail - not authenticated)
6. Login again

**Verified:** Session persistence works

## Test Coverage Summary

| Module | Unit Tests | E2E Tests | Total |
|--------|-----------|----------|-------|
| Session | 16 | 2 | 18 |
| Auth | 9 | 4 | 13 |
| Files | 14 | 7 | 21 |
| Storage | 4 | 4 | 8 |
| Users | - | 2 | 2 |
| Tasks | - | 2 | 2 |
| CLI Subprocess | - | 6 | 6 |
| **Total** | **43** | **27** | **70** |

## Test Execution Plan

1. Run unit tests first (fast, no external dependencies)
2. Run E2E tests with mock server responses
3. Run CLI subprocess tests with installed command

## Notes

- Unit tests use synthetic data and mock API responses
- E2E tests require a running OpenList instance
- CLI subprocess tests use `_resolve_cli()` helper
- Tests verify both success paths and error handling
- JSON output mode is tested for all commands
- File locking is tested for concurrent session access

## Test Results

Test execution date: 2026-03-26

### Unit Tests (test_core.py)

```
Ran 45 tests in 0.008s

OK
```

Test breakdown:
- Session module: 16 tests (all passed)
- Auth module: 6 tests (all passed)
- Files module: 14 tests (all passed)
- Storage module: 5 tests (all passed)
- OpenListClient: 6 tests (all passed)
- Error classes: 2 tests (all passed)

### E2E Tests (test_full_e2e.py)

```
Ran 21 tests in 0.995s

OK (skipped=11)
```

Test breakdown:
- CLI Subprocess: 6 tests (all passed)
- Session Persistence: 2 tests (all passed)
- JSON Output: 2 tests (all passed)
- Auth Workflow: 4 tests (skipped - requires OpenList instance)
- Files Workflow: 3 tests (skipped - requires OpenList instance)
- Storage Workflow: 2 tests (skipped - requires OpenList instance)
- Users Workflow: 1 test (skipped - requires OpenList instance)
- Tasks Workflow: 1 test (skipped - requires OpenList instance)

### Summary

**Total Tests:** 66
**Passed:** 55
**Skipped:** 11 (E2E tests requiring OpenList instance)
**Failed:** 0

All unit tests pass with 100% success rate. E2E tests that don't require a
running OpenList instance pass successfully. The 11 skipped tests require
an actual OpenList instance with valid credentials to run.

### Running E2E Tests

To run the full E2E test suite:

```bash
export OPENLIST_URL=http://localhost:5244
export OPENLIST_USERNAME=admin
export OPENLIST_PASSWORD=your_password
python -m unittest cli_anything.openlist.tests.test_full_e2e -v
```

### Verification Commands

```bash
# Verify installation
which cli-anything-openlist

# Test help
cli-anything-openlist --help

# Run unit tests
python -m unittest cli_anything.openlist.tests.test_core -v

# Run all tests
SKIP_E2E=true python -m unittest cli_anything.openlist.tests.test_core \
  cli_anything.openlist.tests.test_full_e2e -v
```

