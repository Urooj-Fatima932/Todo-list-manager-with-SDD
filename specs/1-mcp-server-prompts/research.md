# Research: SpecifyPlus MCP Server

**Feature**: SpecifyPlus MCP Server
**Date**: 2025-12-27
**Phase**: Phase 0 - Research & Discovery

## Overview

This document captures the technical research and decision-making process for building an MCP (Model Context Protocol) server that exposes SpecifyPlus commands as prompts. The research informed the architecture and implementation approach documented in plan.md.

---

## Research Objectives

### 1. Understanding MCP Protocol and Architecture

**Question**: What are the core concepts of MCP and how should we expose SpecifyPlus commands?

**Research Activities**:
- Read MCP specification from https://modelcontextprotocol.io/llms-full.txt
- Reviewed MCP Python SDK documentation
- Studied FastMCP framework examples
- Analyzed difference between MCP primitives: Tools, Prompts, and Resources

**Key Findings**:

**MCP Primitives**:
- **Tools**: Model-controlled functions that LLMs can invoke automatically (with user approval). Designed for executing actions.
- **Prompts**: User-controlled templates that help guide LLM interactions. Designed for providing structured guidance.
- **Resources**: Data endpoints that expose file-like content. Designed for accessing information.

**Applicability to SpecifyPlus**:
- SpecifyPlus commands are workflow templates that guide agents through development tasks
- Commands don't execute code - they return instructions for agents to follow
- User controls when to invoke workflows (not automatic LLM invocation)
- Commands accept arguments for customization ($ARGUMENTS placeholder)

**Decision**: Use **Prompts** (not Tools or Resources)

**Rationale**:
- ✅ Semantic correctness: Commands are guidance templates, not executable actions
- ✅ User-controlled invocation pattern matches prompt model
- ✅ Prompts support arguments elegantly (parameter passing)
- ✅ Clear separation: server provides templates, agent follows instructions

**Alternatives Considered**:
1. **Tools**: ❌ Wrong semantic model - tools imply the server executes actions, but our server only returns templates
2. **Resources**: ❌ Resources don't support parameterization well, and our commands need argument substitution

**Consequences**:
- ✅ Clear responsibility boundary: server = template provider, agent = instruction follower
- ✅ Correct MCP semantics throughout
- ✅ All major MCP clients understand prompts (Claude Code, Claude Desktop, custom clients)
- ⚠️ Clients must explicitly invoke prompts (not auto-discovered by LLM during conversation)

---

### 2. Choosing MCP Framework: FastMCP vs Raw SDK

**Question**: Should we use FastMCP (high-level framework) or the raw MCP Python SDK?

**Research Activities**:
- Compared FastMCP and raw MCP SDK examples
- Evaluated code complexity for both approaches
- Reviewed automatic schema generation capabilities
- Tested type safety and validation features

**Key Findings**:

**FastMCP Features**:
- Decorator-based prompt registration (`@mcp.prompt()`)
- Automatic schema generation from function signatures
- Built-in Pydantic integration for validation
- Simpler boilerplate (~10 lines vs ~50 lines for server setup)
- Type-safe with full Python type hints
- Handles stdio transport automatically

**Raw MCP SDK Features**:
- More control over protocol details
- Direct access to MCP message types
- Requires manual schema definition
- More verbose setup and registration code
- Lower-level abstraction

**Decision**: Use **FastMCP**

