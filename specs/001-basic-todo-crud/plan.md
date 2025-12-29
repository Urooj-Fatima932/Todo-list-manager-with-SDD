# Implementation Plan: Basic Todo Core Essentials

**Branch**: `001-basic-todo-crud` | **Date**: 2025-12-27 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-basic-todo-crud/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement a Phase I basic CRUD Todo application as a Python console CLI using UV for project management. The application provides five core operations (Add, Delete, Update, View, Toggle) with persistent storage and clean error handling. This establishes the foundational data model and CLI interface that will evolve through subsequent phases (Phase II: Organization features, Phase III: AI/NLP integration, Phase IV-V: Cloud deployment).

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: Rich (CLI), UV (project management), SQLite (persistence)
**Storage**: Local SQLite database (todos.db)
**Testing**: pytest with coverage reporting
**Target Platform**: Cross-platform CLI (Windows, macOS, Linux with Python 3.13+)
**Project Type**: Single console application
**Performance Goals**: Sub-second response for all operations with up to 1,000 tasks
**Constraints**: Single-user local application, no network dependencies, UTF-8 encoding support
**Scale/Scope**: Phase I baseline - 5 CRUD operations, ~500 LOC, single CLI entry point

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Spec-Driven Only
- ✅ **PASS**: Specification approved and complete before planning
- Status: All functional requirements documented in spec.md with acceptance criteria

### Principle II: No Vibe Coding
- ✅ **PASS**: Planning phase - no code written yet
- Status: Will ensure generated code deviations trigger spec updates, not just code fixes

### Principle III: Architectural Integrity
- ✅ **PASS**: Developer reviews this plan before task generation
- Status: Plan establishes architecture for developer approval

### Principle IV: Sequential Phasing
- ✅ **PASS**: Phase I scope properly bounded
- Status: No Phase II (priorities, tags, search) or Phase III (AI/NLP) features included
- Verification: Out of Scope section explicitly excludes future phase features

### Standard I: API Protocol
- ⚠️ **DEFERRED**: Phase I is CLI-only, no API
- Status: FastAPI will be introduced in Phase II when API endpoints are required
- Justification: Constitution targets REST API for Phase I, but spec defines CLI-only application

### Standard II: AI Interface Design
- ⚠️ **DEFERRED**: Phase III feature
- Status: MCP server and AI integration reserved for Phase III per roadmap

### Standard III: Code Quality
- ✅ **PASS**: Pydantic v2 for data models, strict type hints
- Status: Will enforce PEP 8 via ruff linter in task implementation

### Standard IV: CORS
- ⚠️ **N/A**: No web server in Phase I
- Status: Will be enabled when FastAPI is introduced in Phase II

### Constraint I: No Task, No Code
- ✅ **PASS**: Tasks.md will be generated in Phase 2 (next step after plan)
- Status: All code changes will reference Task IDs from tasks.md

### Constraint II: Database Migration Strategy
- ✅ **PASS**: SQLite → PostgreSQL migration will be documented in Phase II spec
- Status: Phase I uses local file persistence (JSON or SQLite) - migration plan deferred to Phase II planning

### Constraint III: Cloud Native Manifests
- ⚠️ **DEFERRED**: Phase IV feature
- Status: /k8s directory will be created in Phase IV per roadmap

### Summary
- **Critical Violations**: 0
- **Deferred (Phase-appropriate)**: 3 (API, AI, K8s)
- **Adjustments Needed**: 1 (CLI-first approach vs API-first constitution expectation)

**Adjustment Justification**: The constitution assumes REST API from Phase I, but the approved specification defines a CLI-only application. This is architecturally sound because:
1. CLI provides immediate user value for Phase I
2. FastAPI will be introduced in Phase II when API endpoints add value
3. CLI and API can coexist in later phases
4. This preserves sequential phasing and avoids premature complexity

## Project Structure

### Documentation (this feature)

```text
specs/001-basic-todo-crud/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (storage technology decision)
├── data-model.md        # Phase 1 output (Task entity schema)
├── quickstart.md        # Phase 1 output (setup and usage guide)
├── contracts/           # Phase 1 output (CLI command contracts)
│   └── cli-commands.md  # Command signatures and validation rules
├── checklists/
│   └── requirements.md  # Spec quality validation (completed)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Single project structure (Phase I)
pyproject.toml           # UV project configuration
uv.lock                  # UV lockfile
README.md                # Project overview and setup

src/
├── __init__.py
├── main.py              # CLI entry point (Rich-based interface)
├── models/
│   ├── __init__.py
│   └── task.py          # Task Pydantic model
├── services/
│   ├── __init__.py
│   ├── storage.py       # Persistence layer (JSON or SQLite)
│   └── task_service.py  # Business logic for CRUD operations
└── cli/
    ├── __init__.py
    └── commands.py      # Rich-based CLI command handlers

tests/
├── __init__.py
├── conftest.py          # Pytest fixtures
├── unit/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_storage.py
│   └── test_task_service.py
└── integration/
    ├── __init__.py
    └── test_cli_commands.py

.gitignore
CLAUDE.md                # Agent context (existing)
AGENTS.md                # SDD workflow (existing)
```

