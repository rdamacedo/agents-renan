# Ollama Performance & Memory — Reference Guide

## Visual Overview

### How a Request Flows Through Ollama

```mermaid
flowchart TD
    subgraph USER["👤 User Request"]
        msg["'Read file X and summarize it'"]
    end

    subgraph AGENT["🤖 Agent (LangGraph)"]
        sys["System Prompt<br/>~1,000 tokens"]
        tools["28 Tool Definitions<br/>~3,951 tokens"]
        hist["Conversation History<br/>variable tokens"]
    end

    subgraph OLLAMA["⚙️ Ollama Server"]
        direction TB
        load{Model loaded?}
        cold["❄️ Cold Start<br/>Load weights + allocate KV cache<br/>0.7 – 25s"]
        warm["🔥 Warm<br/>KV cache ready<br/>0.1 – 0.2s"]
        prompt_eval["Prompt Evaluation<br/>~540 tokens/sec"]
        cache_hit["Cache Hit!<br/>~21,000 tokens/sec<br/>(same prefix reused)"]
        generate["Token Generation<br/>~65-85 tokens/sec"]
    end

    msg --> AGENT
    AGENT -->|"~5,500 tokens"| load
    load -->|No| cold --> prompt_eval
    load -->|Yes| warm
    warm -->|New prompt| prompt_eval
    warm -->|Same prefix| cache_hit
    prompt_eval --> generate
    cache_hit --> generate
    generate -->|"Response"| msg

    style cold fill:#ff6b6b,color:#fff
    style warm fill:#51cf66,color:#fff
    style cache_hit fill:#339af0,color:#fff
    style generate fill:#ffd43b,color:#333
```

### Memory Layout — M4 MacBook Pro 24GB

```mermaid
block-beta
    columns 1
    block:MEMORY["24 GB Unified Memory (shared CPU + GPU)"]
        columns 4
        OS["macOS + Apps<br/>~4 GB"]:1
        WEIGHTS1["llama3.2<br/>Weights<br/>2 GB"]:1
        KV1["llama3.2<br/>KV Cache<br/>1.4 GB"]:1
        FREE1["Free<br/>16.6 GB"]:1
    end

    style OS fill:#868e96,color:#fff
    style WEIGHTS1 fill:#ae3ec9,color:#fff
    style KV1 fill:#f06595,color:#fff
    style FREE1 fill:#51cf66,color:#fff
```

### The Problem: Two Models Loaded

```mermaid
block-beta
    columns 1
    block:MEMORY2["24 GB Unified Memory — TWO models loaded"]
        columns 6
        OS2["macOS<br/>4 GB"]:1
        W1["llama3.2<br/>Weights<br/>2 GB"]:1
        K1["llama3.2<br/>KV Cache<br/>1.4 GB"]:1
        W2["qwen2.5<br/>Weights<br/>4.5 GB"]:1
        K2["qwen2.5<br/>KV Cache<br/>2.4 GB"]:1
        FREE2["Free<br/>9.7 GB"]:1
    end

    style OS2 fill:#868e96,color:#fff
    style W1 fill:#ae3ec9,color:#fff
    style K1 fill:#f06595,color:#fff
    style W2 fill:#5c7cfa,color:#fff
    style K2 fill:#339af0,color:#fff
    style FREE2 fill:#51cf66,color:#fff
```

### Model Swap Penalty

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent
    participant O as Ollama

    Note over O: llama3.2 loaded (warm)
    U->>A: "Analyze this code"
    A->>O: llama3.2 → "I need to use a tool"
    O-->>A: 0.2s ✅

    Note over A: Routes to qwen2.5-coder (expensive tier)
    A->>O: qwen2.5-coder → "Analyze..."
    Note over O: ⚠️ Unload llama3.2<br/>Load qwen2.5-coder<br/>Allocate KV cache
    O-->>A: 10-25s 🐌

    A->>O: qwen2.5-coder → follow-up
    O-->>A: 0.2s ✅ (warm now)

    Note over A: Routes back to llama3.2
    A->>O: llama3.2 → respond to user
    Note over O: ⚠️ Swap again!
    O-->>A: 10-25s 🐌
