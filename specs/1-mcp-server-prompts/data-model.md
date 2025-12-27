# Data Model: SpecifyPlus MCP Server

**Feature**: SpecifyPlus MCP Server
**Date**: 2025-12-27
**Phase**: Phase 1 - Design

## Overview

This document details the data structures, relationships, and transformations used in the SpecifyPlus MCP Server. The data model is intentionally simple, focusing on representing command metadata and content for prompt generation.

---

## Core Data Structures

### 1. CommandMetadata (Pydantic Model)

**Purpose**: Type-safe representation of YAML frontmatter from command files

**Definition**:
```python
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any

class CommandMetadata(BaseModel):
    """Metadata extracted from command file frontmatter."""
    model_config = ConfigDict(extra='allow')

    description: str = Field(..., description="Command description")
    handoffs: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Available handoffs to other commands"
    )
```

**Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `description` | `str` | ✅ Yes | Brief description of what the command does |
| `handoffs` | `Optional[List[Dict[str, Any]]]` | ❌ No | Links to related commands (label, agent, send, prompt) |

**Configuration**:
- `extra='allow'`: Permits additional fields in YAML (forward compatibility)
- Validation: Pydantic automatically validates types and required fields

**Example Instance**:
```python
CommandMetadata(
    description="Create or update the feature specification",
    handoffs=[
        {
            "label": "Build Technical Plan",
            "agent": "sp.plan",
            "prompt": "Create a plan for the spec",
            "send": True
        }
    ]
)
```

**Validation Errors**:
- Missing `description`: `ValidationError: 1 validation error for CommandMetadata\ndescription\n  Field required`
- Invalid type: Pydantic coerces compatible types, raises error for incompatible

---

### 2. Command (Internal Representation)

**Purpose**: Internal tuple representation of a loaded command

**Definition**:
```python
Command = tuple[CommandMetadata, str]
# (metadata, prompt_content)
```

**Components**:
1. **Metadata** (`CommandMetadata`): Parsed YAML frontmatter
2. **Prompt Content** (`str`): Markdown content after frontmatter (may contain `$ARGUMENTS` placeholder)

**Example**:
```python
command: Command = (
    CommandMetadata(
        description="Create feature specifications",
        handoffs=[...]
    ),
    "## User Input\n\n```text\n$ARGUMENTS\n```\n\n## Outline\n..."
)
```