**Structure Decision**: Single project structure chosen because:
- Phase I is a standalone CLI application
- No frontend/backend separation needed
- Clean separation of concerns: models, services, CLI
- Standard Python package layout compatible with UV
- Easy to extend in later phases (add API alongside CLI)

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| CLI-first vs API-first | Phase I spec requires CLI-only application | Pure API without CLI provides no direct user value in Phase I; CLI can coexist with API in Phase II |

**Rationale**: The spec was approved as CLI-only. This is a valid architectural choice that doesn't violate constitutional principles - it sequences complexity appropriately. FastAPI will be introduced in Phase II when API endpoints become valuable.

---

## Re-evaluation: Constitution Check (Post-Design)

*Completed after Phase 1 design artifacts are generated*

### Technology Decisions Validated

1. **SQLite over JSON** (resolved in research.md)
   - ✅ ACID guarantees prevent data corruption
   - ✅ SQL foundation for Phase II PostgreSQL migration
   - ✅ Native Python support, no extra dependencies
   - ✅ Efficient for 1000+ tasks per SC-008

2. **Rich over alternatives** (confirmed)
   - ✅ Professional table formatting for task lists
   - ✅ Color-coded status indicators
   - ✅ Minimal learning curve for CLI output

3. **UV project management** (confirmed)
   - ✅ Python 3.13+ support
   - ✅ Reproducible builds with uv.lock
   - ✅ Fast dependency resolution

### Design Artifacts Generated

| Artifact | Status | Constitutional Alignment |
|----------|--------|--------------------------|
| `data-model.md` | ✅ Complete | Standard III: Pydantic v2 validation |
| `contracts/cli-commands.md` | ✅ Complete | Clear interface, no implementation details |
| `quickstart.md` | ✅ Complete | User-focused documentation |
| `research.md` | ✅ Complete | Resolves all technical unknowns |

### Phase 0 Gate Re-check

| Original Check | Status | Notes |
|----------------|--------|-------|
| Principle I: Spec-Driven Only | ✅ PASS | No code written, plan complete |
| Principle II: No Vibe Coding | ✅ PASS | Deviations will trigger spec updates |
| Principle III: Architectural Integrity | ✅ PASS | Developer review enabled |
| Principle IV: Sequential Phasing | ✅ PASS | Phase II/III features excluded |
| Standard I: API Protocol | ✅ DEFERRED | FastAPI in Phase II |
| Standard III: Code Quality | ✅ PASS | Pydantic v2 + ruff planned |
| Constraint I: No Task, No Code | ✅ PASS | Tasks.md pending Phase 2 |
| Constraint II: DB Migration | ✅ PASS | Migration path documented |

### Final Assessment

**Status**: ✅ **READY FOR Phase 2 (Tasks Generation)**

**Summary**:
- All technical decisions documented and justified
- No unresolved NEEDS CLARIFICATION markers
- Design artifacts complete and quality-validated
- Constitutional compliance verified
- Agent context updated with technology stack

**Next Step**: Run `/sp.tasks` to generate implementation tasks from this plan

---

## Generated Artifacts Summary

### Phase 0: Research
- `research.md`: Storage technology decision (SQLite), Rich best practices, UV patterns

### Phase 1: Design & Contracts
- `data-model.md`: Task entity schema, validation rules, migration path
- `contracts/cli-commands.md`: Complete CLI command contracts with examples
- `quickstart.md`: End-user setup guide and usage reference
- Agent context updated in `CLAUDE.md`

### Documentation Structure
```
specs/001-basic-todo-crud/
├── spec.md              # Feature specification (Phase 0)
├── plan.md              # Implementation plan (Phase 1)
├── research.md          # Technical research (Phase 0)
├── data-model.md        # Data schemas (Phase 1)
├── quickstart.md        # User guide (Phase 1)
├── contracts/
│   └── cli-commands.md  # CLI contracts (Phase 1)
└── checklists/
    └── requirements.md  # Spec quality (Phase 0)
```
