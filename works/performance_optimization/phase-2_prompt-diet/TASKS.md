# Phase 2 — Prompt Diet

## Tasks

### TASK-2.1: Trim system prompt
**File:** `system_prompt.txt`
**Change:** Remove the `### TASK-SPECIFIC SKILLS` section (lines listing each tool by
category) — LangChain already sends the tool names and descriptions. Remove
`### YOUR CAPABILITIES` section — redundant with tool descriptions.
**Target:** < 2,000 chars (currently 4,053)
**Risk:** Low — the removed sections duplicate info already in tool schemas
**Verify:** Agent still selects correct tools. Run test suite.

### TASK-2.2: Lazy-load KB_INDEX
**File:** `main.py` → `load_system_prompt()`
**Change:** Remove the block that reads `kb/KB_INDEX.md` and appends it to the system
prompt. The agent already has the `search_knowledge_base` tool for this.
**Risk:** Medium — agent won't "know" KB topics unless it uses the search tool.
Mitigate by adding a one-line note to system prompt: "Use search_knowledge_base to
find internal documentation."
**Verify:** Ask agent "what do you know about TDD?" — it should use the KB tool.

### TASK-2.3: Shorten tool descriptions
**Files:** All files in `tools/*/`
**Change:** Review each `@tool` decorated function's docstring. Trim to ≤ 100 chars.
Remove examples, parameter restatements, and verbose explanations.
**Risk:** Low — tool descriptions are for the LLM, not the user. Shorter = faster parse.
**Verify:** Agent still selects the correct tool. Run test suite.
