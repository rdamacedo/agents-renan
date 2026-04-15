# Phase 1 Benchmark Results

**Date**: 2025-07-24  
**Hardware**: MacBook Pro M4, 24GB unified memory, 10 cores  
**Ollama**: localhost:11434 | **llama-server**: localhost:8090

---

## 1. Tool-Calling Reliability Matrix (Ollama)

Test: "List the files in the current directory" with N tool definitions.  
Context: `num_ctx=8192`

| Model              | Size   | 1 tool | 5 tools | 12 tools | 28 tools | Notes |
|--------------------|--------|--------|---------|----------|----------|-------|
| **llama3.2:latest**| 3.2B   | ✓ 0.7s | ✓ 1.1s  | ✓ 1.2s   | ✓ 1.8s   | **Perfect. Fast at all counts.** |
| **gemma4**         | 8.0B   | ✓ 2.3s | ✓ 3.0s  | ✓ 6.8s   | ✓ 3.1s   | Solid. Slightly slower. |
| **qwen3:8b**       | 8.2B   | ✓ 57s! | ✓ 25s   | ✓ 15s    | ✓ 13s    | Works but unacceptably slow (thinking mode?) |
| **mistral:7b**     | 7.2B   | ✓ 0.4s | ✗       | ✗        | ✗        | Only 1 tool works. Our previous default! |
| qwen2.5-coder:7b   | 7.6B   | ✗      | ✗       | ✗        | ✗        | Outputs JSON as text, not native tool_calls |
| phi4:14b           | 14.7B  | ✗ 400  | ✗ 400   | ✗ 400    | ✗ 400    | No tool API support in Ollama |
| codellama:13b      | 13B    | ✗ 400  | ✗ 400   | ✗ 400    | ✗ 400    | No tool API support in Ollama |
| deepseek-coder-v2  | 15.7B  | ✗ 400  | ✗ 400   | ✗ 400    | ✗ 400    | No tool API support in Ollama |

**Key Finding**: llama3.2 (3.2B, smallest model!) is the clear winner — perfect tool-calling at all counts, sub-2s even with 28 tools.

---

## 2. Latency Benchmarks (Ollama, num_ctx=8192)

| Metric              | llama3.2  | mistral:7b | gemma4    | qwen3:8b   |
|---------------------|-----------|------------|-----------|------------|
| Cold start          | 1.97s     | 3.14s      | 4.88s     | 9.84s      |
| Warm (simple)       | 0.20s     | 0.27s      | 0.32s     | 7.02s      |
| Big prompt (~2K tok)| 1.05s     | 2.64s      | 5.19s     | 8.77s      |
| KV cache reuse      | 0.12s     | 0.39s      | 4.73s     | 7.07s      |
| Gen speed (tok/s)   | **86.7**  | 32.1       | 57.0      | 18.9       |
| Prompt eval (tok/s) | **527**   | 202        | 371       | 205        |

**Key Finding**: llama3.2 is 2-3x faster than mistral:7b on generation. qwen3:8b is very slow (thinking mode overhead).

---

## 3. llama-server Results (llama3.2 GGUF)

Server config: `--ctx-size 32768 --parallel 4 -ngl 99 --cont-batching`  
GGUF: Same model as Ollama llama3.2 (Q4_K_M, 1.9GB)

### 3a. Tool-Calling Reliability

| Tool Count | Result       | Time  |
|------------|-------------|-------|
| 1 tool     | ✓ TOOL_CALL | 0.83s |
| 5 tools    | ✓ TOOL_CALL | 1.05s |
| 12 tools   | ✓ TOOL_CALL | 1.37s |
| 28 tools   | ✓ TOOL_CALL | 3.68s |

Same model, same behavior — tool calling is a model capability, not backend-specific.

### 3b. Concurrent Request Test (no tools)

4 parallel simple requests:

