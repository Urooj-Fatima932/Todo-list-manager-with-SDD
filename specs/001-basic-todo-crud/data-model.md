# Data Model: Basic Todo Core Essentials

**Feature**: 001-basic-todo-crud
**Date**: 2025-12-27
**Storage**: SQLite (Phase I) → PostgreSQL (Phase II)

## Overview

This document defines the data model for Phase I of the Todo application. The model is intentionally simple to support the five core CRUD operations while establishing a foundation for Phase II enhancements (priorities, tags, search).

## Entity: Task

### Description

Represents a single todo item with title, optional description, completion status, and creation timestamp.

### Pydantic Model (Application Layer)

```python
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class Task(BaseModel):
    """Todo task with validation."""

    id: int | None = Field(
        default=None,
        description="Auto-generated unique identifier (set by database)"
    )

    title: str = Field(
        min_length=1,
        max_length=500,
        description="Task title (required, 1-500 characters)"
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
        description="Optional task description (max 5000 characters)"
    )

    completed: bool = Field(
        default=False,
        description="Task completion status"
    )

    created_at: datetime = Field(
        default_factory=datetime.now,
        description="Task creation timestamp (UTC)"
    )

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        """Ensure title is not empty or whitespace only."""
        if not v.strip():
            raise ValueError('Title cannot be empty or whitespace only')
        return v.strip()

    @field_validator('description')
    @classmethod
    def description_trim(cls, v: str | None) -> str | None:
        """Trim description whitespace."""
        if v is None:
            return None
        stripped = v.strip()
        return stripped if stripped else None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "title": "Buy groceries",
                    "description": "Get milk, eggs, bread",
                    "completed": False,
                    "created_at": "2025-12-27T10:30:00"
                }
            ]
        }
    }
```

### SQLite Schema (Persistence Layer)

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL CHECK(length(trim(title)) > 0),
    description TEXT,
    completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'utc'))
);

-- Index for potential Phase II sorting by creation date
CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON tasks(created_at);

-- Index for potential Phase II filtering by completion status
CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(completed);
```

**Notes**:
- SQLite uses `INTEGER` for booleans (0 = false, 1 = true)
- `created_at` stored as ISO 8601 text for portability
- Indexes added proactively for Phase II performance (minimal overhead in Phase I)
- `CHECK` constraints enforce data integrity at database level

### Field Specifications

| Field | Type | Required | Constraints | Default | Description |
|-------|------|----------|-------------|---------|-------------|
| `id` | int | No (auto) | > 0, unique | Auto-increment | Unique task identifier |
| `title` | str | Yes | 1-500 chars, not blank | None | Task title |
| `description` | str | No | 0-5000 chars | None | Optional details |
| `completed` | bool | Yes | true/false | false | Completion status |
| `created_at` | datetime | Yes | Valid UTC datetime | Current time | Creation timestamp |

### Validation Rules

**FR-001 Compliance** (Title required):
- Pydantic: `min_length=1` enforces non-empty
- Validator: Strips whitespace and rejects blank strings
- SQLite: `CHECK(length(trim(title)) > 0)` enforces at DB level

**FR-002 Compliance** (Description optional):
- Pydantic: `default=None` makes field optional
- Validator: Normalizes empty strings to `None`
- SQLite: `TEXT` type allows NULL

**FR-003 Compliance** (Auto-incrementing IDs):
- SQLite: `AUTOINCREMENT` guarantees unique, incrementing IDs
- Pydantic: `id: int | None` allows model creation without ID (set by DB)

**FR-004 Compliance** (Persistence):
- SQLite: ACID transactions ensure durability
- File-based storage survives application restarts

**FR-006 Compliance** (Status indicators):
- Mapping handled in CLI presentation layer:
  - `completed=False` → `[ ]`
  - `completed=True` → `[x]`

### State Transitions

```
┌─────────────┐
│   Created   │
│ completed=0 │
└──────┬──────┘
       │
       │ toggle (FR-009)
       ▼
┌─────────────┐
│  Completed  │
│ completed=1 │
└──────┬──────┘
       │
       │ toggle (FR-009)
       │
       └──────► (back to Created)
