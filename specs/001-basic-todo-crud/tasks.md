# Tasks: Basic Todo Core Essentials (Phase I)

**Feature Branch**: `001-basic-todo-crud`
**Generated**: 2025-12-27
**Input**: Design documents from `/specs/001-basic-todo-crud/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/cli-commands.md, research.md

**Tests**: NOT requested in feature specification - tests are OPTIONAL

**Organization**: Tasks grouped by user story for independent implementation and testing

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create pyproject.toml with Python 3.13+, Rich, UV configuration at repository root/pyproject.toml
- [X] T002 Create .gitignore for Python/UV project at repository root/.gitignore
- [X] T003 Create src/__init__.py at src/__init__.py
- [X] T004 Create src/models/__init__.py at src/models/__init__.py
- [X] T005 Create src/services/__init__.py at src/services/__init__.py
- [X] T006 Create src/cli/__init__.py at src/cli/__init__.py
- [X] T007 [P] Create tests/__init__.py at tests/__init__.py
- [X] T008 [P] Create tests/conftest.py at tests/conftest.py
- [X] T009 [P] Create tests/unit/__init__.py at tests/unit/__init__.py
- [X] T010 [P] Create tests/integration/__init__.py at tests/integration/__init__.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T011 Implement Task Pydantic model in src/models/task.py with id, title, description, completed, created_at fields
- [X] T012 [P] Implement StorageError exception class at src/services/storage.py for error handling
- [X] T013 [P] Implement TaskNotFoundError exception class at src/services/storage.py for not found errors
- [X] T014 Create SQLite storage layer with connection management in src/services/storage.py
- [X] T015 Implement task table schema creation in src/services/storage.py with AUTOINCREMENT and CHECK constraints
- [X] T016 [P] Implement TaskService class in src/services/task_service.py with CRUD method stubs (create, list, get_by_id, update, toggle, delete)
- [ ] T017 Configure uv.lock by running uv lock to generate dependency lockfile

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and View Tasks (Priority: P1) 🎯 MVP

**Goal**: Users can add tasks with title and description, then view their task list with status indicators

**Independent Test**: Can be tested by running `uv run todo add "Test task" -d "Description"` followed by `uv run todo list` and verifying task appears with [ ] status

### Implementation for User Story 1

- [X] T018 [US1] Implement add_task method in src/services/task_service.py accepting title and optional description
- [X] T019 [US1] Implement list_tasks method in src/services/task_service.py returning List[Task]
- [X] T020 [US1] Implement validate_task_id function in src/cli/commands.py for ID validation
- [X] T021 [US1] Implement add command parser in src/cli/commands.py using argparse with title and description arguments
- [X] T022 [US1] Implement add command handler in src/cli/commands.py calling task_service.add_task and displaying success
- [X] T023 [US1] Implement list command parser in src/cli/commands.py
- [X] T024 [US1] Implement list command handler in src/cli/commands.py calling task_service.list_tasks with Rich table output
- [X] T025 [US1] Handle empty task list case in list command with friendly message per FR-013
- [X] T026 [US1] Implement error display helper in src/cli/commands.py using Rich console with red errors and yellow hints
- [X] T027 [US1] Create main.py CLI entry point at src/main.py with argument parsing and subcommand routing

**Checkpoint**: User Story 1 complete - users can add and view tasks

---

## Phase 4: User Story 2 - Update Task Information (Priority: P2)

**Goal**: Users can modify task title and/or description by ID

**Independent Test**: Can be tested by creating a task, running `uv run todo update 1 --title "New title" -d "New description"`, and verifying changes persist

### Implementation for User Story 2

- [X] T028 [US2] Implement update_task method in src/services/task_service.py accepting task_id, optional title, optional description
- [X] T029 [US2] Implement update command parser in src/cli/commands.py with task ID and --title/--description/--clear-description options
- [X] T030 [US2] Implement update command handler in src/cli/commands.py calling task_service.update_task with validation
- [X] T031 [US2] Add task not found error handling in update command per FR-011
- [X] T032 [US2] Add validation for empty title in update command per FR-001

**Checkpoint**: User Story 2 complete - users can update task information

---

## Phase 5: User Story 3 - Toggle Task Completion (Priority: P2)

**Goal**: Users can mark tasks as complete or incomplete by ID

**Independent Test**: Can be tested by creating a task, running `uv run todo toggle 1` to mark complete, then `uv run todo list` to verify [x] status

### Implementation for User Story 3

- [X] T033 [US3] Implement toggle_task method in src/services/task_service.py accepting task_id
- [X] T034 [US3] Implement toggle command parser in src/cli/commands.py with task ID argument
- [X] T035 [US3] Implement toggle command handler in src/cli/commands.py calling task_service.toggle_task
- [X] T036 [US3] Add task not found error handling in toggle command per FR-011
- [X] T037 [US3] Display appropriate success message for toggled status (complete vs incomplete)

**Checkpoint**: User Story 3 complete - users can toggle task completion status

---

## Phase 6: User Story 4 - Delete Tasks (Priority: P3)

**Goal**: Users can permanently remove tasks by ID with optional confirmation

**Independent Test**: Can be tested by creating multiple tasks, running `uv run todo delete 1 --force`, and verifying only task 1 is removed

### Implementation for User Story 4

- [X] T038 [US4] Implement delete_task method in src/services/task_service.py accepting task_id
- [X] T039 [US4] Implement delete command parser in src/cli/commands.py with task ID and --force options
- [X] T040 [US4] Implement delete command handler in src/cli/commands.py calling task_service.delete_task
- [X] T041 [US4] Add interactive confirmation prompt without --force option showing task details
- [X] T042 [US4] Add task not found error handling in delete command per FR-011
- [X] T043 [US4] Handle cancellation gracefully with appropriate message

**Checkpoint**: All user stories complete - users can perform all CRUD operations

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that enhance the entire application

- [X] T044 [P] Add --version global option in src/main.py displaying version 0.1.0
- [X] T045 [P] Add --help global option in src/main.py with subcommand help
- [X] T046 [P] Add exit code handling in src/main.py for success (0), validation error (1), storage error (2)
- [X] T047 [P] Verify UTF-8 encoding support for international characters in Task model
- [ ] T048 [P] Add performance validation: verify list operation completes under 1 second with 1000 tasks
- [ ] T049 Run uv sync to verify all dependencies install correctly
- [ ] T050 Run uv run pytest to verify test suite executes without errors
- [ ] T051 [P] Update README.md with setup and usage instructions from quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-6)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if capacity allows) or sequentially in priority order
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independently testable
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - Independently testable
- **User Story 4 (P3)**: Can start after Foundational (Phase 2) - Independently testable

### Within Each User Story

- Models (T011) before services (T016)
- Services before CLI commands
- Command handlers before entry point
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel
- Once Foundational completes, all user stories can start in parallel
- All Polish tasks marked [P] can run in parallel

---

## Parallel Execution Examples

### Example 1: Foundational Phase (Tasks T012-T013)

```bash
# Run in parallel - different files, no dependencies:
Task T012: "Implement StorageError exception class at src/services/storage.py"
Task T013: "Implement TaskNotFoundError exception class at src/services/storage.py"
```

### Example 2: User Story 1 CLI Commands (Tasks T020-T021)

```bash
# Run in parallel - different CLI commands:
Task T020: "Implement add command parser in src/cli/commands.py"
Task T023: "Implement list command parser in src/cli/commands.py"
```

### Example 3: User Story 2 Implementation (Tasks T028-T030)

```bash
# Run in parallel - service and CLI separated:
Task T028: "Implement update_task method in src/services/task_service.py"
Task T029: "Implement update command parser in src/cli/commands.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test `todo add` and `todo list` commands
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Polish phase → Final release

