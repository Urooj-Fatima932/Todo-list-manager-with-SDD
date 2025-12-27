# Quickstart Guide: SpecifyPlus MCP Server

**Feature**: SpecifyPlus MCP Server
**Date**: 2025-12-27
**Audience**: Developers integrating SpecifyPlus commands with MCP clients

## Overview

This guide provides step-by-step instructions for setting up and using the SpecifyPlus MCP Server with various MCP-compatible clients. By the end of this guide, you'll be able to access all 13 SpecifyPlus commands as prompts from your preferred AI agent.

**Time to Complete**: 10-15 minutes

---

## Prerequisites

### Required

- **Python 3.11 or higher**
  ```bash
  python --version  # Should show 3.11.0 or higher
  ```

- **SpecifyPlus Project Structure**
  - `.claude/commands/` directory with command files
  - Project root contains `specifyplus_mcp.py`

### Optional

- **MCP Client**: Claude Code CLI, Claude Desktop, or custom client
- **Virtual Environment**: Recommended for dependency isolation

---

## Quick Start (5 Minutes)

### 1. Install Dependencies

```bash
# Navigate to project root
cd /path/to/your/project

# Install required packages
pip install mcp pyyaml pydantic
```

**Verification**:
```bash
python -c "import mcp; import yaml; import pydantic; print('✓ Dependencies installed')"
```

### 2. Test Server Locally

```bash
# Verify server can load commands
python -c "from specifyplus_mcp import AVAILABLE_COMMANDS; print(f'✓ Loaded {len(AVAILABLE_COMMANDS)} commands')"
```

**Expected Output**: `✓ Loaded 13 commands`

### 3. Configure MCP Client