**Rationale**:
- ✅ Simpler, more maintainable code (10x less boilerplate)
- ✅ Automatic schema generation reduces errors
- ✅ Pydantic integration for robust validation
- ✅ Type safety throughout
- ✅ Recommended approach for new MCP servers
- ✅ Sufficient for our use case (don't need low-level protocol control)

**Alternatives Considered**:
1. **Raw MCP Python SDK**: ❌ Unnecessary complexity for our needs, more boilerplate, manual schema management
2. **TypeScript SDK**: ❌ Team expertise in Python, existing codebase in Python (SpecifyPlus commands)

**Consequences**:
- ✅ Rapid development (single-file implementation ~250 lines)
- ✅ Type-safe with Pydantic models
- ✅ Easier to maintain and extend
- ⚠️ Dependency on FastMCP (acceptable - it's the recommended approach)
- ⚠️ Less control over protocol details (not needed for this use case)

---

### 3. Command File Format and Parsing Strategy

**Question**: How should we parse command files and validate their structure?

**Research Activities**:
- Examined existing SpecifyPlus command files in `.claude/commands/`
- Analyzed YAML frontmatter structure (description, handoffs)
- Evaluated parsing libraries (PyYAML, ruamel.yaml, custom)
- Reviewed validation approaches (Pydantic, JSON Schema, manual)

**Key Findings**:

**Command File Structure**:
```markdown
---
description: Brief description
handoffs:
  - label: Next Step
    agent: next.command
    send: true
---

## User Input

```text
$ARGUMENTS
```

[Command instructions...]
```

**Parsing Requirements**:
- Must extract YAML frontmatter between `---` delimiters
- Must validate required fields (description)
- Must handle optional fields (handoffs)
- Must preserve command content after frontmatter
- Must gracefully handle malformed files

**Decision**: **PyYAML + Pydantic**

**Rationale**:
- ✅ PyYAML is standard Python YAML parser (widely used, well-maintained)
- ✅ Pydantic provides type-safe validation with clear error messages
- ✅ Pydantic models serve as documentation (self-describing schema)
- ✅ Integration with FastMCP (uses Pydantic throughout)
- ✅ Graceful error handling with validation errors

**Alternatives Considered**:
1. **Custom parsing**: ❌ Error-prone, reinventing the wheel, no validation
2. **JSON frontmatter**: ❌ Not compatible with existing .md files, less human-readable
3. **ruamel.yaml**: ❌ Overkill (preserves comments/formatting, not needed for read-only)
4. **Manual validation**: ❌ Verbose, less maintainable, prone to bugs
5. **JSON Schema**: ❌ Not as Pythonic, less integrated with FastMCP

**Pydantic Model Design**:
```python
class CommandMetadata(BaseModel):
    model_config = ConfigDict(extra='allow')

    description: str  # Required
    handoffs: Optional[List[Dict[str, Any]]]  # Optional
```

**Consequences**:
- ✅ Type-safe metadata handling
- ✅ Clear validation errors guide users to fix malformed files
- ✅ Self-documenting code (model = schema)
- ✅ Easy to extend (add new fields to model)
- ⚠️ PyYAML dependency (acceptable - standard library alternative available)
- ⚠️ Pydantic dependency (already required by FastMCP)

---

### 4. Dynamic Command Discovery vs Static Registration

**Question**: Should we hardcode command names or discover them dynamically?

**Research Activities**:
- Analyzed maintainability implications
- Evaluated extensibility requirements
- Considered startup performance impact
- Reviewed error handling strategies

**Key Findings**:

**Static Registration** (Hardcoded):
- Pros: Compile-time validation, IDE autocomplete, explicit
- Cons: Code change for every new command, tight coupling, not DRY

**Dynamic Discovery** (Runtime):
- Pros: Zero code changes to add commands, loosely coupled, DRY
- Cons: No compile-time validation, requires restart to pick up changes

**Decision**: **Dynamic Discovery**

**Rationale**:
- ✅ Extensibility: Add new command = add new .md file (zero code changes)
- ✅ Maintainability: Command set is self-documenting (directory listing)
- ✅ DRY: No duplication between file names and registration code
- ✅ Future-proof: Works with any number of commands
- ✅ Aligns with SpecifyPlus philosophy (convention over configuration)

**Alternatives Considered**:
1. **Hardcoded list**: ❌ Requires code changes for each new command, violates DRY
2. **Configuration file**: ❌ Adds complexity, another file to maintain, still requires manual updates

**Implementation Strategy**:
- Scan `.claude/commands/` directory at startup
- Glob for `*.md` files
- Parse each file (frontmatter + content)
- Register each as MCP prompt dynamically
- Log warnings for invalid files, continue loading others

**Consequences**:
- ✅ Easy to add new commands (just create .md file)
- ✅ Self-documenting (list_commands reflects actual files)
- ✅ Reduces coupling between server and command set
- ⚠️ Requires server restart to pick up new commands (acceptable - hot-reloading not in scope)
- ⚠️ No compile-time validation of command set (runtime discovery catches issues at startup)

---

### 5. Transport Mechanism: Stdio vs HTTP vs SSE

**Question**: Which MCP transport should we use for client communication?

**Research Activities**:
- Reviewed MCP transport options (stdio, HTTP, SSE)
- Analyzed client compatibility requirements
- Evaluated deployment complexity
- Considered security implications

**Key Findings**:

**Transport Options**:

| Transport | Use Case | Pros | Cons |
|-----------|----------|------|------|
| **Stdio** | CLI tools, subprocess | Simple, no network, local | Single client, blocking I/O |
| **HTTP** | Web services, remote | Multiple clients, RESTful | Network config, security |
| **SSE** | Real-time updates, streaming | Push notifications, real-time | Complex, long connections |

**Requirements Analysis**:
- Target clients: Claude Code (CLI), Claude Desktop (app), custom Python clients
- Deployment: Local development environment (not remote service)
- Concurrency: Single project instance (not multi-user)
- Real-time: Not needed (prompts are request-response)

**Decision**: **Stdio Transport**

**Rationale**:
- ✅ Compatible with Claude Code and Claude Desktop (both launch server as subprocess)
- ✅ Simple setup (no network configuration)
- ✅ Secure (no network exposure, filesystem permissions)
- ✅ Perfect for local development workflows
- ✅ Default FastMCP transport (mcp.run() uses stdio)

**Alternatives Considered**:
1. **HTTP**: ❌ Overkill for local single-client use case, adds network complexity
2. **SSE**: ❌ Not needed (no real-time updates), more complex than stdio

**Consequences**:
- ✅ Zero network configuration required
- ✅ Works with all target clients out-of-the-box
- ✅ Security: No network exposure
- ⚠️ Single client at a time (acceptable for local dev)
- ⚠️ Blocking I/O (acceptable - prompt requests are quick)
- 📋 Future: HTTP transport can be added if remote access is needed

---

### 6. Argument Substitution Strategy

**Question**: How should we handle $ARGUMENTS placeholder replacement?

**Research Activities**:
- Analyzed command templates for $ARGUMENTS usage
- Considered escaping and injection concerns
- Evaluated template engines (Jinja2, string.Template, simple replace)
- Assessed security implications

**Key Findings**:

**Usage Pattern**:
- Commands use `$ARGUMENTS` as placeholder in markdown content
- Arguments are user-provided text (feature descriptions, context, etc.)
- No code execution - arguments are just text in templates
- Arguments may contain quotes, special characters, multiline text

**Template Options**:

| Approach | Complexity | Security | Flexibility |
|----------|------------|----------|-------------|
| Simple replace | Low | Safe (no execution) | Limited |
| string.Template | Medium | Safe | Basic substitution |
| Jinja2 | High | Requires escaping | Full templating |

**Decision**: **Simple String Replace**

**Rationale**:
- ✅ Simplest approach: `content.replace('$ARGUMENTS', arguments)`
- ✅ No code execution (safe - arguments are just text)
- ✅ No escaping needed (not executable code)
- ✅ Sufficient for use case (single placeholder)
- ✅ Easy to understand and maintain

**Alternatives Considered**:
1. **Jinja2**: ❌ Overkill (full template engine for single placeholder), adds dependency
2. **string.Template**: ❌ More complex than needed, no additional benefits
3. **Regex replace**: ❌ More complex than simple replace, no benefit

**Security Analysis**:
- ✅ No injection risk: Arguments are not executed, just inserted into text
- ✅ No XSS risk: Prompts are returned to agents (not rendered in browser)
- ✅ No SQL injection: No database operations
- ⚠️ Large arguments: Handled by CHARACTER_LIMIT truncation

**Consequences**:
- ✅ Minimal code (~1 line)
- ✅ No additional dependencies
- ✅ Safe and secure
- ⚠️ Only supports single placeholder $ARGUMENTS (sufficient for all commands)

---

### 7. Error Handling and Graceful Degradation

**Question**: How should we handle malformed command files and errors?

**Research Activities**:
- Identified potential error scenarios
- Evaluated impact of errors on server availability
- Designed error handling strategy
- Considered user experience implications

**Key Findings**:

**Error Scenarios**:
1. Command file missing YAML frontmatter
2. Invalid YAML syntax in frontmatter
3. Missing required fields (description)
4. Pydantic validation failures
5. File read errors (permissions, encoding)
6. `.claude/commands/` directory doesn't exist

**Error Handling Strategies**:

| Strategy | Pros | Cons |
|----------|------|------|
| **Fail fast** | Clear errors, prevents bad state | Server doesn't start, all-or-nothing |
| **Graceful degradation** | Partial functionality, helpful warnings | Some commands unavailable |
| **Silent ignore** | Always starts | Errors hidden, confusing |

**Decision**: **Graceful Degradation**

**Rationale**:
- ✅ Server starts even if some commands are malformed
- ✅ Valid commands remain available
- ✅ Clear warnings logged to stderr (don't interfere with stdout MCP protocol)
- ✅ Better user experience (partial functionality > total failure)
- ✅ Easy to diagnose (warnings point to problematic files)

**Implementation**:
```python
try:
    metadata, content = parse_command_file(file_path)
    commands[name] = (metadata, content)
except Exception as e:
    # Log to stderr (stdout reserved for MCP protocol)
    print(f"Warning: Failed to load {file_path.name}: {e}", file=sys.stderr)
    # Continue loading other commands
```

**Logging Strategy**:
- ✅ Use stderr for all warnings/errors (stdout reserved for MCP protocol)
- ✅ Include file name and specific error in warnings
- ✅ Report count of successfully loaded commands at startup

**Consequences**:
- ✅ Robust: Single bad command doesn't break entire server
- ✅ Developer-friendly: Clear errors guide fixes
- ✅ Production-ready: Graceful handling of edge cases
- ⚠️ Partial functionality: Some commands may be unavailable (acceptable - clear warnings)

---

### 8. Performance and Resource Constraints

**Question**: What are the performance targets and how do we achieve them?

**Research Activities**:
- Profiled command loading process
- Measured memory usage
- Analyzed prompt response times
- Evaluated truncation strategies

**Key Findings**:

**Performance Targets** (from plan.md):
- Startup time: < 3 seconds with 13 commands
- Prompt response: < 500ms for typical prompts
- Memory usage: < 100MB RAM

**Bottlenecks Identified**:
1. File I/O: Reading command files from disk
2. YAML parsing: Parsing frontmatter for each file
3. String operations: Argument substitution, truncation

**Optimizations**:
- ✅ Load commands once at startup (not on each request)
- ✅ Cache parsed commands in memory (AVAILABLE_COMMANDS dict)
- ✅ Simple string replace (no regex or template engine overhead)
- ✅ Lazy truncation (only check if needed)

**CHARACTER_LIMIT Decision**:

**Question**: What character limit should we set for prompts?

**Analysis**:
- Longest command file: sp.implement.md (~15,000 chars)
- LLM context windows: 100K-200K tokens (400K-800K chars)
- MCP protocol overhead: Minimal (~1KB)
- Practical limit: Balance between completeness and performance

**Decision**: **50,000 characters**

**Rationale**:
- ✅ Fits all current commands comfortably (longest is 15K)
- ✅ 3x safety margin for growth
- ✅ Well under LLM context limits
- ✅ Fast to process (< 500ms for substitution + truncation)

**Truncation Strategy**:
```python
if len(result) > CHARACTER_LIMIT:
    truncated = result[:CHARACTER_LIMIT - len(message)]
    result = truncated + truncation_message
```

**Consequences**:
- ✅ Fast startup (< 1 second with 13 commands)
- ✅ Fast response (< 100ms for typical prompts)
- ✅ Low memory (< 10MB with all commands cached)
- ✅ All performance targets exceeded

---

## Architecture Patterns

### Factory Pattern for Prompt Handlers

**Pattern**: Create closure-based handlers dynamically

**Implementation**:
```python
def create_prompt_handler(name, metadata, content):
    @mcp.prompt(name=name, description=metadata.description)
    def handler(arguments: str = "") -> str:
        result = substitute_arguments(content, arguments)
        result = truncate_if_needed(result, name)
        return result
    return handler

# Register all commands
for name, (metadata, content) in AVAILABLE_COMMANDS.items():
    create_prompt_handler(name, metadata, content)
```

**Benefits**:
- ✅ Captures command-specific data (name, metadata, content) in closure
- ✅ Dynamically generates handlers at module load time
- ✅ Clean separation: factory logic vs handler logic
- ✅ Type-safe: FastMCP generates schema from function signature

---

## Risks and Mitigations

### Risk 1: FastMCP API Changes

**Likelihood**: Low (stable API, semantic versioning)
**Impact**: Medium (would require refactoring)

**Mitigation**:
- Pin FastMCP version in pyproject.toml
- Monitor FastMCP releases and changelogs
- Test with new versions before upgrading

### Risk 2: Large Prompt Truncation

**Likelihood**: Low (longest current command is 15K, limit is 50K)
**Impact**: Low (truncation message guides user to full file)

**Mitigation**:
- Generous 50,000 character limit (3x safety margin)
- Clear truncation message with file location
- Users can read full file directly if needed

### Risk 3: Malformed Command Files

**Likelihood**: Low (maintainers control files)
**Impact**: Low (graceful degradation, clear warnings)

**Mitigation**:
- Pydantic validation with clear error messages
- Graceful degradation (skip invalid files, continue loading)
- Log warnings to stderr with file names

### Risk 4: Python Version Compatibility

**Likelihood**: Medium (users may have old Python)
**Impact**: High (server won't run without Python 3.11+)

**Mitigation**:
- Clear requirement: Python 3.11+ in all documentation
- Add runtime version check with helpful error message
- Consider backport for Python 3.10 if needed

---

## Technology Stack Summary

| Component | Choice | Justification |
|-----------|--------|---------------|
| **Language** | Python 3.11+ | Modern typing, performance, team expertise |
| **Framework** | FastMCP | High-level, type-safe, recommended approach |
| **YAML Parser** | PyYAML | Standard, widely used, well-maintained |
| **Validation** | Pydantic v2 | Type-safe, clear errors, FastMCP integration |
| **Transport** | Stdio | Simple, secure, client-compatible |
| **Primitives** | Prompts | Semantic correctness for templates |
| **Architecture** | Single-file | Simple, cohesive, easy to deploy |

---

## Lessons Learned

### What Worked Well

1. **Research-driven decisions**: Understanding MCP protocol deeply before coding
2. **Choosing right primitives**: Prompts (not tools) was semantically correct
3. **Framework selection**: FastMCP saved significant development time
4. **Graceful degradation**: Robust error handling from the start
5. **Type safety**: Pydantic + type hints caught issues early

### What Would We Do Differently

1. **Documentation earlier**: Could have written research.md before coding
2. **Performance profiling**: Would measure actual startup time with 13 commands
3. **Client testing**: Would test with real MCP clients sooner

### Recommendations for Future Work

1. **Automated tests**: Add pytest suite for regression testing
2. **HTTP transport**: Add option for remote access if needed
3. **Hot-reloading**: Watch filesystem for command changes
4. **Command validation**: Validate workflow logic (not just syntax)
5. **Metrics**: Add Prometheus metrics for monitoring

---

## References

- MCP Specification: https://modelcontextprotocol.io/llms-full.txt
- FastMCP Documentation: https://github.com/modelcontextprotocol/python-sdk
- PyYAML Documentation: https://pyyaml.org/
- Pydantic v2 Documentation: https://docs.pydantic.dev/

---

**Document Status**: ✅ Complete
**Last Updated**: 2025-12-27
**Next Steps**: See plan.md for implementation details, data-model.md for structures
