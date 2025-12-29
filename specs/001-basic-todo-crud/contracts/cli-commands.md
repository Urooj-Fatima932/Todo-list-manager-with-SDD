# CLI Command Contracts

**Feature**: Basic Todo Core Essentials (Phase I)
**Date**: 2025-12-27
**Interface**: Command-line using Rich library

## Overview

This document defines the command-line interface contracts for the Phase I Todo application. All commands are invoked through a single `todo` entry point with subcommands for each operation.

## Command Entry Point

```bash
todo <subcommand> [arguments] [options]
```

**Entry Point**: `src.main:main` (configured in pyproject.toml)
**Implementation**: Rich-based console interface

## Commands

### 1. Add Task (`add`)

**Purpose**: Create a new task with title and optional description (FR-001, FR-002)

**Syntax**:
```bash
todo add <title> [--description <description>]
```

**Arguments**:
- `<title>` (required): Task title (1-500 characters, not blank)

**Options**:
- `-d, --description <text>`: Optional task description (max 5000 characters)

**Examples**:
```bash
# Add task with title only
todo add "Buy groceries"

# Add task with description
todo add "Buy groceries" --description "Milk, eggs, bread"

# Add task with description (short form)
todo add "Call dentist" -d "Schedule annual checkup"
```

**Success Output**:
```
✓ Task added successfully
  ID: 1
  Title: Buy groceries
  Description: Milk, eggs, bread
  Status: [ ] Incomplete
```

**Error Cases**:
- Empty title: `Error: Title cannot be empty`
- Title too long: `Error: Title must be 500 characters or less`
- Description too long: `Error: Description must be 5000 characters or less`

**Exit Codes**:
- `0`: Success
- `1`: Validation error
- `2`: Storage error

---

### 2. List Tasks (`list`)

**Purpose**: Display all tasks with IDs, titles, and status (FR-005, FR-006)

**Syntax**:
```bash
todo list
```

**Arguments**: None

**Options**: None (Phase I - Phase II will add filters)

**Examples**:
```bash
todo list
```

**Success Output** (with tasks):
```
┏━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ ID ┃ Status ┃ Title               ┃ Description           ┃
┡━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ 1  │ [ ]    │ Buy groceries       │ Milk, eggs, bread     │
│ 2  │ [x]    │ Call dentist        │                       │
│ 3  │ [ ]    │ Finish project      │ Sections 3-5 review   │
└────┴────────┴─────────────────────┴───────────────────────┘

Total: 3 tasks (1 completed, 2 pending)
```

**Success Output** (no tasks):
```
No tasks found. Add a task with: todo add "<title>"
```

**Error Cases**:
- Database corruption: `Error: Unable to read tasks database`
- Permission error: `Error: Cannot access tasks database (check permissions)`

**Exit Codes**:
- `0`: Success (even if list is empty)
- `2`: Storage error

---

### 3. Update Task (`update`)

**Purpose**: Modify task title and/or description (FR-007, FR-008)

**Syntax**:
```bash
todo update <id> [--title <title>] [--description <description>]
```

**Arguments**:
- `<id>` (required): Task ID (positive integer)

**Options**:
- `-t, --title <text>`: New title (1-500 characters)
- `-d, --description <text>`: New description (max 5000 characters)
- `--clear-description`: Remove description (set to None)

**Examples**:
```bash
# Update title only
todo update 1 --title "Buy organic groceries"

# Update description only
todo update 1 --description "Organic milk, free-range eggs"

# Update both
todo update 1 -t "Buy organic groceries" -d "Organic milk, eggs"

# Clear description
todo update 1 --clear-description
```

**Success Output**:
```
✓ Task updated successfully
  ID: 1
  Title: Buy organic groceries
  Description: Organic milk, free-range eggs
  Status: [ ] Incomplete
```

**Error Cases**:
- Invalid ID format: `Error: Invalid task ID: 'abc' (must be a positive integer)`
- Task not found: `Error: Task with ID 99 not found` (FR-011)
- No fields specified: `Error: Specify at least one field to update (--title or --description)`
- Empty title: `Error: Title cannot be empty`
- Title too long: `Error: Title must be 500 characters or less`

**Exit Codes**:
- `0`: Success
- `1`: Validation error or task not found
- `2`: Storage error

---

### 4. Toggle Task (`toggle`)

**Purpose**: Mark task as complete or incomplete (FR-009)

**Syntax**:
```bash
todo toggle <id>
```

**Arguments**:
- `<id>` (required): Task ID (positive integer)

**Options**: None

**Examples**:
```bash
# Toggle task 1 to complete
todo toggle 1

# Toggle task 1 back to incomplete
todo toggle 1
```

**Success Output** (toggled to complete):
```
✓ Task marked as complete
  ID: 1
  Title: Buy groceries
  Status: [x] Complete
```

**Success Output** (toggled to incomplete):
```
✓ Task marked as incomplete
  ID: 1
  Title: Buy groceries
  Status: [ ] Incomplete
```

**Error Cases**:
- Invalid ID format: `Error: Invalid task ID: 'abc' (must be a positive integer)` (FR-012)
- Task not found: `Error: Task with ID 99 not found` (FR-011)

**Exit Codes**:
- `0`: Success
- `1`: Validation error or task not found
- `2`: Storage error

---

### 5. Delete Task (`delete`)

**Purpose**: Permanently remove a task (FR-010)

**Syntax**:
```bash
todo delete <id> [--force]
```

**Arguments**:
- `<id>` (required): Task ID (positive integer)

**Options**:
- `-f, --force`: Skip confirmation prompt

**Examples**:
```bash
# Delete with confirmation
todo delete 1

# Delete without confirmation
todo delete 1 --force
```

