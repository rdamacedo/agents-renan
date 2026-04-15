# Phase 1 — Restructure into `tools/` package

> Move existing tools into modular folder layout. Zero new functionality — just reorganization + auto-discovery.

## Tasks

- [ ] **1.1** Create `tools/` directory structure: `__init__.py`, `_helpers.py`, subfolders (`shell/`, `web/`, `code/`, `knowledge/`, `comms/`)
- [ ] **1.2** Move `_kb_dir()` and `_rebuild_kb_index()` to `tools/_helpers.py`
- [ ] **1.3** Move `run_shell_command` → `tools/shell/run_shell.py`
- [ ] **1.4** Move `fetch_url` → `tools/web/fetch_url.py`
- [ ] **1.5** Move `ingest_to_kb` → `tools/web/ingest_to_kb.py` (imports `_helpers`)
- [ ] **1.6** Move `explore_codebase` → `tools/code/explore_codebase.py`
- [ ] **1.7** Move `analyze_code_structure` → `tools/code/analyze_structure.py`
- [ ] **1.8** Move `search_knowledge_base` → `tools/knowledge/search_kb.py` (imports `_helpers`)
- [ ] **1.9** Move `draft_professional_message` → `tools/comms/draft_message.py`
- [ ] **1.10** Implement `discover_tools()` in `tools/__init__.py` — walks subfolders, collects `@tool`-decorated objects
- [ ] **1.11** Update `main.py` — replace individual imports with `from tools import discover_tools`
- [ ] **1.12** Update `ui.py` — replace individual imports with `from tools import discover_tools`; `base_tools = discover_tools()`
- [ ] **1.13** Delete old `tools.py` (after verification)
- [ ] **1.14** Smoke test — start Chainlit, verify all existing tools work

## Acceptance
- `chainlit run ui.py` starts without errors
- All 7 existing tools appear in agent's tool list
- Agent can call each tool correctly
- Adding a new `.py` file with `@tool` to any subfolder auto-registers it (test with a dummy)
