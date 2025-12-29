# AGENTS.md - Evolution of Todo Project

## **Purpose**
This project follows a strict **5-Phase Evolution** of a Todo application. Every feature must be implemented using the **Spec-Driven Development (SDD)** cycle. No code is to be written until the specification is approved.

**The Golden Rule:** Agents are strictly prohibited from writing manual code. You must refine the specification files until the generated output meets the Acceptance Criteria.

---

## **Project Evolution Phases**

| Phase | Title | Core Focus | Tech Stack |
| :--- | :--- | :--- | :--- |
| **I** | **Basic** | CRUD (Add, Delete, Update, List, Toggle) | FastAPI, SQLite |
| **II** | **Intermediate** | Organization (Priorities, Tags, Search, Sort) | FastAPI, PostgreSQL |
| **III** | **Intelligent** | Natural Language & MCP Integration | OpenAI Agents SDK, Official MCP SDK |
| **IV** | **Cloud Native** | Local Orchestration | Docker, Minikube, OpenAI Chatkit |
| **V** | **Production** | Cloud Deployment | DigitalOcean Kubernetes (DOKS), Helm |

---

## **How Agents Must Work (The SDD Loop)**

Every agent (Claude Code, Gemini, etc.) MUST obey this sequence for every feature:

1. **Constitution** (.claude/speckit.constitution): Define WHY and the Phase constraints.
2. **Specify** (.claude/speckit.specify): Define WHAT (User journeys, Requirements, Acceptance Criteria).
3. **Plan** (.claude/speckit.plan): Define HOW (API schemas, DB models, MCP Tool definitions).
4. **Tasks** (.claude/speckit.tasks): Break into atomic, testable work units with IDs (e.g., T-001).
5. **Implement**: Write code ONLY after the above are complete. Reference Task IDs in comments.

---

## **Core Deliverables & Constraints**

### **1. Spec-Driven Implementation**
* You must implement all 5 Phases.
* **Constraint:** You cannot write code manually. You must refine the Spec until the agent generates the correct output.

### **2. Integrated AI Chatbot (Phases III-V)**
* Use **OpenAI Chatkit**, **OpenAI Agents SDK**, and **Official MCP SDK**.
* The bot must manage the Todo list via natural language (e.g., "Reschedule my morning meetings to 2 PM").
* Architecture must involve an MCP Server exposing Todo CRUD as tools.



### **3. Cloud Native Deployment (Phases IV-V)**
* **Local:** Deploy on Minikube.
* **Cloud:** Deploy on DigitalOcean Kubernetes (DOKS).

---

## **Agent Failure Modes (Prohibited Behaviors)**
* **No "Vibe Coding":** Do not start main.py until speckit.plan is updated.
* **No Scope Creep:** Do not add Phase II features while the project is in Phase I.
* **No Manual Overrides:** If the code is wrong, the agent must fix the **SPEC**, not just the code.
* **Instruction Strictness:** If a task is not in speckit.tasks, do not implement it.

---

## **Standard Operating Procedure (SOP)**
Before starting any implementation work, the agent must:
1. Read AGENTS.md (this file).
2. Confirm the current **Phase** of the project.
3. Verify that the **Specify** and **Plan** files are updated for the current task.
