#!/usr/bin/env python3
"""
Todo CLI - A simple command-line todo list application with interactive menu.

Usage:
    python -m src.main
"""

import sys
from pathlib import Path

import questionary
from rich.console import Console
from rich.table import Table
from rich import box

from .models.task import Task
from .services.task_service import TaskService
from .services.storage import TaskNotFoundError, StorageError


console = Console()


def display_success(message: str) -> None:
    """Display a success message using Rich console."""
    console.print(f"[green]*[/green] {message}")


def display_error(message: str, hint: str | None = None) -> None:
    """Display an error message using Rich console."""
    console.print(f"[red]Error:[/red] {message}")
    if hint:
        console.print(f"[yellow]Hint:[/yellow] {hint}")


def validate_task_id(id_str: str) -> int:
    """Validate and convert task ID string to integer."""
    try:
        task_id = int(id_str)
        if task_id < 1:
            raise ValueError(f"Task ID must be positive (got: {task_id})")
        return task_id
    except ValueError as e:
        raise ValueError(f"Invalid task ID: '{id_str}' (must be a positive integer)")


def add_task(service: TaskService) -> None:
    """Interactive add task flow."""
    title = questionary.text("Enter task title:").ask()
    if not title or not title.strip():
        display_error("Title cannot be empty")
        return

    description = questionary.text("Enter task description (optional):").ask()
    if description and not description.strip():
        description = None

    try:
        task = Task(title=title, description=description)
        task_id = service.create(task)
        display_success(f"Task added successfully!")
        console.print(f"  ID: {task_id}")
        console.print(f"  Title: {task.title}")
        console.print(f"  Description: {task.description or '(none)'}")
        console.print(f"  Status: [ ] Incomplete")
    except Exception as e:
        display_error(str(e))


def view_tasks(service: TaskService) -> None:
    """Interactive view tasks flow."""
    tasks = service.list_all()

    if not tasks:
        console.print("No tasks found. Add a task first!")
        return

    # Create a Rich table for displaying tasks
    table = Table(
        title="Tasks",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold"
    )
    table.add_column("ID", justify="right", style="dim")
    table.add_column("Status", justify="center", width=10)
    table.add_column("Title")
    table.add_column("Description")

    for task in tasks:
        status = "[✓]" if task.completed else "[ ]"
        style = "dim" if task.completed else ""
        table.add_row(
            str(task.id),
            status,
            task.title,
            task.description or "",
            style=style
        )

    console.print(table)

    # Summary
    completed_count = sum(1 for t in tasks if t.completed)
    pending_count = len(tasks) - completed_count
    console.print(f"\nTotal: {len(tasks)} tasks ({completed_count} completed, {pending_count} pending)")


def update_task(service: TaskService) -> None:
    """Interactive update task flow."""
    tasks = service.list_all()
    if not tasks:
        display_error("No tasks found. Add a task first!")
        return

    # Show tasks
    view_tasks(service)

    console.print("")
    task_id_str = questionary.text("Enter task ID to update:").ask()
    try:
        task_id = validate_task_id(task_id_str)
    except ValueError as e:
        display_error(str(e))
        return

    # Get current task
    try:
        task = service.get_by_id(task_id)
    except TaskNotFoundError as e:
        display_error(f"Task with ID {e.task_id} not found", hint="Use the ID from the list above")
        return

    # Show current values and ask what to update
    console.print(f"\nCurrent: {task.title}")
    if task.description:
        console.print(f"Description: {task.description}")

    new_title = questionary.text(f"New title (leave empty to keep '{task.title}'):").ask()
    if new_title and not new_title.strip():
        new_title = None

    new_description = questionary.text(f"New description (leave empty to keep '{task.description or '(none)'}'):").ask()
    if new_description and not new_description.strip():
        new_description = None

    clear_desc = questionary.confirm("Clear description?").ask()

    if clear_desc:
        new_description = None

    if not new_title and not new_description and not clear_desc:
        console.print("No changes made.")
        return

    try:
        task = service.update(task_id, title=new_title, description=new_description)
        status_emoji = "[✓]" if task.completed else "[ ]"
        status_text = "Complete" if task.completed else "Incomplete"
        display_success("Task updated successfully!")
        console.print(f"  ID: {task.id}")
        console.print(f"  Title: {task.title}")
        console.print(f"  Description: {task.description or '(none)'}")
        console.print(f"  Status: {status_emoji} {status_text}")
    except Exception as e:
        display_error(str(e))


def toggle_task(service: TaskService) -> None:
    """Interactive toggle task flow."""
    tasks = service.list_all()
    if not tasks:
        display_error("No tasks found. Add a task first!")
        return

    view_tasks(service)

    console.print("")
    task_id_str = questionary.text("Enter task ID to toggle:").ask()
    try:
        task_id = validate_task_id(task_id_str)
    except ValueError as e:
        display_error(str(e))
        return

    try:
        task = service.toggle(task_id)
        status_text = "Complete" if task.completed else "Incomplete"
        status_emoji = "[✓]" if task.completed else "[ ]"
        display_success(f"Task marked as {status_text.lower()}!")
        console.print(f"  ID: {task.id}")
        console.print(f"  Title: {task.title}")
        console.print(f"  Status: {status_emoji} {status_text}")
    except TaskNotFoundError as e:
        display_error(f"Task with ID {e.task_id} not found", hint="Use the ID from the list above")
    except Exception as e:
        display_error(str(e))


def delete_task(service: TaskService) -> None:
    """Interactive delete task flow."""
    tasks = service.list_all()
    if not tasks:
        display_error("No tasks found. Add a task first!")
        return

    view_tasks(service)

    console.print("")
    task_id_str = questionary.text("Enter task ID to delete:").ask()
    try:
        task_id = validate_task_id(task_id_str)
    except ValueError as e:
        display_error(str(e))
        return

    try:
        task = service.get_by_id(task_id)
    except TaskNotFoundError as e:
        display_error(f"Task with ID {e.task_id} not found", hint="Use the ID from the list above")
        return

    # Confirmation
    console.print(f"\nDelete task:")
    console.print(f"  ID: {task.id}")
    console.print(f"  Title: {task.title}")
    if task.description:
        console.print(f"  Description: {task.description}")

    confirm = questionary.confirm("This action cannot be undone. Continue?").ask()
    if not confirm:
        console.print("Deletion cancelled.")
        return

    try:
        service.delete(task_id)
        display_success("Task deleted successfully!")
        console.print(f"  ID: {task.id}")
        console.print(f"  Title: {task.title}")
    except Exception as e:
        display_error(str(e))


def main() -> int:
    """Main entry point with interactive menu."""
    console.print("[bold]====================================[/bold]")
    console.print("[bold]           Todo List App           [/bold]")
    console.print("[bold]====================================[/bold]")
    console.print("")

    # Initialize the task service
    db_path = Path("todos.db")
    service = TaskService(db_path=db_path)

    while True:
        console.print("")
        choice = questionary.select(
            "What would you like to do?",
            choices=[
                "Add a new task",
                "View all tasks",
                "Update a task",
                "Toggle task completion",
                "Delete a task",
                "Exit"
            ]
        ).ask()

        console.print("")

        if choice == "Add a new task":
            add_task(service)
        elif choice == "View all tasks":
            view_tasks(service)
        elif choice == "Update a task":
            update_task(service)
        elif choice == "Toggle task completion":
            toggle_task(service)
        elif choice == "Delete a task":
            delete_task(service)
        elif choice == "Exit":
            console.print("Goodbye!")
            break
        else:
            display_error("Invalid choice")

    return 0


if __name__ == "__main__":
    sys.exit(main())