```

### KV Cache Scaling

```mermaid
xychart-beta
    title "KV Cache Size vs Context Window (llama3.2 3B)"
    x-axis ["2k", "4k", "8k", "16k", "32k", "64k", "128k"]
    y-axis "Memory (GB)" 0 --> 25
    bar [0.26, 0.51, 1.0, 2.8, 5.6, 11.2, 22.4]
    line [24, 24, 24, 24, 24, 24, 24]
```

### Three Layers of Memory

```mermaid
flowchart LR
    subgraph SHORT["⚡ Short-Term<br/>(Context Window)"]
        ctx["num_ctx = 8192 tokens<br/>KV cache in GPU RAM<br/>Lives during 1 conversation"]
    end

    subgraph MED["💾 Medium-Term<br/>(Chat History)"]
        db["SQLite DB<br/>Chainlit persists all chats<br/>Lives across conversations<br/>Not visible to model by default"]
    end

    subgraph LONG["📚 Long-Term<br/>(Knowledge Base)"]
        kb["Markdown files in kb/<br/>Searched on-demand via tool<br/>Lives forever<br/>Zero cost when not searched"]
    end

    SHORT -.->|"summarize at<br/>end of session"| MED
    MED -.->|"save key<br/>learnings"| LONG
    LONG -.->|"search_knowledge_base<br/>when relevant"| SHORT

    style SHORT fill:#ffd43b,color:#333
    style MED fill:#339af0,color:#fff
    style LONG fill:#51cf66,color:#fff
```

---

## Context Window (`num_ctx`)

The context window is the maximum number of tokens the model can "see" at once — its short-term memory.

When Ollama loads a model, it pre-allocates a **KV cache** (key-value cache) in GPU memory proportional to `num_ctx`. This stores attention states for every token position.

### KV Cache Sizes (llama3.2 3B)

| num_ctx | KV cache | Total (weights + cache) | Allocation time |
|---------|----------|------------------------|-----------------|
| 2,048   | ~256 MB  | ~2.3 GB                | ~0.2s           |
| 4,096   | ~512 MB  | ~2.7 GB                | ~0.7s           |
| 8,192   | ~1 GB    | ~3.4 GB                | ~0.9s           |
| 16,384  | ~2.8 GB  | ~4.8 GB                | ~2s             |
| 32,768  | ~5.6 GB  | ~7.6 GB                | ~4s             |
| 65,536  | ~11.2 GB | ~13.2 GB               | ~8s             |
| 131,072 | ~22.4 GB | ~24.4 GB               | Won't fit       |

**KV cache scales linearly** — double the context, double the cache.

### What a bigger context gives you

- **More conversation history** — the model remembers earlier instructions
- **More tool-call rounds** — each ReAct iteration (think→tool→observe→think) adds ~200-500 tokens. At 8192, you get ~7-8 rounds before truncation.
- **Larger tool outputs** — `read_file`, `grep_search` can return big results
- **Better planning** — chain-of-thought needs room for reasoning tokens

### Sweet spot for M4 24GB

| Model             | Safe max num_ctx | Notes                          |
|-------------------|-----------------|--------------------------------|
| llama3.2 3B       | **32,768**      | Leaves ~12GB for OS + apps     |
| qwen2.5-coder 7B  | **16,384**      | Leaves ~12GB for OS + apps     |
| Any 13B+ model    | **8,192**       | Model weights alone are 8-10GB |

128k context is **not feasible** on 24GB — the KV cache alone would need ~22GB.

---

## Why Models "Fight" for Memory

Apple M4's 24GB is a **single shared unified memory pool** — CPU, GPU, and Neural Engine all share it.

```
┌─────────────────── 24 GB Unified Memory ───────────────────┐
│                                                             │
│  macOS kernel + apps    ~4 GB                               │
│  llama3.2 weights       ~2 GB                               │
│  llama3.2 KV cache      ~1.4 GB  (at num_ctx=8192)         │
│  qwen2.5-coder weights  ~4.5 GB                            │
│  qwen2.5-coder KV cache ~2.4 GB  (at num_ctx=8192)         │
│  ─────────────────────────────                              │
│  Total used:            ~14.3 GB                            │
│  Free:                  ~9.7 GB                             │
└─────────────────────────────────────────────────────────────┘
```

Ollama is a single-process server — no GPU partitioning between models. When the agent switches from `llama3.2` to `qwen2.5-coder`:

- If both fit → both stay loaded, but compete for memory bandwidth
- If they don't fit → Ollama **unloads one, loads the other** (10-25s swap)

**Solution:** `OLLAMA_MAX_LOADED_MODELS=1` or use the same model for everything.

---

## Performance Levers

### 1. Pre-warming (eliminates cold start)
Send a dummy request at boot to allocate the KV cache once:
```bash
curl -sf http://localhost:11434/api/generate \
  -d '{"model":"llama3.2:latest","prompt":"hi","stream":false,"options":{"num_ctx":8192,"num_predict":1},"keep_alive":"30m"}'