Choose your client and follow the corresponding section:
- [Claude Code (CLI)](#claude-code-setup)
- [Claude Desktop (GUI)](#claude-desktop-setup)
- [Custom Client (Python)](#custom-client-setup)

---

## Claude Code Setup

### Step 1: Locate Configuration File

**Windows**: `%APPDATA%\Claude\claude_code_config.json`
**macOS**: `~/.config/claude-code/config.json`
**Linux**: `~/.config/claude-code/config.json`

### Step 2: Add Server Configuration

Edit the configuration file and add:

```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["E:\\Agentic AI Hackathon\\Hackathon 2\\specifyplus_mcp.py"],
      "cwd": "E:\\Agentic AI Hackathon\\Hackathon 2"
    }
  }
}
```

**⚠️ Important**: Use absolute paths, not relative!

**Windows Path Format**:
```json
"args": ["C:\\Users\\YourName\\Projects\\specifyplus_mcp.py"]
"cwd": "C:\\Users\\YourName\\Projects"
```

**macOS/Linux Path Format**:
```json
"args": ["/Users/yourname/projects/specifyplus_mcp.py"]
"cwd": "/Users/yourname/projects"
```

### Step 3: Restart Claude Code

```bash
# Close Claude Code if running
# Then restart it
claude-code
```

### Step 4: Test Connection

In Claude Code, try accessing a prompt:

```
Can you list all available SpecifyPlus commands?
```

Claude should invoke the `list_commands` prompt and return all 13 commands.

### Step 5: Use a Command

```
Use the sp.specify prompt with this description: "Add user authentication with OAuth2"
```

Claude should return the full sp.specify template with your arguments substituted.

---

## Claude Desktop Setup

### Step 1: Locate Configuration File

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Linux**: `~/.config/Claude/claude_desktop_config.json`

### Step 2: Add Server Configuration

Create or edit the configuration file:

```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["E:\\Agentic AI Hackathon\\Hackathon 2\\specifyplus_mcp.py"],
      "cwd": "E:\\Agentic AI Hackathon\\Hackathon 2",
      "env": {}
    }
  }
}
```

**Python Path Issues?** Use full Python path:

```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "C:\\Users\\YourName\\AppData\\Local\\Programs\\Python\\Python311\\python.exe",
      "args": ["C:\\path\\to\\specifyplus_mcp.py"],
      "cwd": "C:\\path\\to\\project"
    }
  }
}
```

### Step 3: Restart Claude Desktop

1. Completely quit Claude Desktop (check system tray)
2. Relaunch the application

### Step 4: Test in Claude Desktop

Start a new conversation and ask:

```
What SpecifyPlus commands are available through MCP?
```

Claude Desktop should invoke the `list_commands` prompt.

### Step 5: Access Prompts

In the prompt selector (if available in UI), you should see:
- All 13 sp.* commands
- help
- list_commands

---

## Custom Client Setup (Python)

### Step 1: Install MCP Client SDK

```bash
pip install mcp
```

### Step 2: Create Client Script

Create `test_mcp_client.py`:

```python
#!/usr/bin/env python3
"""
Test client for SpecifyPlus MCP Server
"""
import asyncio
from mcp.client import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_specifyplus_mcp():
    """Test connection to SpecifyPlus MCP server."""

    # Configure server parameters
    server_params = StdioServerParameters(
        command="python",
        args=["E:\\Agentic AI Hackathon\\Hackathon 2\\specifyplus_mcp.py"],
        cwd="E:\\Agentic AI Hackathon\\Hackathon 2"
    )

    # Connect to server
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize connection
            await session.initialize()
            print("✓ Connected to SpecifyPlus MCP Server")

            # List available prompts
            prompts = await session.list_prompts()
            print(f"\n✓ Found {len(prompts.prompts)} prompts:")
            for prompt in prompts.prompts:
                print(f"  - {prompt.name}: {prompt.description}")

            # Invoke a prompt
            print("\n✓ Testing sp.specify prompt...")
            result = await session.get_prompt(
                "sp.specify",
                arguments={"arguments": "Add user authentication"}
            )

            print(f"  Received {len(result.messages)} messages")
            for msg in result.messages:
                content_preview = msg.content.text[:100] if hasattr(msg.content, 'text') else str(msg.content)[:100]
                print(f"  - {msg.role}: {content_preview}...")

if __name__ == "__main__":
    asyncio.run(test_specifyplus_mcp())
```

### Step 3: Run Test Client

```bash
python test_mcp_client.py
```

**Expected Output**:
```
✓ Connected to SpecifyPlus MCP Server

✓ Found 15 prompts:
  - sp.specify: Create or update the feature specification
  - sp.plan: Execute the implementation planning workflow
  - sp.tasks: Generate an actionable task breakdown
  - ... (more commands)
  - help: Get help using the SpecifyPlus MCP server
  - list_commands: List all available SpecifyPlus commands

✓ Testing sp.specify prompt...
  Received 1 messages
  - user: ## User Input...
```

---

## Verification Tests

### Test 1: List All Commands

**Action**: Invoke `list_commands` prompt

**Expected**: Markdown-formatted list of 13 commands with descriptions

**Claude Code Example**:
```
User: "List all SpecifyPlus commands"
Claude: [Invokes list_commands prompt, returns formatted list]
```

### Test 2: Get Help

**Action**: Invoke `help` prompt

**Expected**: Comprehensive help documentation

**Test Command**:
```python
result = await session.get_prompt("help")
```

### Test 3: Command with Arguments

**Action**: Invoke `sp.specify` with arguments

**Arguments**: `"Add dark mode toggle to settings"`

**Expected**: Full sp.specify template with `$ARGUMENTS` replaced

**Test**:
```python
result = await session.get_prompt(
    "sp.specify",
    arguments={"arguments": "Add dark mode toggle to settings"}
)
# Verify $ARGUMENTS was replaced in content
assert "Add dark mode toggle to settings" in result.messages[0].content.text
```

### Test 4: Command without Arguments

**Action**: Invoke `help` (no arguments needed)

**Expected**: Full help text returned

### Test 5: All Commands Load

**Action**: Check server startup logs

**Expected**: "Loaded 13 commands" message, no errors

**Verification**:
```bash
python specifyplus_mcp.py 2>&1 | grep "Loaded"
# Should output: "Loaded 13 commands"
```

---

## Common Use Cases

### Use Case 1: Create a New Feature Specification

```
User: Use sp.specify to create a spec for "user profile page with avatar upload"

Claude: [Invokes sp.specify prompt with those arguments]
        [Returns full specification template with arguments substituted]
        [User then follows the returned template to create spec]
```

### Use Case 2: Generate Implementation Plan

```
User: I need an implementation plan for the user-auth feature

Claude: [Invokes sp.plan prompt]
        [Returns planning template]
        [User follows template to create plan.md]
```

### Use Case 3: Break Down into Tasks

```
User: Create a task breakdown for this feature

Claude: [Invokes sp.tasks prompt]
        [Returns task generation template]
        [User follows template to create tasks.md]
```

### Use Case 4: Document Architecture Decision

```
User: Help me create an ADR for "using JWT vs sessions"

Claude: [Invokes sp.adr prompt with that title]
        [Returns ADR template]
        [User fills out decision details]
```

---

## Troubleshooting

### Problem: Server Not Connecting

**Symptoms**: Claude says "Cannot connect to MCP server" or similar

**Solutions**:

1. **Check Python Path**:
   ```bash
   which python  # macOS/Linux
   where python  # Windows
   ```
   Use the full path in configuration if needed.

2. **Verify Dependencies**:
   ```bash
   python -m pip list | grep -E "(mcp|pyyaml|pydantic)"
   ```
   All three should be installed.

3. **Test Server Manually**:
   ```bash
   timeout 5 python specifyplus_mcp.py 2>&1 || echo "Server starts successfully"
   ```
   Should see "SpecifyPlus MCP Server starting..." message.

4. **Check Working Directory**:
   Ensure `cwd` in config points to directory containing:
   - `specifyplus_mcp.py`
   - `.claude/commands/` directory

5. **Absolute Paths**:
   Always use absolute paths in configuration, never relative paths.

### Problem: Commands Not Loading

**Symptoms**: list_commands shows 0 commands or fewer than 13

**Solutions**:

1. **Verify Commands Directory**:
   ```bash
   ls -la .claude/commands/*.md | wc -l
   # Should show 13
   ```

2. **Check for Errors**:
   ```bash
   python specifyplus_mcp.py 2>&1 | grep -i warning
   ```
   Look for "Failed to load" warnings with file names.

3. **Validate Command Files**:
   Each .md file should have YAML frontmatter:
   ```markdown
   ---
   description: Brief description
   ---

   [Content]
   ```

4. **Fix Malformed Files**:
   If warnings appear, fix the indicated files and restart server.

### Problem: Arguments Not Substituting

**Symptoms**: Prompts still contain `$ARGUMENTS` instead of user input

**Solutions**:

1. **Check Argument Format**:
   Ensure you're passing arguments correctly:
   ```python
   # Correct
   result = await session.get_prompt("sp.specify", arguments={"arguments": "text"})

   # Incorrect
   result = await session.get_prompt("sp.specify", "text")
   ```

2. **Verify Command Content**:
   Some commands may not use `$ARGUMENTS`. Check the command file to see if it's expected.

### Problem: Python Version Too Old

**Symptoms**: `SyntaxError` or `ImportError` on startup

**Solutions**:

1. **Check Version**:
   ```bash
   python --version
   ```
   Must be 3.11 or higher.

2. **Upgrade Python**:
   - Windows: Download from python.org
   - macOS: `brew install python@3.11`
   - Linux: `sudo apt install python3.11`

3. **Use Specific Version**:
   Update config to use python3.11:
   ```json
   "command": "python3.11"
   ```

### Problem: Server Hangs

**Symptoms**: Server starts but doesn't respond to requests

**Solutions**:

1. **Check Stdio Transport**:
   Ensure client is using stdio transport (not HTTP).

2. **Verify No Stdout Pollution**:
   Server should only log to stderr. Check for print statements going to stdout.

3. **Test with Timeout**:
   ```bash
   timeout 10 python specifyplus_mcp.py
   # Should run for 10 seconds without errors
   ```

---

## Performance Tuning

### Startup Time

**Target**: < 3 seconds

**Measurement**:
```bash
time python -c "from specifyplus_mcp import AVAILABLE_COMMANDS"
```

**Optimization Tips**:
- ✅ Commands cached at module load (already optimized)
- ✅ Use SSD for faster file I/O
- ⚠️ If > 3s, check for slow disk or large command files

### Response Time

**Target**: < 500ms per prompt

**Measurement**:
```python
import time

start = time.time()
result = await session.get_prompt("sp.specify", arguments={"arguments": "test"})
elapsed = time.time() - start
print(f"Response time: {elapsed*1000:.0f}ms")
```

**Expected**: < 100ms for typical prompts

### Memory Usage

**Target**: < 100MB

**Measurement**:
```bash
# Linux/macOS
ps aux | grep specifyplus_mcp.py

# Windows (PowerShell)
Get-Process -Name python | Where-Object {$_.Path -like "*specifyplus_mcp*"}
```

**Expected**: ~10-20MB (well under target)

---

## Best Practices

### 1. Use Virtual Environments

```bash
# Create virtual environment
python -m venv .venv

# Activate
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Install dependencies
pip install mcp pyyaml pydantic
```

**Benefits**:
- Isolated dependencies
- No conflicts with other projects
- Easy to recreate

### 2. Pin Dependency Versions

In `requirements.txt`:
```
mcp==1.25.0
pyyaml==6.0.3
pydantic==2.12.5
```

Install with:
```bash
pip install -r requirements.txt
```

### 3. Keep Commands Updated

When adding new commands:
1. Create `.md` file in `.claude/commands/`
2. Add YAML frontmatter with description
3. Restart MCP server
4. Verify with list_commands

### 4. Monitor Server Health

Check server logs regularly:
```bash
python specifyplus_mcp.py 2>&1 | tee server.log
```

Look for warnings about failed commands.

### 5. Test Before Production

Always test new commands with:
```bash
# 1. Syntax check
python -m py_compile specifyplus_mcp.py

# 2. Import test
python -c "from specifyplus_mcp import AVAILABLE_COMMANDS; print(len(AVAILABLE_COMMANDS))"

# 3. Full server test
timeout 5 python specifyplus_mcp.py 2>&1 | grep "Loaded"
```

---

## Next Steps

### After Setup

1. **Try All Commands**: Test each sp.* command to understand workflows
2. **Read Documentation**: Review MCP_SERVER_README.md for details
3. **Customize Workflows**: Modify command templates as needed
4. **Add New Commands**: Create custom commands for your workflows

### Advanced Topics

- **HTTP Transport**: Add remote access capability
- **Hot Reloading**: Automatically detect new commands
- **Logging**: Add structured logging for debugging
- **Metrics**: Track command usage and performance

---

## Reference

### Configuration Templates

**Minimal (Claude Code)**:
```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["/absolute/path/specifyplus_mcp.py"],
      "cwd": "/absolute/path/to/project"
    }
  }
}
```

**With Virtual Environment**:
```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "/absolute/path/.venv/bin/python",
      "args": ["specifyplus_mcp.py"],
      "cwd": "/absolute/path/to/project"
    }
  }
}
```

**With Environment Variables**:
```json
{
  "mcpServers": {
    "specifyplus": {
      "command": "python",
      "args": ["specifyplus_mcp.py"],
      "cwd": "/absolute/path",
      "env": {
        "PYTHONPATH": "/custom/path",
        "LOG_LEVEL": "DEBUG"
      }
    }
  }
}
```

### Available Commands

1. **sp.specify** - Create feature specifications
2. **sp.plan** - Generate implementation plans
3. **sp.tasks** - Break down into tasks
4. **sp.implement** - Execute implementation
5. **sp.adr** - Create ADRs
6. **sp.clarify** - Clarify requirements
7. **sp.checklist** - Generate checklists
8. **sp.analyze** - Analyze consistency
9. **sp.constitution** - Create constitution
10. **sp.phr** - Create PHRs
11. **sp.git.commit_pr** - Git workflows
12. **sp.reverse-engineer** - Reverse engineer
13. **sp.taskstoissues** - Convert to issues

Plus: `help`, `list_commands`

---

## Support

### Getting Help

1. **Check Logs**: Look at stderr output for warnings
2. **Read README**: See MCP_SERVER_README.md
3. **Test Connection**: Use test_mcp_client.py script
4. **Verify Setup**: Follow troubleshooting checklist

### Reporting Issues

When reporting issues, include:
- Python version (`python --version`)
- Installed packages (`pip list`)
- Server logs (stderr output)
- Client configuration (sanitized)
- Steps to reproduce

---

**Document Status**: ✅ Complete
**Last Updated**: 2025-12-27
**Tested With**: Claude Code, Claude Desktop, Custom Python client
