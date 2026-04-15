# Integration Test Results — gemma4

**Date**: 2025-07-24  
**Model**: gemma4 (8.0B, Q4_K_M)  
**Duration**: 464s (~7m44s) for 22 tests  
**Result**: **18/22 passed (82%)**

---

## Passed (18/22)

| Tool | Prompt |
|------|--------|
| read_file | Read the first 10 lines of README.md |
| write_file | Create a file named 'test_integration.txt' with the content 'hello world' |
| edit_file | In the file 'test_integration.txt', replace 'hello' with 'hi' |
| list_directory | List the files in the current directory |
| glob_search | Find all python files in the tests folder |
| grep_search | Search for the word 'pytest' in the tests folder |
| run_shell_command | Run the shell command 'echo integration-test' |
| python_exec | Run a python snippet that calculates the first 5 prime numbers |
| web_search | Search the web for the latest version of LangGraph |
| fetch_url | Fetch the content of https://example.com |
| analyze_code_structure | Analyze the directory structure of the current project |
| git_status | What is the current git status? |
| git_diff | Show me the git diff of my changes |
| git_log | Show me the last 3 git commits |
| git_commit | Commit the file 'test_integration.txt' with the message 'test commit' |
| search_knowledge_base | Search the KB for information about 'architecture' |
| get_datetime | What time is it now in America/New_York? |
| calculator | Calculate the square root of 256 plus 1024 |

## Failed (4/22)

### 1. `ingest_to_kb` — FILTERING BUG (tool not in filtered set)
- **Prompt**: "Save the content of README.md to the knowledge base under the topic 'Project Overview'"
- **Root Cause**: `filter_tools_for_message()` doesn't match this prompt to the `web` category. The prompt says "knowledge base" which triggers `knowledge` category (only `search_knowledge_base`), not `web` (where `ingest_to_kb` lives).
- **Fix**: Either move `ingest_to_kb` to the `knowledge` category in `TOOL_CATEGORIES`, or add "knowledge base" / "save to kb" / "ingest" as signals for the `web` category, or create a dedicated `knowledge` signal that includes both tools.

### 2. `explore_codebase` — MODEL ROUTING (tool present but not selected)
- **Prompt**: "Explore the current codebase and tell me how the tools are organized"
- **Root Cause**: Tool IS in the filtered set (code category matched via "codebase"). But gemma4 chose a different tool (likely `list_directory` or `analyze_code_structure`) instead of `explore_codebase`.
- **Fix**: Make the test prompt more specific, e.g. "Use explore_codebase to scan the current project and explain the tool organization" — or accept that the model may pick an equivalent tool and adjust the test to allow alternatives.

### 3. `draft_professional_message` — FILTERING BUG (tool not in filtered set)
- **Prompt**: "Draft a professional email to Boss about the project progress"
- **Root Cause**: `_INTENT_SIGNALS["comms"]` has keywords `["draft message", "draft email", ...]`. The prompt says "Draft a professional email" — the substring "draft email" should match. But it doesn't because the prompt has "Draft a professional email" (capital D, and "professional" between "draft" and "email"). Substring match for "draft email" fails: `"draft email" in "draft a professional email to boss..."` → **False** (there's "a professional" between draft and email).
- **Fix**: Add "email" as a standalone signal keyword, or change matching to check individual words, or adjust the test prompt to "Draft an email to Boss about the project progress".

### 4. `json_tool` — FILTERING BUG (tool not in filtered set)
- **Prompt**: "Format this JSON string: {'a':1, 'b':2}"
- **Root Cause**: `_INTENT_SIGNALS["utils"]` has `"parse json"`. The prompt says "Format this JSON" — substring "parse json" not in prompt. "JSON" alone isn't a signal keyword.
- **Fix**: Add "json" as a standalone signal keyword for `utils`, or add "format json" to the signals.

---

## Summary of Root Causes

| Issue Type | Count | Tools |
|------------|-------|-------|
| Filtering bug — tool not in filtered set | 3 | ingest_to_kb, draft_professional_message, json_tool |
| Model routing — tool present but not chosen | 1 | explore_codebase |

**Key Insight**: The intent-based filtering in `tools/__init__.py` is too brittle. Substring matching for multi-word phrases fails when the user's phrasing inserts words in between. Single-word signals are more robust.

## Recommended Fixes

1. **`_INTENT_SIGNALS` improvements** in `tools/__init__.py`:
   - `"comms"`: Add `"email"`, `"draft"` as individual keywords
   - `"utils"`: Add `"json"` as a standalone keyword
   - `"knowledge"`: Add `"ingest"`, `"save to kb"`, `"knowledge base"` — or move `ingest_to_kb` to `knowledge` category

2. **`TOOL_CATEGORIES` adjustment**:
   - Move `ingest_to_kb` from `web` to `knowledge` (it's conceptually a KB tool, not a web tool)

3. **Test prompt adjustment for `explore_codebase`**:
   - More explicit prompt, or allow `analyze_code_structure` as an acceptable alternative
