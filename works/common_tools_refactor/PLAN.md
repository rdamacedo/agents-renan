# Common Tools Refactor — Plan

> **Goal**: Turn the monolithic `tools.py` into a modular `tools/` package where each tool is a standalone `.py` file. Adding a new tool = drop a file into the right folder. Auto-discovery registers it with zero boilerplate in `main.py` or `ui.py`.

## Current State

Single `tools.py` (400 lines) with 7 tools + 2 internal helpers, all mixed together:
- `run_shell_command`, `fetch_url`, `ingest_to_kb`, `analyze_code_structure`, `draft_professional_message`, `search_knowledge_base`, `explore_codebase`
- Internal: `_kb_dir()`, `_rebuild_kb_index()`

## Target State

```
tools/
    __init__.py              # Auto-discovers all tools from subfolders
    _helpers.py              # Shared helpers (_kb_dir, _rebuild_kb_index, etc.)
    shell/
        run_shell.py         # run_shell_command (existing)
        python_exec.py       # NEW — execute Python snippets safely
    filesystem/
        read_file.py         # NEW — read file with line range
        write_file.py        # NEW — create/overwrite files
        edit_file.py         # NEW — str_replace surgical edit
        list_directory.py    # NEW — list folder contents
        glob_search.py       # NEW — find files by pattern
        grep_search.py       # NEW — regex search in files
    web/
        fetch_url.py         # fetch_url (existing)
        web_search.py        # NEW — DuckDuckGo search (no API key)
        ingest_to_kb.py      # ingest_to_kb (existing, moved)
    code/
        explore_codebase.py  # explore_codebase (existing, moved)
        analyze_structure.py # analyze_code_structure (existing, moved)
        git_tools.py         # NEW — git status, diff, log, commit
    knowledge/
        search_kb.py         # search_knowledge_base (existing, moved)
    comms/
        draft_message.py     # draft_professional_message (existing, moved)
    utils/
        datetime_tool.py     # NEW — current date/time
        calculator.py        # NEW — math eval
        json_tool.py         # NEW — pretty-print / validate JSON
```

## Phases

### Phase 1 — Restructure into `tools/` package (no new tools)
Move existing tools into the folder layout. Create `__init__.py` with auto-discovery. Update `main.py`, `ui.py` imports. Verify everything still works.

### Phase 2 — Tier 1 new tools (filesystem + shell)
Add the essential tools every coding agent needs: `read_file`, `write_file`, `edit_file`, `list_directory`, `glob_search`, `grep_search`, `python_exec`. All stdlib, no new deps.

### Phase 3 — Tier 2 new tools (web search + git)
Add `web_search` (DuckDuckGo), `git_status`, `git_diff`, `git_log`, `git_commit`. Deps: `duckduckgo-search`, `gitpython`.

### Phase 4 — Tier 3 nice-to-haves (utils + data)
Add `datetime_tool`, `calculator`, `json_tool`. All stdlib. Optional: `pdf_read` if user wants it.

## Auto-Discovery Design

```python
# tools/__init__.py
import importlib, pkgutil, pathlib
from langchain_core.tools import BaseTool

def discover_tools() -> list[BaseTool]:
    """Walk tools/*/*.py, import each, collect objects decorated with @tool."""
    tools = []
    pkg_dir = pathlib.Path(__file__).parent
    for subfolder in sorted(pkg_dir.iterdir()):
        if not subfolder.is_dir() or subfolder.name.startswith("_"):
            continue
        for mod_info in pkgutil.iter_modules([str(subfolder)]):
            module = importlib.import_module(f"tools.{subfolder.name}.{mod_info.name}")
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if isinstance(attr, BaseTool):
                    tools.append(attr)
    return tools
```

This means `main.py` and `ui.py` just call `from tools import discover_tools` and get all tools automatically. Adding a new tool = create a `.py` file with `@tool` in any subfolder.

## Constraints
- Keep backward compatibility — existing agent behavior must not change
- Each tool file is self-contained (own imports, no cross-tool deps except `_helpers.py`)
- Tools must work without API keys unless explicitly noted
- No heavy deps (Playwright, tree-sitter) unless user opts in

## Status
- [x] Phase 1 — Restructure
- [x] Phase 2 — Tier 1 tools
- [x] Phase 3 — Tier 2 tools
- [x] Phase 4 — Tier 3 tools
