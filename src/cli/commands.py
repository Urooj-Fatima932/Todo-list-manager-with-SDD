"""
CLI command handlers for todo-cli using Rich and argparse.
"""

import argparse
import sys
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich import box

from ..models.task import Task
from ..services.task_service import TaskService
from ..services.storage import TaskNotFoundError, StorageError


console = Console()


def validate_task_id(id_str: str) -> int:
    """Validate and convert task ID string to integer."""
    try:
        task_id = int(id_str)
        if task_id < 1:
            raise ValueError(f"Task ID must be positive (got: {task_id})")
        return task_id
    except ValueError as e:
        raise ValueError(f"Invalid task ID: '{id_str}' (must be a positive integer)")


def display_error(message: str, hint: Optional[str] = None) -> None:
    """Display an error message using Rich console."""
    console.print(f"[red]Error:[/red] {message}")
    if hint:
        console.print(f"[yellow]Hint:[/yellow] {hint}")


def display_success(message: str) -> None:
    """Display a success message using Rich console."""
    console.print(f"[green]*[/green] {message}")


def cmd_add(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the add command."""
    try:
        # Create task from arguments
        task = Task(title=args.title, description=args.description)
        task_id = service.create(task)

        # Display success with task details
        console.print("[green]*[/green] Task added successfully")
        console.print(f"  ID: {task_id}")
        console.print(f"  Title: {task.title}")
        console.print(f"  Description: {task.description or '(none)'}")
        console.print(f"  Status: [ ] Incomplete")

        return 0
    except Exception as e:
        display_error(str(e))
        return 1


def cmd_list(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the list command."""
    try:
        tasks = service.list_all()

        if not tasks:
            console.print("No tasks found. Add a task with: todo add \"<title>\"")
            return 0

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

        # Summary
        completed_count = sum(1 for t in tasks if t.completed)
        pending_count = len(tasks) - completed_count
        console.print(f"\nTotal: {len(tasks)} tasks ({completed_count} completed, {pending_count} pending)")

        return 0
    except Exception as e:
        display_error(str(e))
        return 2


def cmd_update(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the update command."""
    try:
        task_id = validate_task_id(args.id)

        # Check that at least one field is specified
        if args.title is None and args.description is None and not args.clear_description:
            display_error("Specify at least one field to update (--title or --description)")
            return 1

        # Normalize description
        description = args.description
        if args.clear_description:
            description = None

        task = service.update(task_id, title=args.title, description=description)

        console.print("[green]*[/green] Task updated successfully")
        console.print(f"  ID: {task.id}")
        console.print(f"  Title: {task.title}")
        console.print(f"  Description: {task.description or '(none)'}")
        console.print(f"  Status: [{'x' if task.completed else ' '}] {'Complete' if task.completed else 'Incomplete'}")

        return 0
    except TaskNotFoundError as e:
        display_error(f"Task with ID {e.task_id} not found", hint="Use 'todo list' to see all task IDs")
        return 1
    except ValueError as e:
        display_error(str(e))
        return 1
    except Exception as e:
        display_error(str(e))
        return 2


def cmd_toggle(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the toggle command."""
    try:
        task_id = validate_task_id(args.id)
        task = service.toggle(task_id)

        status_text = "Complete" if task.completed else "Incomplete"
        status_indicator = "[x]" if task.completed else "[ ]"

        console.print(f"[green]*[/green] Task marked as {status_text.lower()}")
        console.print(f"  ID: {task.id}")
        console.print(f"  Title: {task.title}")
        console.print(f"  Status: {status_indicator} {status_text}")

        return 0
    except TaskNotFoundError as e:
        display_error(f"Task with ID {e.task_id} not found", hint="Use 'todo list' to see all task IDs")
        return 1
    except ValueError as e:
        display_error(str(e))
        return 1
    except Exception as e:
        display_error(str(e))
        return 2


def cmd_delete(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the delete command."""
    try:
        task_id = validate_task_id(args.id)

        # Get task for confirmation
        task = service.get_by_id(task_id)

        if not args.force:
            # Show confirmation prompt
            console.print("Delete task?")
            console.print(f"  ID: {task.id}")
            console.print(f"  Title: {task.title}")
            if task.description:
                console.print(f"  Description: {task.description}")
            console.print("")
            console.print("This action cannot be undone. Continue? [y/N]: ", end="")
            response = input().strip().lower()
            if response != 'y':
                console.print("Deletion cancelled")
                return 0

        service.delete(task_id)

        console.print("[green]*[/green] Task deleted successfully")
        console.print(f"  ID: {task.id}")
        console.print(f"  Title: {task.title}")

        return 0
    except TaskNotFoundError as e:
        display_error(f"Task with ID {e.task_id} not found", hint="Use 'todo list' to see all task IDs")
        return 1
    except ValueError as e:
        display_error(str(e))
        return 1
    except Exception as e:
        display_error(str(e))
        return 2


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the todo CLI."""
    parser = argparse.ArgumentParser(
        prog="todo",
        description="A simple command-line todo list application",
        add_help=False
    )

    # Global options
    parser.add_argument(
        "-h", "--help",
        action="help",
        help="Show this help message"
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )

    # Subcommands
    subparsers = parser.add_subparsers(
        title="commands",
        dest="command",
        metavar="COMMAND"
    )

    # Add command
    add_parser = subparsers.add_parser(
        "add",
        help="Create a new task",
        add_help=False
    )
    add_parser.add_argument(
        "title",
        help="Task title (1-500 characters)"
    )
    add_parser.add_argument(
        "-d", "--description",
        help="Optional task description (max 5000 characters)"
    )

    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="Display all tasks",
        add_help=False
    )

    # Update command
    update_parser = subparsers.add_parser(
        "update",
        help="Modify an existing task",
        add_help=False
    )
    update_parser.add_argument(
        "id",
        help="Task ID to update"
    )
    update_parser.add_argument(
        "-t", "--title",
        help="New task title (1-500 characters)"
    )
    update_parser.add_argument(
        "-d", "--description",
        help="New task description (max 5000 characters)"
    )
    update_parser.add_argument(
        "--clear-description",
        action="store_true",
        help="Remove the task description"
    )

    # Toggle command
    toggle_parser = subparsers.add_parser(
        "toggle",
        help="Mark task as complete or incomplete",
        add_help=False
    )
    toggle_parser.add_argument(
        "id",
        help="Task ID to toggle"
    )

    # Delete command
    delete_parser = subparsers.add_parser(
        "delete",
        help="Remove a task",
        add_help=False
    )
    delete_parser.add_argument(
        "id",
        help="Task ID to delete"
    )
    delete_parser.add_argument(
        "-f", "--force",
        action="store_true",
        help="Skip confirmation prompt"
    )

    return parser