```

**Valid Operations**:
- Create: New task always starts with `completed=False`
- Update: Can modify `title`, `description` (not `completed` - use toggle)
- Toggle: Flips `completed` between `True` and `False`
- Delete: Removes task entirely

### Business Rules

**BR-001: Title Uniqueness**
- NOT enforced in Phase I (allows duplicate titles)
- Rationale: Users may legitimately have multiple "Call Mom" tasks
- Future: Could add optional uniqueness constraint in Phase II settings

**BR-002: Deletion Permanence**
- Deletes are permanent (no soft delete / trash)
- Rationale: Phase I keeps architecture simple
- Future: Phase II could add "archived" status for soft delete

**BR-003: ID Immutability**
- Once assigned, task IDs never change
- Deleted IDs are not reused (AUTOINCREMENT guarantees this)
- Rationale: Prevents confusion if user references old ID

**BR-004: Timestamp Immutability**
- `created_at` is set once at creation and never modified
- Rationale: Preserves audit trail
- Future: Phase II could add `updated_at` field

### Migration Path (Phase II Preview)

**Expected Phase II Schema Additions**:
```sql
-- Phase II additions (NOT implemented in Phase I)
ALTER TABLE tasks ADD COLUMN priority TEXT CHECK(priority IN ('low', 'medium', 'high'));
ALTER TABLE tasks ADD COLUMN tags TEXT; -- JSON array of tags
ALTER TABLE tasks ADD COLUMN updated_at TEXT;
```

**PostgreSQL Migration** (Phase II):
```sql
-- PostgreSQL equivalent of Phase I schema
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL CHECK(length(trim(title)) > 0),
    description TEXT,
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT (NOW() AT TIME ZONE 'UTC')
);

CREATE INDEX idx_tasks_created_at ON tasks(created_at);
CREATE INDEX idx_tasks_completed ON tasks(completed);
```

**Migration Steps** (Phase II):
1. Export SQLite: `.dump` command
2. Transform SQL: Replace INTEGER with SERIAL, TEXT dates with TIMESTAMP
3. Import to PostgreSQL
4. Verify data integrity with row count and sample checks
5. Update connection string in `storage.py`

## Data Access Patterns

### Create (Add)
```python
# Input: title (required), description (optional)
task = Task(title="Buy groceries", description="Milk, eggs")
task_id = storage.create(task)  # Returns auto-generated ID
```

### Read (View)
```python
# List all tasks
tasks = storage.list_all()  # Returns List[Task]

# Get single task
task = storage.get_by_id(task_id)  # Returns Task or raises NotFoundError
```

### Update
```python
# Update title and/or description
storage.update(task_id, title="Buy organic groceries", description="Organic milk")
```

### Toggle
```python
# Toggle completion status
task = storage.get_by_id(task_id)
task.completed = not task.completed
storage.save(task)
```

### Delete
```python
# Permanent deletion
storage.delete(task_id)  # Raises NotFoundError if ID doesn't exist
```

## Error Handling

### Validation Errors

**Empty Title** (FR-001):
```python
try:
    Task(title="   ", description="Test")
except ValidationError as e:
    # "Title cannot be empty or whitespace only"
```

**Title Too Long**:
```python
try:
    Task(title="x" * 501)
except ValidationError as e:
    # "String should have at most 500 characters"
```

### Storage Errors

**Task Not Found** (FR-011):
```python
class TaskNotFoundError(Exception):
    """Raised when task ID doesn't exist."""
    def __init__(self, task_id: int):
        super().__init__(f"Task with ID {task_id} not found")
```

**Database Corruption** (Edge Case):
```python
class StorageError(Exception):
    """Raised when database cannot be accessed or is corrupted."""
```

## Testing Checklist

### Unit Tests (Models)
- [ ] Create task with valid title
- [ ] Reject empty/whitespace title
- [ ] Accept task with description
- [ ] Accept task without description
- [ ] Trim whitespace from title and description
- [ ] Default completed to False
- [ ] Default created_at to current time

### Unit Tests (Storage)
- [ ] Create task and verify auto-increment ID
- [ ] List all tasks returns correct count
- [ ] Get task by valid ID
- [ ] Get task by invalid ID raises TaskNotFoundError
- [ ] Update task title persists
- [ ] Update task description persists
- [ ] Toggle completed status persists
- [ ] Delete task removes from database
- [ ] Delete non-existent task raises TaskNotFoundError

### Integration Tests
- [ ] Create task, restart app, verify task still exists
- [ ] Create 1000 tasks, verify performance under 1 second (SC-008)
- [ ] Concurrent operations maintain data integrity (SC-007)

## Appendix: Example Data

### Sample Tasks (Seed Data for Testing)

```json
[
  {
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false,
    "created_at": "2025-12-27T10:00:00Z"
  },
  {
    "id": 2,
    "title": "Call dentist",
    "description": null,
    "completed": true,
    "created_at": "2025-12-27T11:30:00Z"
  },
  {
    "id": 3,
    "title": "Finish project report",
    "description": "Sections 3-5 need review",
    "completed": false,
    "created_at": "2025-12-27T14:20:00Z"
  }
]
```

### Edge Cases Dataset

```python
EDGE_CASES = [
    Task(title="A"),  # Minimal title (1 char)
    Task(title="x" * 500),  # Maximum title (500 chars)
    Task(title="Title", description="x" * 5000),  # Maximum description
    Task(title="🎉 Party time!"),  # Unicode emoji
    Task(title="日本語タスク", description="Japanese characters"),  # UTF-8
    Task(title="Title with\nnewlines"),  # Newline handling
    Task(title='Title with "quotes"'),  # Escaping
]
```
