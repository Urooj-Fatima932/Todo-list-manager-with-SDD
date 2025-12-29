"""
Task business logic and storage layer for todo-cli.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from ..models.task import Task
from .storage import StorageError, TaskNotFoundError


class TaskService:
    """Service for managing todo tasks with SQLite persistence."""

    DEFAULT_DB_PATH = Path("todos.db")

    def __init__(self, db_path: Optional[Path] = None):
        """Initialize the task service with a database path."""
        self.db_path = db_path or self.DEFAULT_DB_PATH
        self._ensure_schema()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            raise StorageError(f"Failed to connect to database: {e}")

    def _ensure_schema(self) -> None:
        """Create the tasks table if it doesn't exist."""
        conn = self._get_connection()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                    description TEXT,
                    completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0, 1)),
                    created_at TEXT NOT NULL DEFAULT (datetime('now', 'utc'))
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def create(self, task: Task) -> int:
        """Create a new task and return its ID."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "INSERT INTO tasks (title, description, completed, created_at) VALUES (?, ?, ?, ?)",
                (task.title, task.description, int(task.completed), task.created_at.isoformat())
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def list_all(self) -> List[Task]:
        """List all tasks."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id, title, description, completed, created_at FROM tasks ORDER BY id"
            )
            return [
                Task(
                    id=row["id"],
                    title=row["title"],
                    description=row["description"],
                    completed=bool(row["completed"]),
                    created_at=datetime.fromisoformat(row["created_at"])
                )
                for row in cursor.fetchall()
            ]
        finally:
            conn.close()

    def get_by_id(self, task_id: int) -> Task:
        """Get a task by ID."""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id, title, description, completed, created_at FROM tasks WHERE id = ?",
                (task_id,)
            )
            row = cursor.fetchone()
            if row is None:
                raise TaskNotFoundError(task_id)
            return Task(
                id=row["id"],
                title=row["title"],
                description=row["description"],
                completed=bool(row["completed"]),
                created_at=datetime.fromisoformat(row["created_at"])
            )
        finally:
            conn.close()

    def update(self, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Task:
        """Update a task's title and/or description."""
        conn = self._get_connection()
        try:
            # First check if task exists
            cursor = conn.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
            if cursor.fetchone() is None:
                raise TaskNotFoundError(task_id)

            # Build update query dynamically
            updates = []
            params = []
            if title is not None:
                updates.append("title = ?")
                params.append(title)
            if description is not None:
                updates.append("description = ?")
                params.append(description)

            if not updates:
                return self.get_by_id(task_id)

            params.append(task_id)
            conn.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()

            return self.get_by_id(task_id)
        finally:
            conn.close()

    def toggle(self, task_id: int) -> Task:
        """Toggle a task's completion status."""
        conn = self._get_connection()
        try:
            # First check if task exists
            cursor = conn.execute("SELECT completed FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()
            if row is None:
                raise TaskNotFoundError(task_id)

            new_status = not bool(row["completed"])
            conn.execute("UPDATE tasks SET completed = ? WHERE id = ?", (int(new_status), task_id))
            conn.commit()

            return self.get_by_id(task_id)
        finally:
            conn.close()

    def delete(self, task_id: int) -> None:
        """Delete a task by ID."""
        conn = self._get_connection()
        try:
            cursor = conn.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
            if cursor.fetchone() is None:
                raise TaskNotFoundError(task_id)

            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
        finally:
            conn.close()
