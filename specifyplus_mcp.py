#!/usr/bin/env python3
"""
SpecifyPlus MCP Server

This MCP server exposes SpecifyPlus commands as prompts, making them available
to any MCP-compatible agent through the Model Context Protocol.

The server reads command files from .claude/commands/ directory and dynamically
creates prompt resources for each command, supporting argument substitution.
"""

import os
import re
from pathlib import Path
from typing import Optional, List, Dict, Any
import yaml
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict

# Initialize the MCP server
mcp = FastMCP("specifyplus_mcp")

# Constants
COMMANDS_DIR = Path(".claude/commands")
CHARACTER_LIMIT = 50000  # Maximum prompt size in characters


class CommandMetadata(BaseModel):
    """Metadata extracted from command file frontmatter."""
    model_config = ConfigDict(extra='allow')

    description: str = Field(..., description="Command description")
    handoffs: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Available handoffs to other commands"
    )


def parse_command_file(file_path: Path) -> tuple[CommandMetadata, str]:
    """
    Parse a command file to extract frontmatter and content.

    Args:
        file_path: Path to the command file

    Returns:
        Tuple of (metadata, prompt_content)

    Raises:
        ValueError: If file format is invalid
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check for frontmatter
    if not content.startswith('---'):
        raise ValueError(f"Command file {file_path.name} missing frontmatter")

    # Split frontmatter and content
    parts = content.split('---', 2)
    if len(parts) < 3:
        raise ValueError(f"Invalid frontmatter format in {file_path.name}")

    # Parse frontmatter YAML
    try:
        frontmatter = yaml.safe_load(parts[1])
        metadata = CommandMetadata(**frontmatter)
    except Exception as e:
        raise ValueError(f"Failed to parse frontmatter in {file_path.name}: {e}")

    # Extract prompt content (everything after frontmatter)
    prompt_content = parts[2].strip()

    return metadata, prompt_content


def substitute_arguments(prompt_content: str, arguments: str) -> str:
    """
    Substitute $ARGUMENTS placeholder in prompt content.

    Args:
        prompt_content: The prompt template with $ARGUMENTS placeholder
        arguments: User-provided arguments to substitute

    Returns:
        Prompt content with arguments substituted
    """
    # Replace $ARGUMENTS with actual arguments
    result = prompt_content.replace('$ARGUMENTS', arguments)
    return result


def load_all_commands() -> Dict[str, tuple[CommandMetadata, str]]:
    """
    Load all command files from the commands directory.

    Returns:
        Dictionary mapping command names to (metadata, content) tuples
    """
    commands = {}

    if not COMMANDS_DIR.exists():
        return commands

    for file_path in COMMANDS_DIR.glob("*.md"):
        # Extract command name from filename (e.g., "sp.specify.md" -> "sp.specify")
        command_name = file_path.stem

        try:
            metadata, content = parse_command_file(file_path)
            commands[command_name] = (metadata, content)
        except Exception as e:
            # Log error but continue loading other commands
            print(f"Warning: Failed to load command {file_path.name}: {e}", flush=True)

    return commands


def truncate_if_needed(content: str, command_name: str) -> str:
    """
    Truncate content if it exceeds CHARACTER_LIMIT.

    Args:
        content: Content to check and potentially truncate
        command_name: Name of the command (for error message)

    Returns:
        Original or truncated content
    """
    if len(content) <= CHARACTER_LIMIT:
        return content

    truncation_message = f"""

[TRUNCATED: This prompt exceeded the {CHARACTER_LIMIT} character limit and was truncated.
 Full content available in: {COMMANDS_DIR}/{command_name}.md]
