"""
Pytest configuration and fixtures for todo-cli tests.
"""

import pytest
import sqlite3
import tempfile
from pathlib import Path


@pytest.fixture
def temp_db():
    """Create a temporary SQLite database for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        db_path = Path(tmp_dir) / "test_todos.db"
        conn = sqlite3.connect(db_path)
        # Initialize the schema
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
        yield db_path
        conn.close()


@pytest.fixture
def populated_db(temp_db):
    """Create a database with some sample tasks."""
    conn = sqlite3.connect(temp_db)
    conn.execute("INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
                 ("Buy groceries", "Milk, eggs, bread", 0))
    conn.execute("INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
                 ("Call dentist", None, 1))
    conn.execute("INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
                 ("Finish project", "Sections 3-5 review", 0))
    conn.commit()
    yield temp_db
    conn.close()


@pytest.fixture
def console():
    """Create a Rich Console for testing."""
    from rich.console import Console
    return Console()
