# Phase 4 — Tier 3 Tools (Utilities + Data)

> Small, practical utility tools. All stdlib — no new deps.

## Tasks

- [ ] **4.1** `tools/utils/datetime_tool.py` — Return current date/time in configurable timezone. Also supports date arithmetic ("3 days from now").
- [ ] **4.2** `tools/utils/calculator.py` — Safely evaluate math expressions. Use `ast.literal_eval` or restricted eval (no imports/exec). Supports basic arithmetic + common math functions.
- [ ] **4.3** `tools/utils/json_tool.py` — Pretty-print, validate, or query JSON. Accepts raw JSON string or file path. Supports JMESPath-style queries.
- [ ] **4.4** (Optional) `tools/utils/hash_tool.py` — Compute MD5/SHA256 of a string or file.
- [ ] **4.5** (Optional) `tools/utils/base64_tool.py` — Encode/decode base64.
- [ ] **4.6** Smoke test — ask agent to do math, check time, format JSON
- [ ] **4.7** Update README.md with full tool catalog

## Acceptance
- Agent can answer "what time is it?" without hallucinating
- Agent can do math correctly instead of guessing
- Agent can format and query JSON data
- README lists all available tools with descriptions