"""

    # Truncate and add message
    truncated = content[:CHARACTER_LIMIT - len(truncation_message)]
    return truncated + truncation_message


# Load all commands at startup
AVAILABLE_COMMANDS = load_all_commands()

# Dynamically register prompts for each command
for command_name, (metadata, content) in AVAILABLE_COMMANDS.items():
    # Create a closure to capture the command-specific data
    def create_prompt_handler(cmd_name: str, cmd_metadata: CommandMetadata, cmd_content: str):
        @mcp.prompt(name=cmd_name, description=cmd_metadata.description)
        def prompt_handler(arguments: str = "") -> str:
            """
            Dynamic prompt handler for SpecifyPlus commands.

            Args:
                arguments: User-provided arguments to substitute in the command

            Returns:
                Formatted prompt with arguments substituted
            """
            # Substitute arguments in the prompt content
            result = substitute_arguments(cmd_content, arguments)

            # Check if truncation is needed
            result = truncate_if_needed(result, cmd_name)

            return result

        return prompt_handler

    # Register the prompt
    create_prompt_handler(command_name, metadata, content)


@mcp.prompt(name="list_commands", description="List all available SpecifyPlus commands with descriptions")
def list_commands() -> str:
    """
    List all available SpecifyPlus commands.

    Returns:
        Formatted list of commands with their descriptions
    """
    if not AVAILABLE_COMMANDS:
        return "No SpecifyPlus commands found. Ensure .claude/commands/ directory exists with command files."

    lines = ["# Available SpecifyPlus Commands\n"]

    for cmd_name, (metadata, _) in sorted(AVAILABLE_COMMANDS.items()):
        lines.append(f"## {cmd_name}")
        lines.append(f"{metadata.description}\n")

        if metadata.handoffs:
            lines.append("**Handoffs:**")
            for handoff in metadata.handoffs:
                label = handoff.get('label', 'Unknown')
                agent = handoff.get('agent', 'Unknown')
                lines.append(f"- {label} (→ {agent})")
            lines.append("")

    return "\n".join(lines)


@mcp.prompt(
    name="help",
    description="Get help using the SpecifyPlus MCP server and understanding SpecifyPlus workflows"
)
def help_prompt() -> str:
    """
    Provide comprehensive help for using SpecifyPlus MCP server.

    Returns:
        Help documentation
    """
    return """# SpecifyPlus MCP Server Help

## Overview

The SpecifyPlus MCP Server exposes SpecifyPlus commands as prompts through the Model Context Protocol (MCP).
Each command is a workflow template that guides agents through specific development tasks following the
Spec-Driven Development (SDD) methodology.

## Available Commands

Use the `list_commands` prompt to see all available commands with descriptions.

## How to Use Commands

Each SpecifyPlus command is exposed as a prompt that accepts arguments:

1. **sp.specify**: Create feature specifications from natural language descriptions
2. **sp.plan**: Generate implementation plans from specifications
3. **sp.tasks**: Break down plans into actionable tasks
4. **sp.implement**: Execute implementation based on tasks
5. **sp.adr**: Create Architecture Decision Records
6. **sp.clarify**: Clarify ambiguous requirements in specifications
7. **sp.checklist**: Generate custom checklists
8. **sp.analyze**: Analyze cross-artifact consistency
9. **sp.constitution**: Create or update project constitution
10. **sp.phr**: Create Prompt History Records
11. **sp.git.commit_pr**: Execute git workflows (commit and PR)
12. **sp.reverse-engineer**: Reverse engineer codebase into SDD artifacts
13. **sp.taskstoissues**: Convert tasks into GitHub issues

## Workflow

The typical SDD workflow is:

1. **Specify** (`sp.specify`): Define what needs to be built
2. **Plan** (`sp.plan`): Design how to build it
3. **Tasks** (`sp.tasks`): Break down into implementation tasks
4. **Implement** (`sp.implement`): Execute the tasks
5. **Document** (`sp.adr`): Record architectural decisions

## Arguments

Most commands accept a feature description or additional context as arguments.
The arguments are substituted into the command template at the $ARGUMENTS placeholder.

## Integration

This MCP server can be connected to any MCP-compatible agent:
- Claude Code (CLI)
- Claude Desktop
- Custom MCP clients

## Configuration

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["path/to/specifyplus_mcp.py"],
      "cwd": "your-project-directory"
    }
  }
}
```

## More Information

- SpecifyPlus commands are defined in: `.claude/commands/`
- Each command includes detailed instructions and workflows
- Commands automatically create artifacts in `specs/`, `history/`, etc.

## Support

For issues or questions about SpecifyPlus:
- Check command documentation in `.claude/commands/`
- Review CLAUDE.md for development guidelines
- Consult the constitution in `.specify/memory/constitution.md`
"""


if __name__ == "__main__":
    # Report available commands
    print(f"SpecifyPlus MCP Server starting...", flush=True)
    print(f"Commands directory: {COMMANDS_DIR.absolute()}", flush=True)
    print(f"Loaded {len(AVAILABLE_COMMANDS)} commands:", flush=True)
    for cmd_name in sorted(AVAILABLE_COMMANDS.keys()):
        print(f"  - {cmd_name}", flush=True)
    print("", flush=True)

    # Run the MCP server
    mcp.run()