### Single Developer Strategy

1. Complete Setup (T001-T010)
2. Complete Foundational (T011-T017)
3. Complete User Story 1 (T018-T027) → Validate
4. Complete User Story 2 (T028-T032) → Validate
5. Complete User Story 3 (T033-T037) → Validate
6. Complete User Story 4 (T038-T043) → Validate
7. Complete Polish (T044-T051) → Final release

---

## Task Summary

| Phase | Task Count | Description |
|-------|------------|-------------|
| Phase 1: Setup | 10 | Project structure and initialization |
| Phase 2: Foundational | 7 | Core models, exceptions, storage layer |
| Phase 3: US1 (P1) | 10 | Add and view tasks |
| Phase 4: US2 (P2) | 5 | Update task information |
| Phase 5: US3 (P2) | 5 | Toggle completion status |
| Phase 6: US4 (P3) | 6 | Delete tasks |
| Phase 7: Polish | 8 | Cross-cutting concerns |
| **Total** | **51** | All implementation tasks |

### Task Count by User Story

- **User Story 1 (P1)**: 10 tasks 🎯 MVP
- **User Story 2 (P2)**: 5 tasks
- **User Story 3 (P2)**: 5 tasks
- **User Story 4 (P3)**: 6 tasks
- **Shared (Setup + Foundational + Polish)**: 25 tasks

### Parallel Tasks (marked with [P])

- Phase 1: 4 parallel tasks (T007-T010)
- Phase 2: 3 parallel tasks (T012-T013, T016)
- Phase 7: 4 parallel tasks (T044-T047, T051)

---

## Success Criteria Validation

After completing all tasks, verify:

- [ ] SC-001: Users can add task and see it in list within 2 seconds
- [ ] SC-002: View task list in under 1 second
- [ ] SC-003: Update task attributes and see changes immediately
- [ ] SC-004: Toggle completion with single command
- [ ] SC-005: 100% task persistence between sessions
- [ ] SC-006: Invalid ID operations show helpful error messages
- [ ] SC-007: Data integrity maintained (no corruption)
- [ ] SC-008: Application handles 1000+ tasks without degradation
- [ ] SC-009: First-time user completes all operations within 5 minutes

---

## Notes

- [P] tasks = different files, no dependencies
- [US1], [US2], [US3], [US4] labels map tasks to specific user stories for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
