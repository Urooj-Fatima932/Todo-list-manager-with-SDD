# Feature Specification: SpecifyPlus MCP Server

**Feature Branch**: `1-mcp-server-prompts`
**Created**: 2025-12-27
**Status**: Draft
**Input**: User description: "We have specifyplus commands on @.claude/commands/** Each command takes user input and updates its prompt variable before sending it to the agent. Now you will use your mcp builder skill and create an mcp server where these commands are available as prompts. Goal: Now we can run this MCP server and connect with any agent and CLAUDE.md"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Basic Command Access (Priority: P1)

As an AI agent user, I want to access SpecifyPlus commands through MCP prompts so that I can use Spec-Driven Development workflows from any MCP-compatible client (Claude Code, Claude Desktop, or custom tools).

**Why this priority**: Core value proposition - without this, there's no MCP integration at all. This enables the fundamental use case of making commands available through MCP.

**Independent Test**: Can be fully tested by connecting an MCP client, listing available prompts, and invoking a simple command (e.g., `help` or `list_commands`). Delivers immediate value by exposing command catalog.

**Acceptance Scenarios**:

1. **Given** an MCP client is configured to connect to the SpecifyPlus MCP server, **When** the client requests available prompts, **Then** all commands from `.claude/commands/` directory are listed with their descriptions
2. **Given** an MCP client has connected, **When** a user invokes the `list_commands` prompt, **Then** a formatted list of all available commands with descriptions is returned
3. **Given** an MCP client has connected, **When** a user invokes the `help` prompt, **Then** comprehensive help documentation about using the server is returned

---

### User Story 2 - Command Execution with Arguments (Priority: P2)

As an AI agent user, I want to execute SpecifyPlus commands with custom arguments so that I can specify what feature to build, plan, or implement.

**Why this priority**: Builds on P1 by adding argument substitution - the main mechanism for making commands useful. Without this, commands are static templates.

**Independent Test**: Can be tested by invoking any command prompt (e.g., `sp.specify`) with arguments and verifying the prompt template has `$ARGUMENTS` properly substituted.

**Acceptance Scenarios**:

1. **Given** a user invokes `sp.specify` with arguments "Add user authentication", **When** the prompt is processed, **Then** the `$ARGUMENTS` placeholder is replaced with "Add user authentication" in the returned prompt template
2. **Given** a user invokes `sp.plan` with arguments "Building with React and TypeScript", **When** the prompt is processed, **Then** the full plan template is returned with arguments substituted correctly
3. **Given** a user invokes a command without arguments, **When** the prompt is processed, **Then** `$ARGUMENTS` is replaced with an empty string and the command still executes successfully

---

### User Story 3 - Multi-Client Compatibility (Priority: P3)

As a developer, I want the MCP server to work with Claude Code, Claude Desktop, and custom MCP clients so that teams can choose their preferred development environment.

**Why this priority**: Expands usability beyond single client. Nice-to-have for flexibility but P1/P2 already deliver core value.

**Independent Test**: Can be tested by connecting multiple different MCP clients (Claude Code CLI, Claude Desktop app, and a custom Python client) and verifying all can discover and invoke prompts.

**Acceptance Scenarios**:

1. **Given** Claude Code CLI is configured with the MCP server, **When** commands are invoked, **Then** they work correctly and return formatted prompts
2. **Given** Claude Desktop is configured with the MCP server, **When** prompts are accessed through the UI, **Then** all commands are available and functional
3. **Given** a custom MCP client connects via stdio transport, **When** it lists prompts and invokes commands, **Then** the protocol handshake and operations complete successfully

---

### User Story 4 - Dynamic Command Discovery (Priority: P4)

As a SpecifyPlus maintainer, I want the MCP server to automatically discover new commands without code changes so that adding new workflows is as simple as creating a new `.md` file.

**Why this priority**: Developer experience enhancement that makes the system more maintainable. Lower priority because it's a nice-to-have convenience feature.

**Independent Test**: Can be tested by adding a new command file to `.claude/commands/`, restarting the server, and verifying it appears in the prompt list.

**Acceptance Scenarios**:

1. **Given** a new command file `sp.newfeature.md` is added to `.claude/commands/`, **When** the MCP server starts, **Then** the new command is automatically discovered and registered as a prompt
2. **Given** a command file has invalid YAML frontmatter, **When** the server loads commands, **Then** it logs a warning and continues loading other commands (graceful degradation)
3. **Given** the `.claude/commands/` directory contains 13 valid command files, **When** the server starts, **Then** exactly 13 command prompts are registered plus built-in prompts (help, list_commands)

---

### Edge Cases

- What happens when a command file is missing the `$ARGUMENTS` placeholder? (System should still return the prompt as-is, arguments are simply not needed for that command)
- How does the system handle very large prompt templates exceeding CHARACTER_LIMIT (50,000 chars)? (System truncates gracefully with a clear message indicating where full content is located)
- What if `.claude/commands/` directory doesn't exist? (Server starts successfully but reports 0 commands loaded, returns helpful message from list_commands prompt)
- How does the server handle malformed YAML frontmatter in command files? (Logs warning to stderr, skips that command, continues loading others)
- What happens if a user provides extremely long arguments (>10,000 characters)? (Arguments are substituted as-is, but resulting prompt may be truncated if it exceeds CHARACTER_LIMIT)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST read all `.md` files from `.claude/commands/` directory at startup
- **FR-002**: System MUST parse YAML frontmatter from each command file to extract metadata (description, handoffs)
- **FR-003**: System MUST expose each command as an MCP prompt with the command filename as the prompt name (e.g., `sp.specify`)
- **FR-004**: System MUST substitute user-provided arguments for the `$ARGUMENTS` placeholder in prompt content
- **FR-005**: System MUST provide a `list_commands` prompt that returns all available commands with descriptions
- **FR-006**: System MUST provide a `help` prompt that returns comprehensive usage documentation
- **FR-007**: System MUST handle missing or invalid command files gracefully by logging warnings and continuing
- **FR-008**: System MUST truncate prompts exceeding CHARACTER_LIMIT (50,000 characters) with clear truncation messages
- **FR-009**: System MUST support stdio transport for MCP communication (required for Claude Code and Claude Desktop)
- **FR-010**: System MUST use FastMCP framework for prompt registration and management
- **FR-011**: System MUST validate YAML frontmatter using Pydantic models with proper error handling

