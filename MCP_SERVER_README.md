# SpecifyPlus MCP Server

An MCP (Model Context Protocol) server that exposes SpecifyPlus commands as prompts, making Spec-Driven Development workflows available to any MCP-compatible AI agent.

## Overview

This MCP server bridges SpecifyPlus commands with the Model Context Protocol, enabling:
- **Universal Access**: Use SpecifyPlus commands from any MCP-compatible agent (Claude Code, Claude Desktop, custom clients)
- **Prompt-Based Interface**: Commands are exposed as prompts with argument substitution
- **Dynamic Loading**: Automatically discovers and loads all commands from `.claude/commands/`
- **Seamless Integration**: Works with existing SpecifyPlus workflows and project structure

## Features

### Available Commands

The server dynamically exposes all commands from `.claude/commands/`:

| Command | Description |
|---------|-------------|
| `sp.specify` | Create feature specifications from natural language |
| `sp.plan` | Generate implementation plans from specifications |
| `sp.tasks` | Break down plans into actionable tasks |
| `sp.implement` | Execute implementation based on tasks |
| `sp.adr` | Create Architecture Decision Records |
| `sp.clarify` | Clarify ambiguous requirements |
| `sp.checklist` | Generate custom checklists |
| `sp.analyze` | Analyze cross-artifact consistency |
| `sp.constitution` | Create or update project constitution |
| `sp.phr` | Create Prompt History Records |
| `sp.git.commit_pr` | Execute git workflows |
| `sp.reverse-engineer` | Reverse engineer codebase |
| `sp.taskstoissues` | Convert tasks to GitHub issues |

### Special Prompts

- `list_commands`: View all available commands with descriptions
- `help`: Get comprehensive help for using the MCP server

## Installation

### Prerequisites

- Python 3.11 or higher
- MCP Python SDK
- PyYAML
- Pydantic

### Install Dependencies

```bash
pip install mcp pyyaml pydantic
```

Or add to your `pyproject.toml`:

```toml
dependencies = [
    "mcp>=1.0.0",
    "pyyaml>=6.0",
    "pydantic>=2.0"
]
```

## Configuration

### For Claude Code (CLI)

Add to your Claude Code configuration:

```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["specifyplus_mcp.py"],
      "cwd": "/path/to/your/project"
    }
  }
}
```

### For Claude Desktop

Edit your Claude Desktop configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["C:\\path\\to\\project\\specifyplus_mcp.py"],
      "cwd": "C:\\path\\to\\project"
    }
  }
}
```

### For Custom MCP Clients

Use the stdio transport to connect:

```python
from mcp.client import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="python",
    args=["specifyplus_mcp.py"],
    cwd="/path/to/project"
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize connection
        await session.initialize()

        # List available prompts
        prompts = await session.list_prompts()

        # Use a prompt with arguments
        result = await session.get_prompt("sp.specify", arguments={"arguments": "Add user authentication"})
```

## Usage

### Basic Usage

Once configured, the commands are available as prompts in your MCP client:

1. **List Available Commands**:
   ```
   Use prompt: list_commands
   ```

2. **Get Help**:
   ```
   Use prompt: help
   ```

3. **Use a Command**:
   ```
   Use prompt: sp.specify
   Arguments: "Create a user authentication feature with OAuth2 support"
   ```

### Workflow Example

```
1. Specify the feature:
   Prompt: sp.specify
   Args: "Add dark mode toggle to application settings"

2. Generate implementation plan:
   Prompt: sp.plan
   Args: "I'm building with React and Tailwind CSS"

3. Break down into tasks:
   Prompt: sp.tasks
   Args: ""

4. Execute implementation:
   Prompt: sp.implement
   Args: ""

5. Document decisions:
   Prompt: sp.adr
   Args: "CSS-in-JS vs Tailwind for theming"
