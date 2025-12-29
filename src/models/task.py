"""
Task Pydantic model for todo-cli.
"""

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
