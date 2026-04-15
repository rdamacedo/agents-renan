# Phase 2 — Tier 1 Tools (Filesystem + Shell)

> Add the essential tools every coding agent needs. All stdlib — no new pip dependencies.

## Tasks

- [ ] **2.1** `tools/filesystem/read_file.py` — Read file content with optional `start_line`/`end_line` range. Returns content with line numbers.
- [ ] **2.2** `tools/filesystem/write_file.py` — Create or overwrite a file. Creates parent dirs if needed.
- [ ] **2.3** `tools/filesystem/edit_file.py` — `str_replace` pattern: takes `file_path`, `old_string`, `new_string`. Replaces exactly one occurrence. Fails loudly if 0 or 2+ matches.
- [ ] **2.4** `tools/filesystem/list_directory.py` — List contents of a directory (files and folders). Supports depth limit.
- [ ] **2.5** `tools/filesystem/glob_search.py` — Find files matching a glob pattern (e.g. `**/*.py`). Returns list of relative paths.
- [ ] **2.6** `tools/filesystem/grep_search.py` — Regex search across files in a directory. Returns file:line:match. Limits results.
- [ ] **2.7** `tools/shell/python_exec.py` — Execute a Python code snippet in a subprocess. Captures stdout/stderr. Timeout 30s.
- [ ] **2.8** Verify auto-discovery picks up all new tools without import changes
- [ ] **2.9** Smoke test — ask agent to read, edit, write files via the new tools

## Acceptance
- Agent can read a file with line ranges
- Agent can create a new file and edit an existing file surgically
- Agent can search for files by name pattern and content pattern
- Agent can run Python snippets directly
- All tools auto-discovered (no manual import needed)

## Notes
- `edit_file` is the most impactful tool — it's what Claude Code and Cursor use for code changes
- `grep_search` should cap at ~50 results and use `re` module, not shell `grep`
- `python_exec` should run in subprocess (not `exec()`) for safety
