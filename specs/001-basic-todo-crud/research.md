# Research: Storage Technology Decision

**Feature**: Basic Todo Core Essentials (Phase I)
**Date**: 2025-12-27
**Status**: Completed

## Overview

Phase 0 research to resolve the storage technology decision for Phase I Todo application. The spec allows either JSON or SQLite for local file-based persistence. This research evaluates both options to make an informed architectural decision.

## Research Questions

1. **JSON vs SQLite**: Which persistence technology best serves Phase I requirements while supporting Phase II migration to PostgreSQL?
2. **Rich CLI Library**: Best practices for using Rich in Python CLI applications
3. **UV Project Management**: Project structure and dependency management with UV for Python 3.13+

## Findings

### 1. Storage Technology: JSON vs SQLite

#### Decision: **SQLite**

#### Rationale

**SQLite Advantages**:
1. **Phase II Migration Path**: SQLite uses SQL, making migration to PostgreSQL straightforward
   - Shared query patterns and data modeling concepts
   - Easy to write migration scripts that translate SQLite SQL to PostgreSQL
   - Developers gain SQL proficiency that transfers directly to Phase II

2. **Data Integrity**: ACID transactions prevent corruption
   - Atomic writes protect against partial updates
   - Handles concurrent access better than file locks
   - Built-in data type validation

3. **Performance**: Native binary format faster than JSON parsing
   - Indexed queries for future optimization (Phase II search/filter)
   - Efficient storage for 1,000+ tasks
   - No need to load entire dataset into memory

4. **Schema Evolution**: ALTER TABLE support for future fields
   - Can add columns without rewriting entire database
   - Easier to maintain backward compatibility

5. **Standard Library**: Built into Python, no external dependencies
   - Same "zero install" benefit as JSON
   - Cross-platform consistency

**JSON Disadvantages**:
1. File locking complexity for concurrent access
2. No transaction support - risk of data corruption
3. Must parse entire file for any operation
4. Migration to PostgreSQL requires learning SQL from scratch
5. No built-in schema validation

**JSON Advantages** (acknowledged but outweighed):
1. Human-readable for debugging
2. Slightly simpler code for trivial read/write

**Alternatives Considered**:
- **JSON**: Rejected due to lack of ACID guarantees and poor Phase II migration path
- **Pickle**: Rejected due to security concerns and non-portability
- **CSV**: Rejected due to lack of nested structure support (description field)

#### Implementation Notes

**SQLite Schema** (Phase I):
```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    completed BOOLEAN NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
```

**Phase II Migration Strategy** (documented for future):
1. Export SQLite data to SQL dump
2. Adjust data types for PostgreSQL (TEXT → VARCHAR, BOOLEAN → BOOLEAN)
3. Import to PostgreSQL
4. Update connection string in code
5. Test with existing unit tests

### 2. Rich CLI Library Best Practices

#### Key Patterns for Todo Application

**Console Initialization**:
```python
from rich.console import Console
from rich.table import Table

console = Console()
```

**Table Display for Task List**:
- Use `rich.table.Table` for formatted task list
- Columns: ID, Status ([ ] / [x]), Title, Description
- Apply styling for completed vs incomplete tasks

**Error Messages**:
- Use `console.print("[red]Error:[/red] Task not found")` for errors
- Consistent color scheme: red for errors, green for success, yellow for warnings

**Prompts** (Phase I - simple, Phase II+ could use rich.prompt):
- Use `input()` for Phase I simplicity
- Can upgrade to `rich.prompt.Prompt` in Phase II for validation

**Progress/Status**:
- Use `console.print("[green]✓[/green] Task added successfully")`
- Emoji + color for visual feedback

#### Dependencies
```toml
[project.dependencies]
python = "^3.13"
rich = "^13.7.0"
```

### 3. UV Project Management

#### Project Initialization

**pyproject.toml Structure**:
```toml
[project]
name = "todo-cli"
version = "0.1.0"
description = "Phase I Basic Todo CLI Application"
requires-python = ">=3.13"
dependencies = [
    "rich>=13.7.0",
]

[project.scripts]
todo = "src.main:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]

[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
```

#### UV Commands Reference

- **Install dependencies**: `uv sync`
- **Add dependency**: `uv add <package>`
- **Run application**: `uv run todo` (via project.scripts)
- **Run tests**: `uv run pytest`
- **Run with coverage**: `uv run pytest --cov=src --cov-report=term-missing`

#### Source Structure
- Place all source in `src/` directory
- Use `src.module` imports (not relative imports at package level)
- Entry point: `src.main:main` function
- Tests mirror src structure in `tests/` directory

## Additional Research

### Error Handling Patterns

**ID Validation**:
```python
def validate_task_id(task_id: str) -> int:
    """Validate and convert task ID string to integer."""
    try:
        id_int = int(task_id)
        if id_int < 1:
            raise ValueError("Task ID must be positive")
        return id_int
    except ValueError:
        raise ValueError(f"Invalid task ID: {task_id}")
```

**Storage Error Handling**:
- Catch `sqlite3.DatabaseError` for corruption
- Catch `sqlite3.OperationalError` for permission issues
- Provide user-friendly messages per FR-011

### Data Validation with Pydantic v2

**Task Model**:
```python
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class Task(BaseModel):
    id: int | None = None
    title: str = Field(min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=5000)
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.now)

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Title cannot be empty or whitespace only')
        return v.strip()
```

### Testing Strategy

**Unit Tests** (services, models):
- Mock SQLite database with in-memory `:memory:` database
- Test each CRUD operation independently
- Validate Pydantic model constraints

**Integration Tests** (CLI):
- Use pytest's `capsys` fixture to capture output
- Test full command execution flow
- Verify persistence across operations

**Fixtures**:
```python
import pytest
import sqlite3
from pathlib import Path

@pytest.fixture
def test_db(tmp_path: Path):
    """Create temporary test database."""
    db_path = tmp_path / "test_todos.db"
    conn = sqlite3.connect(db_path)
    # Initialize schema
    yield db_path
    conn.close()
```

## Summary

### Key Decisions

| Decision | Choice | Primary Reason |
|----------|--------|----------------|
| **Storage** | SQLite | Phase II migration path + ACID guarantees |
| **CLI Library** | Rich 13.7+ | Professional output formatting + color support |
| **Project Tool** | UV | Modern Python dependency management for 3.13+ |
| **Validation** | Pydantic v2 | Type safety + data validation |
| **Testing** | pytest | Standard Python testing framework |

### Technology Stack (Phase I)

- **Language**: Python 3.13+
- **CLI**: Rich 13.7+
- **Storage**: SQLite (standard library)
- **Validation**: Pydantic v2
- **Testing**: pytest with coverage
- **Linting**: ruff
- **Project Management**: UV

### Next Steps

All NEEDS CLARIFICATION items resolved. Ready to proceed to Phase 1: Design & Contracts.