```

## Architecture

### Server Structure

```
specifyplus_mcp.py          # Main MCP server
├── CommandMetadata         # Pydantic model for command frontmatter
├── parse_command_file()    # Parses .md files with YAML frontmatter
├── substitute_arguments()  # Replaces $ARGUMENTS placeholder
├── load_all_commands()     # Dynamically discovers commands
└── Dynamic prompt handlers # One per command file
```

### How It Works

1. **Startup**: Server scans `.claude/commands/` directory
2. **Loading**: Each `.md` file is parsed for frontmatter and content
3. **Registration**: Prompts are dynamically registered with FastMCP
4. **Runtime**: When a prompt is invoked:
   - User arguments replace `$ARGUMENTS` placeholder
   - Full command template is returned to the agent
   - Agent follows the command instructions

### Command File Format

Commands are Markdown files with YAML frontmatter:

```markdown
---
description: Brief description of the command
handoffs:
  - label: Next Step
    agent: next.command
---

## User Input

```text
$ARGUMENTS
```

[Command instructions and workflow...]
```

## Development

### Adding New Commands

1. Create a new `.md` file in `.claude/commands/`
2. Add YAML frontmatter with `description` field
3. Include `$ARGUMENTS` placeholder where user input should go
4. Restart the MCP server

The new command will be automatically discovered and exposed.

### Testing

```bash
# Test server startup
python specifyplus_mcp.py --help

# Verify commands are loaded
python -c "from specifyplus_mcp import AVAILABLE_COMMANDS; print(len(AVAILABLE_COMMANDS), 'commands loaded')"

# Validate command file parsing
python -c "from specifyplus_mcp import parse_command_file; from pathlib import Path; print(parse_command_file(Path('.claude/commands/sp.specify.md')))"
```

### Troubleshooting

**Problem**: Commands not loading
- **Solution**: Check that `.claude/commands/` directory exists
- **Solution**: Verify command files have valid YAML frontmatter
- **Solution**: Check file permissions

**Problem**: Server not connecting
- **Solution**: Verify Python path in configuration
- **Solution**: Check working directory (`cwd`) is correct
- **Solution**: Ensure dependencies are installed

**Problem**: Arguments not substituting
- **Solution**: Verify command file includes `$ARGUMENTS` placeholder
- **Solution**: Check argument format in client

## Security Considerations

### Input Validation

- Command files are loaded from a trusted directory (`.claude/commands/`)
- User arguments are substituted as-is (sanitization is client responsibility)
- No arbitrary code execution from user input

### Access Control

- Server runs with the permissions of the invoking user
- File system access limited to project directory
- No network operations performed by the server itself

### Best Practices

1. **Project Isolation**: Run one MCP server instance per project
2. **Directory Permissions**: Restrict write access to `.claude/commands/`
3. **Argument Validation**: Commands should validate their own arguments
4. **Audit Trail**: Use `sp.phr` to record all command invocations

## Compatibility

### Supported MCP Clients

- ✅ Claude Code (CLI)
- ✅ Claude Desktop
- ✅ Custom MCP clients using Python SDK
- ✅ Any client supporting stdio transport

### Supported Python Versions

- Python 3.11+
- Python 3.12+ (recommended)

### Operating Systems

- ✅ Windows
- ✅ macOS
- ✅ Linux

## Roadmap

### Planned Features

- [ ] HTTP transport support for remote access
- [ ] Command completion suggestions
- [ ] Command validation and testing
- [ ] Real-time command reloading (no restart needed)
- [ ] Command dependency graph visualization
- [ ] Multi-language command support (beyond Markdown)

### Future Enhancements

- **Resources**: Expose specs and artifacts as MCP resources
- **Tools**: Add complementary tools for file operations
- **Streaming**: Support streaming responses for long operations
- **Caching**: Cache parsed command files for faster startup

## Contributing

To contribute to the SpecifyPlus MCP Server:

1. Follow MCP best practices (see [MCP Documentation](https://modelcontextprotocol.io/))
2. Maintain compatibility with existing command formats
3. Add tests for new features
4. Update documentation

## License

This MCP server is part of the SpecifyPlus project. See project license for details.

## Resources

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [SpecifyPlus Documentation](./CLAUDE.md)
- [Spec-Driven Development](./README.md)

## Support

For issues or questions:
- Check command documentation in `.claude/commands/`
- Review CLAUDE.md for development guidelines
- Consult `.specify/memory/constitution.md` for project principles
