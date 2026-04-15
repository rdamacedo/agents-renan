# Phase 2 — Skills & Knowledge Base

> **Goal:** Translate `opencode-config/` orchestration and `projectcore/` guidelines into real tools the agent can use.

## Tasks

### 2.1 Local Knowledge Base (3-Layer)

- **Status:** `DONE`
- **Source:** `ai-assets/agent-kb-generator/AGENTS.md` (structure), `ai-assets/projectcore/core-guidelines/` (content)
- **Target:** `agents-renan/kb/`
- **What:**
  - **Layer 1 — `KB_INDEX.md`:** Compressed index always injected into system prompt. Maps topics → files.
  - **Layer 2 — Topic files:** Condensed from projectcore guidelines, <500 lines each:
    - `kb/architecture.md` — Hexagonal arch rules, layer access matrix, DDD patterns
    - `kb/code-guidelines.md` — SOLID, naming, CQS, error handling, logging
    - `kb/tdd-workflow.md` — Red-green-refactor, feature/bug/enhancement workflows
  - **Layer 3 — Source:** Original `projectcore/` files (not copied, referenced by path)
- **Pattern:** Passive context (Layer 1 always loaded) > active retrieval. Based on Vercel research: 100% vs 79% accuracy.

### 2.2 `search_knowledge_base` Tool

- **Status:** `DONE`
- **Target:** `agents-renan/tools.py`
- **What:**
  - New `@tool` function: `search_knowledge_base(topic: str) -> str`
  - Reads `kb/KB_INDEX.md`, fuzzy-matches topic to a file
  - Reads and returns the matched KB file content
  - Pure local file I/O — no vector DB, no embeddings
- **Depends on:** 2.1 (KB must exist)

### 2.3 `explore_codebase` Tool

- **Status:** `DONE`
- **Source:** `ai-assets/opencode-config/agents/explore.md` (pattern)
- **Target:** `agents-renan/tools.py`
- **What:**
  - New `@tool` function: `explore_codebase(path: str, question: str) -> str`
  - Follows explore agent pattern: broad scan → smart grep → selective read
  - Uses `find` for structure, `grep` for patterns, reads key files
  - Returns structured output: Answer, Key Files (with line numbers), Notes
  - Read-only — never modifies files
- **Depends on:** Nothing

### 2.4 Planner Persona

- **Status:** `DONE`
- **Source:** `ai-assets/opencode-config/agents/planner.md` (pattern)
- **Target:** `agents-renan/personas/planner.txt`
- **What:**
  - Creates implementation plans and saves them to `plans/` directory
  - Tracks progress across sessions by reading/updating plan files
  - Uses `search_knowledge_base` to ground plans in team guidelines
  - Structured output: numbered steps, dependencies, acceptance criteria
  - Can be delegated to by the main agent via subagent tool
- **Depends on:** 2.1, 2.2 (needs KB access)

### 2.5 Cost-Aware Model Routing

- **Status:** `DONE`
- **Source:** `ai-assets/opencode-config/agents/build.md` (delegation rules)
- **Target:** `agents-renan/main.py`, `agents-renan/ui.py`
- **What:**
  - Each persona maps to a preferred model tier:
    - `default` → cheap (`llama3.2:latest`) — shell, git, mechanical tasks
    - `secretary` → cheap (`llama3.2:latest`) — drafting, summarizing
    - `software_architect` → expensive (`qwen2.5-coder:7b`) — design reasoning
    - `planner` → expensive (`qwen2.5-coder:7b`) — planning, KB queries
  - Settings panel gets a "Model Strategy" toggle: `Manual` (pick model) vs `Auto` (persona decides)
  - Subagent delegation uses cheap model for exploration, expensive for synthesis
- **Depends on:** 2.4 (planner persona)

## Acceptance Criteria

- [x] `kb/` directory exists with KB_INDEX.md + 3 topic files
- [x] Agent can answer "what are our architecture guidelines?" from KB
- [x] Agent can explore any codebase and return structured findings
- [x] Planner persona creates/updates plan files in `plans/`
- [x] Auto model routing uses cheap model for shell, expensive for reasoning
