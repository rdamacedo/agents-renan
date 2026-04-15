# Solution: On-Demand Tool Loading Architecture

**Date implemented:** 2025-07-21  
**Files changed:** `tools/__init__.py`, `ui.py`, `tests/test_discovery.py`, `tests/test_integration.py`

---

## Problem

28 tools discovered at startup → all bound to every agent → mistral:7b breaks with >5 tools.

## Solution Architecture

### 1. Intent-Based Tool Filtering (`tools/__init__.py`)

Each user message is analyzed for intent keywords, and only relevant tools are selected:

```
MAX_TOOLS = 12
CORE_TOOLS = {list_directory, read_file, write_file, grep_search, search_knowledge_base, run_shell_command}
```

**8 intent categories:**
- filesystem: file operations, directory listing
- code: code analysis, git operations  
- shell: command execution, python
- web: search, fetch, URLs
- knowledge: KB search, documentation
- comms: messages, emails, drafts
- planning: plans, tasks, organize
- utils: calculate, datetime, JSON

**Algorithm:**
1. Match user message against category keywords
2. Collect tools from matched categories + always include CORE_TOOLS
3. If over MAX_TOOLS, round-robin across categories to stay under cap
4. If nothing matched, return CORE_TOOLS only (6 tools)

### 2. Per-Message Agent Rebuild (`ui.py`)

```python
# Before: one agent built at startup with all 28 tools
# After: fresh agent per message with filtered tools + shared checkpointer

filtered = filter_tools_for_message(user_message, all_tools)
agent = create_agent(persona, model, filtered, checkpointer=shared_checkpointer)
```

The `MemorySaver` checkpointer is shared across rebuilds so conversation history persists.

### 3. Signal Tightening

Removed overly broad match signals that caused wrong categories:
- ❌ `"list "` → matched "list the last 3 commits"
- ❌ `"read "` → matched "read the git log"  
- ❌ `"search "` → matched everything
- ✓ `"read file"` → specific enough
- ✓ `"write file"` → specific enough

## Test Coverage

- `test_discovery.py`: Tests MAX_TOOLS cap, category matching, core tools always present
- `test_integration.py`: Uses `filter_tools_for_message()` per prompt instead of all tools
- 117 unit tests pass

## Known Limitations

1. If filtering picks wrong tools, model has no way to request more
2. Ambiguous messages (e.g., "help me") get only CORE_TOOLS
3. Multi-intent messages (e.g., "read the file and search the web") may not pick up all categories
