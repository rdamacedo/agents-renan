# Phase 1 — Quick Wins

## Tasks

### TASK-1.1: Lower num_ctx from 8192 → 4096
**File:** `main.py`
**Change:** In `create_agent()`, change `num_ctx=8192` → `num_ctx=4096`
**Risk:** Low — system prompt + tools + typical conversation fits in 4096 tokens.
Long conversations will get oldest messages truncated (acceptable).
**Verify:** Run bench.py, confirm cold-start < 5s

### TASK-1.2: Set keep_alive to 30 minutes
**File:** `main.py`
**Change:** Add `keep_alive="30m"` parameter to `ChatOllama()` constructor
**Risk:** None — model stays in RAM longer, uses no extra resources while idle
**Verify:** `ollama ps` shows model still loaded after 10 minutes of inactivity

### TASK-1.3: Pre-warm the model in start.sh
**File:** `start.sh`
**Change:** After Chainlit starts (background), send a dummy request to Ollama:
```bash
sleep 2
curl -s http://localhost:11434/api/generate \
  -d '{"model":"llama3.2:latest","prompt":"hi","stream":false,"options":{"num_ctx":4096},"keep_alive":"30m"}' \
  > /dev/null &
```
**Risk:** None — fire-and-forget warmup
**Verify:** First user message responds in < 3s

### TASK-1.4: Set num_predict cap
**File:** `main.py`
**Change:** Add `num_predict=1024` parameter to `ChatOllama()` constructor
**Risk:** Very low — agent rarely generates > 500 tokens per turn. 1024 is generous.
**Verify:** Agent still produces full answers; no truncation on normal tasks
