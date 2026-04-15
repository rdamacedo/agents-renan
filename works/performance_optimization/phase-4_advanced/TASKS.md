# Phase 4 — Advanced Optimizations

**Status:** DONE ✅

## Tasks

### TASK-4.1: Tool filtering by context ✅
**Files:** `tools/__init__.py`, `ui.py`
**Done:** Added `TOOL_CATEGORIES`, `_INTENT_SIGNALS`, and `filter_tools_for_message()`
to tools/__init__.py. `on_message` in ui.py now filters tools per-message — when a
specific domain is detected (jira, git, web, etc.), only those tools + core
(filesystem + knowledge) are sent to the agent. Falls back to all tools when
intent is ambiguous. Cached full agent is reused when no filtering applies.
6 new tests in test_discovery.py.

### TASK-4.2: Quantization strategy ✅
**Done:** N/A — Ollama default tags are already Q4_K_M quantized. Added comment
to MODELS dict noting this and recommending ≤8B models for speed.

### TASK-4.3: Prompt caching / prefix sharing ✅
**File:** `main.py`
**Done:** KB topic names are now computed once at module import time (`_kb_topic_suffix`)
instead of on every `load_system_prompt()` call. This makes the system prompt 100%
deterministic across calls, enabling Ollama's KV cache prefix sharing between
consecutive requests.