| Request | Time  | Response |
|---------|-------|----------|
| Req 0   | 0.78s | 2 + 2 = 4 |
| Req 1   | 0.63s | Bonjour ! |
| Req 2   | 0.63s | Python. |
| Req 3   | 3.38s | The color of the sky... |

- **Wall time: 3.38s** vs Sequential sum: 5.43s → **1.6x speedup**

### 3c. Concurrent Tool-Calling Test (4 parallel, 5 tools each)

| Request | Time  | Tool Called        |
|---------|-------|--------------------|
| Req 0   | 5.32s | ✓ list_directory   |
| Req 1   | 5.52s | ✓ grep_search      |
| Req 2   | 5.48s | ✓ read_file        |
| Req 3   | 5.48s | ✓ run_shell_command|

- **Wall time: 5.52s** vs Sequential sum: 21.80s → **3.95x speedup**  
- Near-perfect 4x parallelism for tool-calling! All 4 picked the correct tool.

---

## 4. Ollama vs llama-server Comparison

| Feature                 | Ollama                          | llama-server                     |
|-------------------------|--------------------------------|----------------------------------|
| Setup complexity        | ✓ `brew install ollama`         | Medium (need GGUF path, flags)   |
| Multi-model             | ✓ Multiple models loaded        | ✗ Single model per instance      |
| Parallel requests       | ✗ Sequential (by default)       | ✓ `--parallel N` (near-linear)   |
| OpenAI-compatible API   | ✓ /v1/chat/completions          | ✓ /v1/chat/completions           |
| Context management      | Shared num_ctx                  | Per-slot (ctx_size / parallel)   |
| Tool calling speed      | ~Same (model-dependent)         | ~Same                            |
| Memory footprint        | Higher (model management layer) | Lower (single model, minimal)    |
| LangChain integration   | ChatOllama (native)             | ChatOpenAI (base_url override)   |
| Model download/manage   | ✓ `ollama pull`                 | ✗ Manual GGUF management         |
| KV cache / prompt cache | ✓ Automatic                     | ✓ Automatic (sim_best matching)  |

---

## 5. Recommendations

### Immediate (Phase 1 conclusion):

1. **Switch default model from `mistral:7b` to `llama3.2`** — 4/4 tool calling, 2.7x faster gen, sub-2s responses
2. **Keep Ollama for development** — easy multi-model switching, good enough for single user
3. **Use llama-server for multi-user deployment** — 4x parallel speedup confirmed, essential for EC2

### Model Tier Assignment (proposed):

```python
MODEL_TIERS = {
    "cheap": "llama3.2:latest",     # Fast, reliable tool calling, 86.7 t/s
    "expensive": "gemma4",          # Better reasoning, still reliable tools, 57 t/s
}
```

### Open Questions:
- ~~Is llama3.2 (3.2B) reasoning quality sufficient for complex agent tasks?~~ **YES** — via Ollama, full LangGraph agent works. Calls `list_directory`, gets result, responds with summary. 3.58s total vs gemma4's 15.14s.
- llama-server with llama3.2 has a loop bug — agent loops tool calls infinitely via ChatOpenAI, but works fine via direct API. Likely a chat template or stop-token difference in llama-server's OpenAI-compat layer. **Simple ChatOpenAI.bind_tools() works** (0.70s), but full create_react_agent loops.
- gemma4 has oddly inconsistent KV cache behavior (4.73s cached vs 0.32s warm). Needs investigation.
- qwen3:8b might be fast with `--no-think` or explicit thinking-off. Not tested yet.

---

## 6. LangChain Integration Test Results

### ChatOllama (native Ollama integration)

| Model    | Task                     | Result       | Time   |
|----------|--------------------------|-------------|--------|
| llama3.2 | list directory (agent)   | ✓ 1 tool call + response | 3.58s |
| gemma4   | list directory (agent)   | ✓ 1 tool call + response | 15.14s |

Both models: proper tool call → tool result → final text response. No loops.

