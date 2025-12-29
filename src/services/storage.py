"""
Storage exceptions and SQLite storage layer for todo-cli.
"""


class StorageError(Exception):
    """Raised when database cannot be accessed or is corrupted."""
    pass


class TaskNotFoundError(Exception):
    """Raised when task ID doesn't exist."""
    def __init__(self, task_id: int):
        super().__init__(f"Task with ID {task_id} not found")
        self.task_id = task_id
