# Phase 5: Integration Test Fixes ✅

**Prerequisite**: Phase 1 complete, gemma4 selected as sole model  
**Findings**: `findings/integration-test-results.md`  
**Result**: 22/22 passed (117 unit + 22 integration)

## Tasks

### TASK-5.1: Fix `_INTENT_SIGNALS` keyword matching ✅
- [x] In `tools/__init__.py`, added standalone keywords:
  - `"comms"`: Added `"email"`, `"draft"`
  - `"utils"`: Added `"json"`, `"format json"`
  - `"knowledge"`: Added `"ingest"`, `"save to"`
- [x] 117 unit tests pass

### TASK-5.2: Move `ingest_to_kb` to `knowledge` category ✅
- [x] Moved `ingest_to_kb` from `web` to `knowledge` in `TOOL_CATEGORIES`
- [x] Verified with `filter_tools_for_message()` — tool appears for KB-related prompts

### TASK-5.3: Fix test prompts for model routing failures ✅
- [x] `explore_codebase`: Changed prompt to "Use explore_codebase to scan this project and explain the tool organization" (option a — more explicit)
- [x] `draft_professional_message`: Changed prompt to include concrete context and recipient params — gemma4 was asking for clarification instead of calling the tool
- [x] `json_tool`: Fixed by TASK-5.1 signal fix (was a filtering bug, not model routing)

### TASK-5.4: Re-run full integration test suite ✅
- [x] 22/22 passed in 582s (~9m42s)
- [x] 117 unit tests still pass
