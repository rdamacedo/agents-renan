# Performance Optimization Plan

## Problem Statement
The agent feels slow — even with the lightest model (llama3.2, 3B params).
Every interaction takes 10–30s before the user sees a response.

## Benchmark Results (M4 MacBook Pro, 24 GB)

| Metric | Value |
|--------|-------|
| Hardware | Apple M4, 10 cores, 24 GB unified memory |
| llama3.2 inference speed | **67 tokens/sec** (fast!) |
| Actual token generation | 0.04–0.08s for short answers |
| **Total wall time per request** | **10–25s** |

### Where the time goes

```
Cold model load / KV cache realloc:  10-25s  ← THE BOTTLENECK
Prompt evaluation (~5500 tokens):     0.08s
Token generation:                     0.04s
Tool execution:                       0.1-2s
                                    ─────────
Perceived latency:                   ~10-27s
```

**The LLM is fast. The overhead is model loading, context window allocation, and prompt bloat.**

## Root Causes Identified

### 1. KV Cache Reallocation (CRITICAL — ~10-25s per switch)
- `num_ctx=8192` is set in `create_agent()` — every time a different context size is
  requested or the model is swapped, Ollama reallocates the KV cache (~10-25s)
- Two models loaded simultaneously (`llama3.2` 3.4GB + `qwen2.5-coder` 5.3GB = 8.7GB)
- When the agent delegates to a sub-agent with a different model, it triggers a full reload

### 2. System Prompt + Tool Definitions = ~5,451 tokens (BLOATED)
- System prompt: **4,053 chars** (~1,000 tokens)
- KB_INDEX injected EVERY call: **1,956 chars** (~500 tokens)
- 28 tool definitions + schemas: **15,806 chars** (~3,951 tokens)
- Before the user says a single word, **~5,451 tokens** are consumed
- Each ReAct loop iteration re-sends the full message history + all tool defs

### 3. Sub-agents Created Fresh Every Call
- `call_subagent_func()` in `ui.py` calls `create_agent()` on every delegation
- Creates a new LLM client, re-parses the prompt, and may trigger context reallocation
- If the sub-agent uses a different model → full model swap overhead

### 4. No Model Pre-warming
- `start.sh` doesn't pre-warm the model after launch
- First user message pays the full cold-start cost
- `keep_alive` not set explicitly — defaults to 5 minutes, then model unloads

### 5. No `num_predict` Limit
- Agent can generate unlimited tokens per turn
- A verbose response burns time that could be avoided

---

## Optimization Plan

### Phase 1: Quick Wins (estimated impact: 50-70% latency reduction)
> Changes that are safe, backwards-compatible, and immediately impactful.

- [ ] **1.1 — Lower `num_ctx` from 8192 → 4096**
  - System prompt + tools + user input = ~5,451 tokens fits in 4096 with LangChain's
    internal truncation handling; real tool-call conversations rarely exceed 3,500 tokens
  - *If* a conversation runs long, LangChain truncates the oldest messages (acceptable)
  - Expected saving: **5-15s per cold start** (less KV cache to allocate)

- [ ] **1.2 — Set `keep_alive` to 30 minutes**
  - Add `keep_alive="30m"` to `ChatOllama()` in `create_agent()`
  - Prevents the model from unloading between interactions
  - Expected saving: **eliminates cold-start on subsequent messages**

- [ ] **1.3 — Pre-warm the model in `start.sh`**
  - After `chainlit run`, send a dummy request to Ollama to load the default model
  - `curl -s http://localhost:11434/api/generate -d '{"model":"llama3.2:latest","prompt":"hi","stream":false,"options":{"num_ctx":4096},"keep_alive":"30m"}' > /dev/null &`
  - Expected saving: **first user message is fast instead of 10-25s**

- [ ] **1.4 — Set `num_predict` to a reasonable cap**
  - Add `num_predict=1024` to `ChatOllama()` — prevents runaway generation
  - Agent rarely needs > 500 tokens per turn; 1024 is a safe cap
  - Expected saving: **prevents occasional 30s+ verbose responses**

### Phase 2: Prompt Diet (estimated impact: 20-30% further improvement)
> Reduce the token count the LLM must process on every turn.

- [ ] **2.1 — Trim system prompt**
  - Current: 4,053 chars with duplicated tool lists (TASK-SPECIFIC SKILLS repeats what
    the tool descriptions already say)
  - Remove the entire `### TASK-SPECIFIC SKILLS` section — LangChain already injects
    tool names + descriptions
  - Remove `### YOUR CAPABILITIES` — only needed when user explicitly asks
  - Target: **< 2,000 chars** (cut ~50%)

- [ ] **2.2 — Lazy-load KB_INDEX**
  - Stop injecting KB_INDEX into every system prompt
  - The agent already has `search_knowledge_base` tool — let it use that
  - Remove the `load_system_prompt()` KB_INDEX injection block
  - Expected saving: **~500 fewer tokens per turn**

- [ ] **2.3 — Shorten tool descriptions**
  - Review each tool's `description` — remove examples and redundant text
  - Target: each tool description ≤ 100 chars
  - Expected saving: **~1,000-2,000 fewer tokens per turn**

### Phase 3: Architecture Optimizations (estimated impact: major UX improvement)
> Structural changes to how models and sub-agents are managed.

- [ ] **3.1 — Single-model strategy by default**
  - Set `OLLAMA_MAX_LOADED_MODELS=1` in `.env` / `start.sh`
  - Prevents two models fighting for memory (currently 8.7GB for both)
  - Sub-agents should use the SAME model as the parent to avoid swaps

- [ ] **3.2 — Cache sub-agent instances**
  - Instead of `create_agent()` on every tool call, create sub-agents once in `setup_agent()`
  - Store them in `cl.user_session` and reuse
  - Expected saving: **eliminates redundant LLM client creation**

- [ ] **3.3 — Add a benchmark script**
  - Create `bench.py` that measures end-to-end latency for common operations:
    - Simple question (no tools)
    - Single tool call (e.g. `read_file`)
    - Multi-step tool chain (e.g. git status → edit → commit)
  - Run before/after each optimization to verify gains

### Phase 4: Advanced (optional, for further gains)
> Only pursue if Phase 1-3 aren't sufficient.

- [ ] **4.1 — Tool filtering by context**
  - Instead of sending all 28 tools every call, classify the user's message and only
    send relevant tools (e.g., git question → only git tools + shell)
  - Fewer tool definitions = smaller prompt = faster prompt eval

- [ ] **4.2 — Quantization strategy**
  - For large models (deepseek-coder-v2, phi4), use Q4_K_M quantization
  - `ollama pull model:q4_K_M` — smaller, faster, minimal quality loss

- [ ] **4.3 — Prompt caching / prefix sharing**
  - Ollama supports prompt prefix caching — if the system prompt is the same across
    requests, the KV cache for those tokens is reused
  - Ensure the system prompt is IDENTICAL byte-for-byte across calls (no dynamic content)
  - This is WHY removing KB_INDEX injection (Phase 2.2) is important

---

## Implementation Order

```
Phase 1 (Quick Wins) → validate → Phase 2 (Prompt Diet) → validate → Phase 3 (Architecture)
```

Each phase should be benchmarked before and after using `bench.py` (Phase 3.3, but create it first).

## Success Criteria
- Simple question: **< 3s** (currently 10-25s)
- Single tool call: **< 5s** (currently 15-30s)
- Multi-step chain: **< 15s total** (currently 30-60s+)
