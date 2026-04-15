# Phase 3 — Self-Improving Knowledge Base

> **Goal:** The agent can build and maintain its own KB from any source — URLs, local docs, repos.

## Tasks

### 3.1 `ingest_to_kb` Tool

- **Status:** `DONE`
- **Source:** `ai-assets/agent-kb-generator/` (3-layer pattern)
- **Target:** `agents-renan/tools.py`
- **What:**
  - New `@tool` function: `ingest_to_kb(source: str, topic: str) -> str`
  - Accepts URL or local file path
  - URLs: scrapes with BeautifulSoup (replaces old `read_url_and_update_knowledge_base`)
  - Local files: reads directly
  - Splits content into <500-line chunks if needed
  - Writes to `kb/{topic}.md` with proper formatting
  - Auto-updates `kb/KB_INDEX.md` with new entry
  - Returns confirmation with topic name and file path
- **Depends on:** 2.1 (KB structure must exist)

### 3.2 KB Auto-Index

- **Status:** `DONE`
- **Target:** `agents-renan/tools.py` (helper function)
- **What:**
  - After any write to `kb/`, regenerate `KB_INDEX.md`
  - Scans `kb/*.md` files, extracts first heading + first paragraph
  - Builds the index format from `agent-kb-generator/AGENTS.md`:
    ```
    [topic]:{file1,file2,...}
    ```
  - Called automatically by `ingest_to_kb` and `search_knowledge_base` (on write)
- **Depends on:** 3.1

### 3.3 Dynamic System Prompt

- **Status:** `DONE`
- **Target:** `agents-renan/main.py`
- **What:**
  - Modify `load_system_prompt(persona)` to:
    1. Load persona file (`personas/{persona}.txt`)
    2. Load `kb/KB_INDEX.md` if it exists
    3. Concatenate: `persona_prompt + "\n\n## Your Knowledge Base\n" + kb_index`
  - Agent always knows what it knows — no extra tool call needed for discovery
  - KB_INDEX stays small (<2KB) so it doesn't waste context
- **Depends on:** 3.2 (index must auto-update)

## Acceptance Criteria

- [x] Agent can ingest a URL into KB: "Save this article about Kubernetes to my KB"
- [x] Agent can ingest local docs: "Add the architecture guidelines from /path/to/file"
- [x] KB_INDEX.md auto-updates after every ingest
- [x] System prompt always includes current KB index
- [x] Old `read_url_and_update_knowledge_base` replaced by `ingest_to_kb`