**Confirmation Prompt** (without --force):
```
Delete task?
  ID: 1
  Title: Buy groceries
  Description: Milk, eggs, bread

This action cannot be undone. Continue? [y/N]:
```

**Success Output**:
```
✓ Task deleted successfully
  ID: 1
  Title: Buy groceries
```

**Cancelled Output**:
```
Deletion cancelled
```

**Error Cases**:
- Invalid ID format: `Error: Invalid task ID: 'abc' (must be a positive integer)` (FR-012)
- Task not found: `Error: Task with ID 99 not found` (FR-011)

**Exit Codes**:
- `0`: Success or cancelled by user
- `1`: Validation error or task not found
- `2`: Storage error

---

## Global Options

**Help**:
```bash
todo --help          # Show general help
todo add --help      # Show help for add command
```

**Version**:
```bash
todo --version       # Display version (0.1.0)
```

## Error Message Format

All errors follow consistent formatting using Rich:

```python
console.print("[red]Error:[/red] <message>")
console.print("[yellow]Hint:[/yellow] <suggestion>")
```

**Examples**:
```
Error: Task with ID 99 not found
Hint: Use 'todo list' to see all task IDs

Error: Title cannot be empty
Hint: Provide a title: todo add "My task title"
```

## Input Validation

### Task ID Validation (FR-012)

```python
def validate_task_id(id_str: str) -> int:
    """
    Validate task ID from user input.

    Args:
        id_str: String input from command line

    Returns:
        Validated integer task ID

    Raises:
        ValueError: If ID is not a positive integer
    """
    try:
        task_id = int(id_str)
        if task_id < 1:
            raise ValueError(f"Task ID must be positive (got: {task_id})")
        return task_id
    except ValueError as e:
        raise ValueError(f"Invalid task ID: '{id_str}' (must be a positive integer)")
```

### Title Validation (FR-001)

- Must not be empty or whitespace only
- Length: 1-500 characters (after trimming)
- Enforced by Pydantic model and CLI layer

### Description Validation (FR-002)

- Optional (can be None/empty)
- Length: 0-5000 characters (after trimming)
- Empty strings normalized to None
- Enforced by Pydantic model

## Output Formatting

### Colors

- **Success**: Green (`[green]`)
- **Error**: Red (`[red]`)
- **Warning**: Yellow (`[yellow]`)
- **Info**: Default white
- **Incomplete tasks**: Default white
- **Completed tasks**: Dim/gray (`[dim]`)

### Status Indicators (FR-006)

- Incomplete: `[ ]`
- Complete: `[x]`

### Tables

- Use `rich.table.Table` for list output
- Borders: Rounded (`box=box.ROUNDED`)
- Header: Bold and colored
- Alignment: Left for text, center for status

## Performance Requirements

All commands must meet SC-001 and SC-002:
- Add + view: < 2 seconds total
- View only: < 1 second
- Update/toggle/delete: < 1 second

## CLI Implementation Notes

### Argument Parsing

Use `argparse` or `typer` (decision in implementation):
- `argparse`: Standard library, no dependencies
- `typer`: Modern, but adds dependency

**Recommendation**: `argparse` for Phase I (zero dependencies beyond Rich)

### Rich Console

```python
from rich.console import Console
from rich.table import Table

console = Console()

# Print with colors
console.print("[green]✓[/green] Success message")

# Create table
table = Table(title="Tasks")
table.add_column("ID", justify="right")
table.add_column("Status", justify="center")
table.add_column("Title")
table.add_column("Description")

for task in tasks:
    status = "[x]" if task.completed else "[ ]"
    style = "dim" if task.completed else ""
    table.add_row(
        str(task.id),
        status,
        task.title,
        task.description or "",
        style=style
    )

console.print(table)
```

## Testing Contract Compliance

### Integration Tests

Each command must have integration tests verifying:
- Correct arguments accepted
- Invalid arguments rejected
- Success output format
- Error output format
- Exit codes
- End-to-end behavior (create, verify in DB, display)

**Test Structure**:
```python
def test_add_command_success(capsys, test_db):
    """Test 'todo add' command with valid input."""
    # Setup
    sys.argv = ["todo", "add", "Test task", "-d", "Test description"]

    # Execute
    exit_code = main()

    # Verify
    assert exit_code == 0
    output = capsys.readouterr().out
    assert "✓ Task added successfully" in output
    assert "Test task" in output

def test_add_command_empty_title(capsys, test_db):
    """Test 'todo add' command with empty title."""
    sys.argv = ["todo", "add", "   "]

    exit_code = main()

    assert exit_code == 1
    output = capsys.readouterr().out
    assert "Error: Title cannot be empty" in output
```

## Future Enhancements (Phase II+)

**Phase II Additions** (not in Phase I scope):
- `todo list --filter <completed|pending>`: Filter by status
- `todo list --sort <created|title>`: Sort options
- `todo search <query>`: Text search
- `todo list --tag <tag>`: Filter by tag
- `todo priority <id> <low|medium|high>`: Set priority

**Phase III Additions** (not in Phase I scope):
- Natural language parsing: `todo "Remind me to call mom tomorrow"`
- Voice commands
- Integration with calendar/reminders

## Appendix: Complete Usage Reference

```
Usage: todo <command> [arguments] [options]

Commands:
  add       Create a new task
  list      Display all tasks
  update    Modify an existing task
  toggle    Mark task as complete/incomplete
  delete    Remove a task

Global Options:
  -h, --help     Show this help message
  -v, --version  Show version number

Examples:
  todo add "Buy groceries" -d "Milk, eggs, bread"
  todo list
  todo update 1 --title "Buy organic groceries"
  todo toggle 1
  todo delete 1 --force

For help on a specific command:
  todo <command> --help
```
