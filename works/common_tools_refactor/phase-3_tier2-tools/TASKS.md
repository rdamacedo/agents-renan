# Phase 3 — Tier 2 Tools (Web Search + Git)

> Add web search (free, no API key) and git operations. New deps: `duckduckgo-search`, `gitpython`.

## Tasks

- [ ] **3.1** `pip install duckduckgo-search gitpython` + add to `requirements.txt`
- [ ] **3.2** `tools/web/web_search.py` — Search the web via DuckDuckGo. Returns top N results with title, URL, snippet. No API key needed.
- [ ] **3.3** `tools/code/git_status.py` — Show `git status` of a repo (staged, unstaged, untracked).
- [ ] **3.4** `tools/code/git_diff.py` — Show `git diff` (working tree or between refs). Truncate large diffs.
- [ ] **3.5** `tools/code/git_log.py` — Show recent commits (`--oneline`, configurable count).
- [ ] **3.6** `tools/code/git_commit.py` — Stage files and commit with a message. Safety: requires explicit file paths (no `git add .`).
- [ ] **3.7** Update system prompt — mention web search and git capabilities
- [ ] **3.8** Smoke test — search the web, check git status, view diffs

## Acceptance
- Agent can search the web and return results without any API key
- Agent can check repo status, view diffs, read commit history
- Agent can commit specific files with a message
- `git_commit` refuses to `git add .` or `git add -A` (safety guard)
