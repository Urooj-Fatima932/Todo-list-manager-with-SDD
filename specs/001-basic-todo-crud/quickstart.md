# Quickstart Guide: Basic Todo CLI

**Phase**: I (Basic CRUD)
**Target Audience**: End users and developers
**Estimated Setup Time**: 5 minutes

## Prerequisites

- **Python**: Version 3.13 or higher
- **UV**: Python project manager ([installation guide](https://github.com/astral-sh/uv))
- **Operating System**: Windows, macOS, or Linux

**Verify Prerequisites**:
```bash
python --version    # Should show 3.13 or higher
uv --version        # Should show UV is installed
```

## Installation

### 1. Clone Repository (if applicable)

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Install Dependencies

```bash
uv sync
```

This command:
- Reads `pyproject.toml` for dependencies
- Creates/updates virtual environment
- Installs Rich CLI library and pytest

### 3. Verify Installation

```bash
uv run todo --version
```

**Expected Output**:
```
Todo CLI v0.1.0 (Phase I)
```

## Quick Start (5 Minute Tutorial)

### Step 1: Add Your First Task

```bash
uv run todo add "Buy groceries" --description "Milk, eggs, bread"
```

**Output**:
```
✓ Task added successfully
  ID: 1
  Title: Buy groceries
  Description: Milk, eggs, bread
  Status: [ ] Incomplete
```

### Step 2: View Your Tasks

```bash
uv run todo list
```

**Output**:
```
┏━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ ID ┃ Status ┃ Title         ┃ Description     ┃
┡━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 1  │ [ ]    │ Buy groceries │ Milk, eggs, ... │
└────┴────────┴───────────────┴─────────────────┘

Total: 1 task (0 completed, 1 pending)
```

### Step 3: Mark Task as Complete

```bash
uv run todo toggle 1
```

**Output**:
```
✓ Task marked as complete
  ID: 1
  Title: Buy groceries
  Status: [x] Complete
```

### Step 4: Update a Task

```bash
uv run todo update 1 --title "Buy organic groceries"
```

**Output**:
```
✓ Task updated successfully
  ID: 1
  Title: Buy organic groceries
  Description: Milk, eggs, bread
  Status: [x] Complete
```

### Step 5: Delete a Task

```bash
uv run todo delete 1
```

**Confirmation Prompt**:
```
Delete task?
  ID: 1
  Title: Buy organic groceries

This action cannot be undone. Continue? [y/N]: y
```

**Output**:
```
✓ Task deleted successfully
  ID: 1
  Title: Buy organic groceries
```

## Common Operations

### Add Tasks

```bash
# With description
uv run todo add "Call dentist" -d "Schedule annual checkup"

# Without description
uv run todo add "Finish report"

# With long description
uv run todo add "Project planning" -d "Review requirements, create timeline, assign tasks"
```

### View Tasks

```bash
# List all tasks
uv run todo list
```

### Update Tasks

```bash
# Update title
uv run todo update 2 --title "Call dentist - urgent"

# Update description
uv run todo update 2 -d "Schedule checkup ASAP"

# Update both
uv run todo update 2 -t "Call dentist" -d "Annual checkup"

# Clear description
uv run todo update 2 --clear-description
```

### Toggle Completion

```bash
# Mark as complete
uv run todo toggle 2

# Mark as incomplete (toggle again)
uv run todo toggle 2
```

### Delete Tasks

```bash
# With confirmation
uv run todo delete 2

# Without confirmation (force)
uv run todo delete 2 --force
```

## File Locations

### Data Storage

**Database**: `todos.db` (SQLite)
**Location**: Same directory as application
**Backup**: Copy `todos.db` to backup location

```bash
# Backup database
cp todos.db todos.db.backup

# Restore from backup
cp todos.db.backup todos.db
```

### Application Files

```
project-root/
├── pyproject.toml       # Project configuration
├── uv.lock              # Dependency lockfile
├── todos.db             # Your tasks (created on first run)
└── src/
    ├── main.py          # CLI entry point
    ├── models/          # Data models
    ├── services/        # Business logic
    └── cli/             # Command handlers
```

## Troubleshooting

### Issue: "Command not found: todo"

**Solution**: Use `uv run todo` instead of just `todo`

**Alternative**: Create alias (optional)
```bash
# Bash/Zsh
alias todo="uv run todo"

# PowerShell
Set-Alias -Name todo -Value "uv run todo"
```

### Issue: "Database is locked"

**Cause**: Another instance of the application is running

**Solution**:
1. Close all other terminal windows running `todo`
2. Wait 5 seconds for locks to release
3. Try again

### Issue: "Permission denied" when accessing todos.db

**Solution**:
```bash
# Linux/macOS
chmod 644 todos.db

# Windows
# Right-click todos.db → Properties → Security → Edit permissions
```

### Issue: Invalid task ID error

**Example**: `Error: Invalid task ID: 'abc' (must be a positive integer)`

**Solution**:
- Task IDs must be positive integers (1, 2, 3, ...)
- Use `todo list` to see valid task IDs
- Don't use quotes around numbers: `todo toggle 1` (not `"1"`)

### Issue: Empty task list after restart

**Cause**: Database file moved or deleted

**Solution**:
- Check for `todos.db` in current directory
- Restore from backup if available
- If no backup, database is lost (start fresh)

## Advanced Usage

### Creating Shell Alias (Optional)

**Bash/Zsh** (add to `~/.bashrc` or `~/.zshrc`):
```bash
alias todo="uv run todo"
```

**PowerShell** (add to profile):
```powershell
function todo { uv run todo @args }
```

After creating alias, use shorter commands:
```bash
todo add "My task"
todo list
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing

# Run specific test file
uv run pytest tests/integration/test_cli_commands.py

# Run specific test
uv run pytest tests/unit/test_models.py::test_task_creation
```

### Development Mode

```bash
# Install development dependencies
uv sync --dev

# Run linter
uv run ruff check src/

# Format code
uv run ruff format src/
```

## Data Migration (Future Phases)

### Phase II Migration (PostgreSQL)

When Phase II is released, you'll migrate from SQLite to PostgreSQL:

```bash
# Export current data (Phase II tool)
todo export --format sql --output tasks_backup.sql

# After Phase II setup
todo import --format sql --input tasks_backup.sql
```

**Note**: Phase I data will be preserved during Phase II upgrade.

## Getting Help

### Command Help

```bash
# General help
uv run todo --help

# Help for specific command
uv run todo add --help
uv run todo update --help
```

### Documentation

- **Specification**: `specs/001-basic-todo-crud/spec.md`
- **Data Model**: `specs/001-basic-todo-crud/data-model.md`
- **CLI Contracts**: `specs/001-basic-todo-crud/contracts/cli-commands.md`
- **Implementation Plan**: `specs/001-basic-todo-crud/plan.md`

### Support

- Check `CLAUDE.md` for project context
- Review `AGENTS.md` for development workflow
- File issues via project's issue tracker (if available)

## Performance Tips

- **Bulk Operations**: Phase I processes tasks one at a time. For large imports, wait for Phase II.
- **Database Size**: SQLite handles 100k+ tasks efficiently. No optimization needed for Phase I.
- **Backup Strategy**: Backup `todos.db` regularly (simple file copy).

## What's Next?

### Current Phase: Phase I (Basic CRUD)

You have:
- ✅ Add tasks
- ✅ View tasks
- ✅ Update tasks
- ✅ Toggle completion
- ✅ Delete tasks

### Upcoming: Phase II (Organization)

Features planned:
- Task priorities (low, medium, high)
- Tags for categorization
- Search and filter
- Sort options
- PostgreSQL database

### Future: Phase III (AI Integration)

Features planned:
- Natural language input: "Remind me to call mom tomorrow"
- AI-powered task management
- Conversational interface

## Examples for Common Workflows

### Daily Task Management

```bash
# Morning: Add today's tasks
uv run todo add "Check emails"
uv run todo add "Team standup at 10am"
uv run todo add "Finish project report" -d "Focus on sections 3-5"

# View tasks
uv run todo list

# Throughout day: Mark completed
uv run todo toggle 1  # Checked emails
uv run todo toggle 2  # Attended standup

# End of day: Review remaining tasks
uv run todo list
```

### Shopping List

```bash
# Create shopping tasks
uv run todo add "Milk"
uv run todo add "Eggs"
uv run todo add "Bread"
uv run todo add "Coffee" -d "Ground, dark roast"

# At store: Mark items as you shop
uv run todo toggle 1
uv run todo toggle 2

# After shopping: Delete all completed
uv run todo delete 1 --force
uv run todo delete 2 --force
```

### Project Tasks

```bash
# Setup project tasks
uv run todo add "Research competitors" -d "Analyze top 5 competitors"
uv run todo add "Design mockups" -d "3 variations for homepage"
uv run todo add "Setup dev environment"

# Update as work progresses
uv run todo update 1 -d "Analyzed 3/5 competitors, notes in doc"
uv run todo toggle 3  # Dev environment ready

# View progress
uv run todo list
```

## Appendix: Command Reference Card

| Command | Action | Example |
|---------|--------|---------|
| `add` | Create new task | `todo add "Title" -d "Desc"` |
| `list` | Show all tasks | `todo list` |
| `update` | Modify task | `todo update 1 -t "New title"` |
| `toggle` | Complete/incomplete | `todo toggle 1` |
| `delete` | Remove task | `todo delete 1` |
| `--help` | Show help | `todo --help` |
| `--version` | Show version | `todo --version` |

## Quick Tips

💡 **Tip 1**: Task IDs never change. Deleted IDs won't be reused.
💡 **Tip 2**: Use `--force` flag to skip delete confirmations in scripts.
💡 **Tip 3**: Tasks persist between sessions automatically.
💡 **Tip 4**: Backup `todos.db` before major operations.
💡 **Tip 5**: Status `[ ]` = incomplete, `[x]` = complete.

---

**Ready to start?** Run: `uv run todo add "My first task"`