### ChatOpenAI → llama-server

| Test                          | Result       | Time   |
|-------------------------------|-------------|--------|
| Simple text (no tools)        | ✓           | 0.24s  |
| bind_tools + single invoke    | ✓ tool_call | 0.70s  |
| Full create_react_agent       | ✗ Infinite loop | >120s |

**Finding**: llama-server's OpenAI-compat layer works for single-shot tool calls but has issues with multi-turn agent conversations. The agent keeps making tool calls without producing a final text response. This may be fixable with server config or chat template adjustments.

---

## 7. Final Phase 1 Verdict

| Criterion                | Winner          | Notes |
|--------------------------|-----------------|-------|
| Tool-calling reliability | llama3.2        | 4/4 at all counts (1-28 tools) |
| Speed                    | llama3.2        | 86.7 t/s gen, 527 t/s prompt eval |
| Agent reasoning          | Both work       | llama3.2 4x faster than gemma4 |
| Multi-user parallel      | llama-server    | 3.95x speedup with 4 concurrent |
| Production readiness     | Ollama + llama3.2 | Works now, no code changes needed |
| Multi-user deployment    | llama-server    | Needs chat template fix for agents |

---

## 8. gemma4 Deep-Dive (2026-04-10)

**Decision**: gemma4 selected as the sole production model.

### 8a. num_ctx Sweet Spot

No meaningful difference across context sizes — gemma4 is consistent:

| num_ctx | Cold   | Warm   | Big Prompt | Cached | Gen (t/s) | Prompt (t/s) |
|---------|--------|--------|------------|--------|-----------|--------------|
| 2048    | 4.92s  | 0.16s  | 1.51s      | 0.20s  | 56.9      | 376.1        |
| 4096    | 4.95s  | 0.16s  | 1.49s      | 0.19s  | 60.2      | 379.5        |
| 6144    | 4.95s  | 0.17s  | 1.49s      | 0.20s  | 59.9      | 377.7        |
| 8192    | 4.98s  | 0.17s  | 1.48s      | 0.19s  | 59.5      | 379.4        |

**Verdict**: Keep `num_ctx=8192` — no performance penalty, max context available.

### 8b. Ollama Parallelism (gemma4)

| Concurrent | Wall Time | Avg/Req | Speedup |
|------------|-----------|---------|---------|
| 1          | 0.28s     | 0.28s   | 1.00x   |
| 2          | 0.50s     | 0.35s   | 1.40x   |
| 4          | 1.19s     | 0.85s   | 2.88x   |
| 8          | 3.31s     | 2.36s   | 5.70x   |

**Finding**: Ollama natively handles parallel requests for gemma4 with near-linear scaling up to 8 concurrent. No need for llama-server.

### 8c. llama-server Compatibility

llama-server (build 8680) **cannot load gemma4 GGUF** — "wrong number of tensors; expected 2131, got 720". gemma4 uses a novel architecture not yet supported by the homebrew llama.cpp release. This is a non-issue since Ollama handles parallelism natively.

### 8d. Tool Calling with Agent (gemma4)

Full LangGraph create_react_agent test via ChatOllama:
- "What files are in the current directory?" → ✓ Called `list_directory`, summarized result. 15.14s.
- Tool calling reliable at all counts (1/5/12/28 tools)
- `grep_search` sometimes not selected for "search for X" prompts — model prefers other tools

### 8e. Production Config

```python
MODEL_TIERS = {"cheap": "gemma4", "expensive": "gemma4"}

# ChatOllama settings
ChatOllama(model="gemma4", temperature=0, num_ctx=8192, num_predict=1024,
           keep_alive="30m", timeout=120)
```

### 8f. Code Changes Applied
- `main.py`: MODEL_TIERS set to gemma4 for both tiers
- `ui.py`: Added `recursion_limit=12` to agent config, `GraphRecursionError` catch with user-friendly message