### Key Entities

- **Command**: Represents a SpecifyPlus workflow command with metadata (name, description, handoffs) and prompt content template
- **CommandMetadata**: Pydantic model containing parsed YAML frontmatter (description string, optional handoffs list)
- **Prompt**: MCP protocol entity representing an invocable prompt with a name, description, and argument handling logic

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can discover all 13 SpecifyPlus commands from any MCP client in under 5 seconds
- **SC-002**: Command prompts with arguments are processed and returned in under 2 seconds for prompts under 10,000 characters
- **SC-003**: System successfully loads and exposes commands with 95%+ reliability (allowing for occasional invalid command files)
- **SC-004**: Users can successfully connect from Claude Code, Claude Desktop, and custom MCP clients without modifications to the server
- **SC-005**: Adding a new command requires zero code changes - only creating a new `.md` file in the commands directory
- **SC-006**: System handles malformed command files without crashing (graceful degradation)

## Assumptions *(mandatory)*

1. **Command File Format**: All command files follow the format: YAML frontmatter between `---` delimiters followed by Markdown content with optional `$ARGUMENTS` placeholder
2. **Directory Structure**: The `.claude/commands/` directory exists relative to the server's working directory (project root)
3. **Python Environment**: Python 3.11+ is available with required dependencies (mcp, pyyaml, pydantic)
4. **MCP Protocol**: Clients support MCP protocol version compatible with FastMCP (stdio transport minimum)
5. **Single Instance**: One MCP server instance per project directory (no shared state across projects)
6. **Read-Only Commands**: All prompts are read-only - they return templates but do not execute actions or modify files
7. **Stdio Transport**: Primary transport mechanism is stdio (standard input/output), suitable for subprocess-based clients

## Out of Scope *(mandatory)*

- **Command Execution**: Server does not execute commands or modify files - it only returns prompt templates for agents to follow
- **State Management**: No persistent state or caching between server restarts
- **Authentication**: No user authentication or authorization (relies on filesystem permissions)
- **HTTP Transport**: No web server or HTTP endpoints (stdio only for this release)
- **Real-time Updates**: Server does not watch for command file changes - requires restart to pick up new commands
- **Command Validation**: Server does not validate command instructions or workflow logic - only parses frontmatter
- **Multi-language Support**: Commands are English Markdown only (no i18n)
- **Resource Endpoints**: No MCP resources exposed (only prompts)
- **Tool Endpoints**: No MCP tools exposed (only prompts)

## Dependencies *(mandatory)*

### External Dependencies

- **mcp**: Model Context Protocol Python SDK (>= 1.0.0) for server implementation
- **pyyaml**: YAML parser (>= 6.0) for parsing command frontmatter
- **pydantic**: Data validation library (>= 2.0) for validating command metadata

### System Dependencies

- **Python**: Version 3.11 or higher (for typing features and performance)
- **Filesystem**: Read access to `.claude/commands/` directory

### Internal Dependencies

- **.claude/commands/**: Directory containing command definition files
- **Command Files**: At least one valid `.md` file with proper frontmatter for the server to be useful

## Non-Functional Requirements *(optional)*

### Performance

- **Startup Time**: Server must start and load all commands in under 3 seconds
- **Response Time**: Prompt requests must be processed in under 500ms for typical prompts
- **Memory Usage**: Server should use less than 100MB of RAM with all 13 commands loaded

### Reliability

- **Error Handling**: Graceful degradation when encountering invalid command files
- **Logging**: Clear error messages to stderr (not stdout, to avoid interfering with MCP protocol)
- **Validation**: Input validation using Pydantic to catch malformed frontmatter early

### Maintainability

- **Code Organization**: Single Python file for simplicity (under 500 lines)
- **Documentation**: Comprehensive README with configuration examples for multiple clients
- **Type Safety**: Full type hints throughout codebase

### Compatibility

- **Operating Systems**: Windows, macOS, and Linux
- **MCP Clients**: Claude Code (CLI), Claude Desktop (app), custom Python/TypeScript clients
- **Python Versions**: 3.11, 3.12, 3.13

## Security Considerations *(optional)*

### Input Validation

- User arguments are substituted as-is into prompts (no execution, so injection risks are minimal)
- Pydantic validation prevents malformed YAML from causing crashes
- File paths are not accepted as user input (only reading from fixed `.claude/commands/` directory)

### Access Control

- Server runs with the permissions of the invoking user
- File system access limited to project directory
- No network operations performed by the server

### Data Privacy

- No user data is stored or transmitted outside the local process
- Arguments are ephemeral (exist only during request handling)
- No logging of sensitive information

### Best Practices

- Restrict write permissions to `.claude/commands/` directory (only authorized users should add commands)
- Run one MCP server instance per project (avoid shared state)
- Use virtual environments to isolate dependencies
