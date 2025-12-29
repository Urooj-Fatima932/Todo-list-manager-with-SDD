<!--
Sync Impact Report:
Version change: Template → 1.0.0 (Initial Constitution)
Modified principles: N/A (initial creation)
Added sections:
  - PROJECT MISSION
  - CORE OPERATING PRINCIPLES (4 principles)
  - EVOLUTIONARY ROADMAP & TECH STACK (5 phases)
  - TECHNICAL STANDARDS (4 standards)
  - GUARDRAILS & CONSTRAINTS (3 constraints)
  - DEFINITION OF DONE (3 criteria)
  - Governance
Removed sections: N/A
Templates requiring updates:
  ✅ .specify/templates/plan-template.md - Verified compatibility
  ✅ .specify/templates/spec-template.md - Verified compatibility
  ✅ .specify/templates/tasks-template.md - Verified compatibility
Follow-up TODOs: None
-->

# Evolution of Todo Project Constitution

## 1. PROJECT MISSION

To build a scalable, AI-integrated Todo application through a 5-phase evolution, moving from a basic CRUD API to a Cloud-Native, AI-powered conversational agent using Spec-Driven Development (SDD).

**Rationale**: This mission establishes the project's purpose and scope, defining a clear evolutionary path from simple to sophisticated, with AI and cloud-native capabilities as the ultimate goal.

## 2. CORE OPERATING PRINCIPLES

### Principle I: Spec-Driven Only

**Rule**: No code may be written by any agent until the Specify and Plan files are approved and a Task ID is assigned.

**Rationale**: This principle ensures that all development work is grounded in documented requirements and architecture, preventing ad-hoc coding and maintaining traceability from specification to implementation.

### Principle II: No Vibe Coding

**Rule**: If the generated code is incorrect, the agent MUST fix the Specification/Plan, not just the code.

**Rationale**: When implementation reveals specification errors, the root cause is in the design documents. Fixing only the code creates divergence between documentation and reality, undermining the spec-driven approach.

### Principle III: Architectural Integrity

**Rule**: The developer acts as the Architect (Reviewer); the AI acts as the Implementer (Builder).

**Rationale**: This division of responsibility ensures human oversight of architectural decisions while leveraging AI for implementation efficiency. The developer maintains design authority and quality control.

### Principle IV: Sequential Phasing

**Rule**: Implementation MUST follow the Phase order. Do NOT introduce Phase III (AI) or Phase IV (Cloud) dependencies into Phase I tasks.

**Rationale**: Sequential phasing prevents premature complexity and ensures each phase delivers a working increment. Dependencies from future phases violate isolation and make earlier phases undeployable independently.

## 3. EVOLUTIONARY ROADMAP & TECH STACK

### Phase I: Basic CRUD

**Features**: Add, Delete, Update, List, Toggle

**Technology**: FastAPI, SQLite

**Purpose**: Establish core functionality with minimal dependencies and local-first data persistence.

### Phase II: Intermediate Organization

**Features**: Priorities, Tags, Search, Sort

**Technology**: FastAPI, PostgreSQL

**Purpose**: Add organizational capabilities and migrate to production-grade database for scalability.

### Phase III: Intelligent Interface

**Features**: Natural Language UI

**Technology**: OpenAI Agents SDK, Official MCP SDK, OpenAI Chatkit

**Purpose**: Enable conversational interaction with the Todo list through AI-powered natural language understanding.

### Phase IV: Cloud Native - Local Orchestration

**Features**: Containerization, Local Kubernetes

**Technology**: Docker, Minikube

**Purpose**: Prepare for production deployment by containerizing services and validating orchestration locally.

### Phase V: Production Deployment

**Features**: Cloud Deployment

**Technology**: DigitalOcean Kubernetes (DOKS), Helm

**Purpose**: Deploy to production cloud infrastructure with proper orchestration and deployment automation.

## 4. TECHNICAL STANDARDS

### Standard I: API Protocol

**Requirement**: RESTful endpoints using FastAPI.

**Rationale**: FastAPI provides modern Python async capabilities, automatic OpenAPI documentation, and excellent performance for REST APIs.

### Standard II: AI Interface Design

**Requirement**: The chatbot MUST manage the Todo list via the MCP server. It MUST be "Action-Oriented" (capable of rescheduling/updating), not just "Information-Oriented."

**Rationale**: An AI assistant that can only read data provides limited value. Action-oriented capabilities enable users to naturally delegate task management through conversation.

### Standard III: Code Quality

**Requirement**: Strict Pydantic v2 validation and PEP 8 compliance.

**Rationale**: Pydantic v2 provides robust data validation and type safety. PEP 8 compliance ensures consistent, readable Python code across the project.

### Standard IV: Cross-Origin Resource Sharing

**Requirement**: Enable CORSMiddleware for all phases.

**Rationale**: CORS support is essential for frontend-backend integration and development workflows, especially when frontend and backend run on different ports.

## 5. GUARDRAILS & CONSTRAINTS

### Constraint I: No Task, No Code

**Rule**: Every PR/code change MUST reference a Task ID from tasks.md.

**Rationale**: Traceability from code changes back to specification ensures all work is intentional, reviewed, and aligned with project goals. Prevents scope creep and undocumented changes.

### Constraint II: Database Migration Strategy

**Rule**: Ensure data persistence strategy is defined before switching from SQLite to PostgreSQL in Phase II.

**Rationale**: Database migrations without a defined strategy risk data loss. A documented migration plan protects existing user data during the Phase I → Phase II transition.

### Constraint III: Cloud Native Manifests

**Rule**: All deployment manifests MUST be generated and stored in a `/k8s` directory starting from Phase IV.

**Rationale**: Infrastructure-as-code is essential for reproducible deployments. Storing manifests in version control enables review, rollback, and collaboration on deployment configurations.

## 6. DEFINITION OF DONE

A feature is complete only when ALL of the following criteria are met:

1. **Specification Compliance**: It meets all Acceptance Criteria in the feature specification (spec.md).

2. **Architectural Alignment**: It aligns with the architecture defined in the implementation plan (plan.md).

3. **Environment Verification**: It has been verified through testing in the current environment (Local, Minikube, or DOKS depending on phase).

**Rationale**: These three criteria ensure completeness (meets requirements), correctness (follows design), and deployability (works in target environment). All three must be satisfied before marking work complete.

## Governance

### Amendment Process

1. Proposed changes MUST be documented with rationale
2. Changes affecting multiple phases require impact analysis
3. Version increment follows semantic versioning (MAJOR.MINOR.PATCH)
4. Constitution supersedes conflicting guidance in other documents

### Version Policy

- **MAJOR**: Backward incompatible governance/principle removals or redefinitions
- **MINOR**: New principle/section added or materially expanded guidance
- **PATCH**: Clarifications, wording, typo fixes, non-semantic refinements

### Compliance

- All PRs and code reviews MUST verify compliance with constitutional principles
- Violations require either specification updates or documented exceptions
- The constitution is the authoritative reference for resolving conflicts between documents

### Runtime Guidance

For day-to-day development guidance and AI agent instructions, refer to `CLAUDE.md` or equivalent agent-specific files. The constitution defines **what** and **why**; agent files define **how**.

---

**Version**: 1.0.0 | **Ratified**: 2025-12-27 | **Last Amended**: 2025-12-27