```
After pre-warming, subsequent requests are instant (~0.12s for cached prompts).

### 2. `keep_alive` (prevents model unloading)
```python
ChatOllama(keep_alive="30m")  # Keep model loaded for 30 min after last request
```
Without this, Ollama unloads the model after 5 minutes → next request pays cold start.

### 3. `num_predict` (caps output length)
```python
ChatOllama(num_predict=1024)  # Max 1024 tokens per response
```
Prevents runaway verbose responses. Agent rarely needs >500 tokens/turn.

### 4. Prompt prefix caching
Ollama caches KV states for repeated prompt prefixes. If the system prompt is **identical byte-for-byte** across requests, subsequent requests skip prompt evaluation:
- First request: 540 tokens/sec prompt eval
- Second request (same prefix): **21,000+ tokens/sec** (cache hit)

**This is why dynamic injections (like KB_INDEX) into the system prompt hurt** — they break the cache prefix.

---

## Three Layers of Agent Memory

| Layer | Scope | Perf cost | How |
|-------|-------|-----------|-----|
| **Context window** | Current conversation | Proportional to `num_ctx` | KV cache in GPU memory |
| **Chat history** | Across conversations | Zero at inference time | SQLite DB (Chainlit persists it) |
| **Knowledge Base** | Permanent | Zero (on-demand search) | Markdown files in `kb/`, searched via tool |

### How to expand "learning" without impacting speed

1. **KB writes are free** — `ingest_to_kb` / `search_knowledge_base` only cost tokens when actually invoked
2. **Session summaries** — at end of conversation, save key decisions to `kb/sessions/`
3. **User corrections** — when agent is corrected, save to `kb/corrections.md`
4. **Summarization injection** — compress past conversations into a few lines, inject at conversation start (tiny token cost, huge memory gain)

The key: **long-term memory via KB search is on-demand**, so adding more knowledge files never slows down regular requests.

---

## Benchmark Commands

```bash
# Quick benchmark (default model)
python bench.py

# Compare context sizes
python bench.py --compare-ctx

# Benchmark a specific model
python bench.py --model qwen2.5-coder:7b

# Check what's loaded right now
ollama ps

# Unload all models
curl http://localhost:11434/api/generate -d '{"model":"llama3.2:latest","keep_alive":0}'
```

## Current Configuration (as of Phase 1)

```python
ChatOllama(
    num_ctx=8192,        # pre-warmed at boot
    num_predict=1024,    # cap output
    keep_alive="30m",    # stay loaded
    timeout=120,         # prevent hangs
    temperature=0,       # deterministic
)
```