**Why Tuple?**:
- ✅ Immutable (commands don't change after loading)
- ✅ Simple (no custom class needed)
- ✅ Type-safe with Python typing
- ✅ Memory-efficient

---

### 3. AVAILABLE_COMMANDS (Module-Level Dictionary)

**Purpose**: Runtime cache of all discovered and parsed commands

**Definition**:
```python
AVAILABLE_COMMANDS: Dict[str, Command]
# Maps: command_name -> (metadata, content)
```

**Structure**:
```python
AVAILABLE_COMMANDS = {
    "sp.specify": (
        CommandMetadata(description="Create or update...", handoffs=[...]),
        "## User Input\n\n```text\n$ARGUMENTS\n```\n..."
    ),
    "sp.plan": (
        CommandMetadata(description="Execute the implementation...", handoffs=[...]),
        "## User Input\n\n```text\n$ARGUMENTS\n```\n..."
    ),
    # ... 11 more commands
}
```

**Characteristics**:
- **Key**: Command name (filename stem, e.g., "sp.specify" from "sp.specify.md")
- **Value**: Command tuple (metadata + content)
- **Populated**: At module load time by `load_all_commands()`
- **Access**: Read-only after initialization (no runtime modifications)

**Usage**:
```python
# Lookup command
if "sp.specify" in AVAILABLE_COMMANDS:
    metadata, content = AVAILABLE_COMMANDS["sp.specify"]

# Iterate all commands
for name, (metadata, content) in AVAILABLE_COMMANDS.items():
    register_prompt(name, metadata, content)
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Filesystem                               │
│           .claude/commands/*.md files                       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ (startup: glob *.md)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              load_all_commands()                            │
│  - Discover all .md files                                   │
│  - For each file: call parse_command_file()                 │
│  - Build AVAILABLE_COMMANDS dictionary                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ (for each file)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│            parse_command_file(path)                         │
│  1. Read file content                                       │
│  2. Split on '---' delimiters                               │
│  3. Parse YAML with PyYAML                                  │
│  4. Validate with Pydantic → CommandMetadata                │
│  5. Extract content after frontmatter                       │
│  6. Return (CommandMetadata, content) tuple                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ (return Command tuple)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│         AVAILABLE_COMMANDS: Dict[str, Command]              │
│                                                             │
│  {                                                          │
│    "sp.specify": (CommandMetadata(...), "content..."),     │
│    "sp.plan": (CommandMetadata(...), "content..."),        │
│    ...                                                      │
│  }                                                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ (dynamic prompt registration)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│        create_prompt_handler(name, metadata, content)       │
│  - Create closure capturing command data                    │
│  - Register with @mcp.prompt() decorator                    │
│  - Handler: substitute_arguments() + truncate_if_needed()  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ (runtime: MCP client request)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Prompt Handler (Closure)                       │
│  1. Receive arguments from MCP client                       │
│  2. substitute_arguments(content, arguments)                │
│  3. truncate_if_needed(result, command_name)               │
│  4. Return formatted prompt to client                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Data Transformations

### Transformation 1: File → CommandMetadata

**Input**: Raw file content (bytes/string)
```markdown
---
description: Create feature specifications
handoffs:
  - label: Build Plan
    agent: sp.plan
---

## User Input
...
```

**Process**:
1. Split on `---` delimiters
2. Extract YAML content (middle section)
3. Parse with PyYAML → Python dict
4. Validate with Pydantic → CommandMetadata instance

**Output**: CommandMetadata object
```python
CommandMetadata(
    description="Create feature specifications",
    handoffs=[{"label": "Build Plan", "agent": "sp.plan"}]
)
```

**Error Handling**:
- Missing frontmatter: `ValueError("Command file missing frontmatter")`
- Invalid YAML: `ValueError("Failed to parse frontmatter: {yaml_error}")`
- Validation error: Pydantic raises `ValidationError` with field details

---

### Transformation 2: Content Extraction

**Input**: Raw file content
```markdown
---
description: Example
---

## User Input

```text
$ARGUMENTS
```

## Outline
Step 1: Do this
Step 2: Do that
```

**Process**:
1. Split on `---` (expect 3 parts)
2. Take third part (everything after second `---`)
3. Strip leading/trailing whitespace

**Output**: Prompt content string
```python
"""## User Input

```text
$ARGUMENTS
```

## Outline
Step 1: Do this
Step 2: Do that"""
```

---

### Transformation 3: Argument Substitution

**Input**:
- Content: `"## User Input\n\n```text\n$ARGUMENTS\n```\n\nCreate a spec for $ARGUMENTS"`
- Arguments: `"user authentication feature"`

**Process**:
```python
result = content.replace('$ARGUMENTS', arguments)
```

**Output**:
```python
"""## User Input

```text
user authentication feature
```

Create a spec for user authentication feature"""
```

**Edge Cases**:
- No `$ARGUMENTS`: Content returned unchanged
- Empty arguments: `$ARGUMENTS` replaced with empty string
- Multiple `$ARGUMENTS`: All occurrences replaced

---

### Transformation 4: Truncation

**Input**: Prompt result (after argument substitution)

**Process**:
```python
CHARACTER_LIMIT = 50000

if len(result) > CHARACTER_LIMIT:
    truncation_message = f"""

[TRUNCATED: This prompt exceeded the {CHARACTER_LIMIT} character limit...]
"""
    truncated = result[:CHARACTER_LIMIT - len(truncation_message)]
    result = truncated + truncation_message
```

**Output**: Original or truncated prompt with message

**Example** (conceptual, simplified):
```
Original (55,000 chars):
"Very long prompt content... [continues for 55,000 characters]"

Truncated (50,000 chars):
"Very long prompt content... [truncated at 49,900]

[TRUNCATED: This prompt exceeded the 50000 character limit...]"
```

---

## Entity Relationships

```
┌─────────────────────────────────────┐
│    CommandMetadata (Pydantic)      │
│  ┌──────────────────────────────┐  │
│  │ description: str             │  │
│  │ handoffs: Optional[List]     │  │
│  └──────────────────────────────┘  │
└───────────┬─────────────────────────┘
            │ part of
            │
            ▼
┌─────────────────────────────────────┐
│      Command (tuple)                │
│  ┌──────────────────────────────┐  │
│  │ 0: CommandMetadata           │  │
│  │ 1: str (prompt content)      │  │
│  └──────────────────────────────┘  │
└───────────┬─────────────────────────┘
            │ stored in
            │
            ▼
┌─────────────────────────────────────┐
│  AVAILABLE_COMMANDS (Dict)          │
│  ┌──────────────────────────────┐  │
│  │ "sp.specify": Command        │  │
│  │ "sp.plan": Command           │  │
│  │ "sp.tasks": Command          │  │
│  │ ... (13 total)               │  │
│  └──────────────────────────────┘  │
└───────────┬─────────────────────────┘
            │ used by
            │
            ▼
┌─────────────────────────────────────┐
│   Prompt Handlers (Closures)        │
│  - Capture: name, metadata, content │
│  - Execute: substitute + truncate   │
│  - Return: formatted prompt string  │
└─────────────────────────────────────┘
```

**Relationships**:
- **CommandMetadata** is contained in **Command** tuple (1:1)
- **Command** tuples are stored in **AVAILABLE_COMMANDS** dict (many:1)
- Each **Command** is used by one **Prompt Handler** closure (1:1)

---

## Memory Layout

### At Startup (After load_all_commands())

```
AVAILABLE_COMMANDS (Dict):
  Size: ~260KB (13 commands × ~20KB average)

  ├─ "sp.specify" → Command (~25KB)
  │    ├─ CommandMetadata (150 bytes)
  │    └─ Content string (24.8KB)
  │
  ├─ "sp.plan" → Command (~18KB)
  │    ├─ CommandMetadata (180 bytes)
  │    └─ Content string (17.8KB)
  │
  ├─ "sp.tasks" → Command (~22KB)
  │    └─ ...
  │
  └─ ... (10 more commands)

Total Memory: < 10MB
  - Command data: ~260KB
  - Pydantic models: ~50KB
  - FastMCP framework: ~5MB
  - Python runtime: ~4MB
```

**Memory Efficiency**:
- ✅ Commands loaded once (not per request)
- ✅ Immutable data (no copying)
- ✅ Dictionary lookup: O(1) access
- ✅ Total < 10MB (well under 100MB target)

---

## Type Safety

### Python Type Hints

```python
# Function signatures with full type hints
def parse_command_file(file_path: Path) -> tuple[CommandMetadata, str]:
    ...

def load_all_commands() -> Dict[str, tuple[CommandMetadata, str]]:
    ...

def substitute_arguments(prompt_content: str, arguments: str) -> str:
    ...

def truncate_if_needed(content: str, command_name: str) -> str:
    ...

# Module-level type annotation
AVAILABLE_COMMANDS: Dict[str, tuple[CommandMetadata, str]] = {}
```

**Benefits**:
- ✅ IDE autocomplete and type checking
- ✅ Early error detection (mypy, pyright)
- ✅ Self-documenting code
- ✅ Refactoring safety

---

## Validation Rules

### CommandMetadata Validation (Pydantic)

**Required Fields**:
```python
description: str  # Must be non-empty string
```

**Optional Fields**:
```python
handoffs: Optional[List[Dict[str, Any]]]  # Can be None or list of dicts
```

**Validation Examples**:

✅ **Valid**:
```yaml
description: Create specifications
handoffs:
  - label: Next Step
    agent: sp.plan
```

✅ **Valid** (minimal):
```yaml
description: Simple command
```

❌ **Invalid** (missing required field):
```yaml
handoffs:
  - label: Oops
```
→ `ValidationError: Field required (type=missing)`

❌ **Invalid** (wrong type):
```yaml
description: 12345  # number instead of string
```
→ Pydantic coerces to `"12345"` (acceptable)

---

## Constants

```python
# Module-level constants
COMMANDS_DIR = Path(".claude/commands")
CHARACTER_LIMIT = 50000

# Derived at runtime
AVAILABLE_COMMANDS: Dict[str, Command] = load_all_commands()
```

**COMMANDS_DIR**:
- Type: `pathlib.Path`
- Value: `.claude/commands` (relative to CWD)
- Purpose: Location of command definition files

**CHARACTER_LIMIT**:
- Type: `int`
- Value: `50000` (50K characters)
- Purpose: Maximum prompt size before truncation

**AVAILABLE_COMMANDS**:
- Type: `Dict[str, tuple[CommandMetadata, str]]`
- Initialized: At module load time
- Size: 13 entries (one per command file)
- Purpose: Runtime cache of parsed commands

---

## Error Handling

### Parse Errors

**Scenario**: Invalid YAML in frontmatter

**Error Flow**:
```
File read → YAML parse fails
    ↓
PyYAML raises yaml.YAMLError
    ↓
Caught by parse_command_file()
    ↓
Wrapped in ValueError with context
    ↓
Caught by load_all_commands()
    ↓
Logged to stderr, command skipped
    ↓
Server continues with other commands
```

### Validation Errors

**Scenario**: Missing required field

**Error Flow**:
```
YAML parsed → Python dict
    ↓
Pydantic validation
    ↓
Raises ValidationError with field details
    ↓
Caught by parse_command_file()
    ↓
Wrapped in ValueError
    ↓
Logged to stderr, command skipped
```

### Graceful Degradation

**Result**: Server starts even if some commands fail
- ✅ Valid commands remain available
- ✅ Warnings logged with file names
- ✅ list_commands reflects actual loaded commands

---

## Performance Characteristics

### Startup Performance

**Operations**:
1. Glob `.claude/commands/*.md` → O(n) where n=13 files
2. Read each file → O(1) per file, ~20KB average
3. Parse YAML → O(m) where m=~200 bytes frontmatter
4. Validate with Pydantic → O(1) (few fields)
5. Store in dict → O(1) insertion

**Total**: < 1 second for 13 commands

### Runtime Performance

**Prompt Request**:
1. Dict lookup: O(1) → AVAILABLE_COMMANDS["sp.specify"]
2. Argument substitution: O(k) where k=content length (~20KB)
3. Truncation check: O(1) (length comparison)
4. Return: O(k) (string copy if needed)

**Total**: < 100ms for typical prompt

### Memory Access Patterns

- **Read-only**: AVAILABLE_COMMANDS never modified after init
- **No copying**: Commands accessed by reference
- **Cache-friendly**: All data in single dict (good locality)

---

## Future Enhancements

### Potential Data Model Extensions

1. **Command Versioning**:
```python
class CommandMetadata(BaseModel):
    description: str
    version: Optional[str] = "1.0.0"  # Semantic versioning
```

2. **Tags/Categories**:
```python
class CommandMetadata(BaseModel):
    description: str
    tags: Optional[List[str]] = []  # e.g., ["planning", "tdd"]
```

3. **Parameter Schema**:
```python
class ArgumentSchema(BaseModel):
    type: str = "string"
    description: str
    required: bool = False

class CommandMetadata(BaseModel):
    description: str
    arguments: Optional[ArgumentSchema] = None
```

4. **Command Dependencies**:
```python
class CommandMetadata(BaseModel):
    description: str
    requires: Optional[List[str]] = []  # e.g., ["sp.specify"]
```

---

## Appendix: Complete Type Definitions

```python
from typing import Optional, List, Dict, Any, TypeAlias
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict

# Pydantic model for frontmatter
class CommandMetadata(BaseModel):
    model_config = ConfigDict(extra='allow')

    description: str
    handoffs: Optional[List[Dict[str, Any]]] = None

# Type aliases
Command: TypeAlias = tuple[CommandMetadata, str]
CommandRegistry: TypeAlias = Dict[str, Command]

# Module-level data
COMMANDS_DIR: Path = Path(".claude/commands")
CHARACTER_LIMIT: int = 50000
AVAILABLE_COMMANDS: CommandRegistry = {}
```

---

**Document Status**: ✅ Complete
**Last Updated**: 2025-12-27
**Next Steps**: See quickstart.md for integration guide, plan.md for implementation details
