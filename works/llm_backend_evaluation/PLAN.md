# LLM Backend Evaluation

**Status:** In Progress  
**Created:** 2025-07-22  
**Goal:** Determine the best local LLM serving stack for a production-grade autonomous agent  
**Deployment Target:** MacBook Pro M4 (dev) → Local server or EC2 (production, multi-user)

---

## Motivation

Ollama is convenient but has significant limitations for tool-calling agents:
- Small models (mistral:7b) can only handle ~5 tools reliably
- System prompt content sensitivity breaks tool calling
- No built-in multi-user support
- No batched inference or request queuing
- Apple Silicon optimization exists but unclear if optimal

## Evaluation Criteria

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Tool Calling Reliability | HIGH | Native function calling that works with 10+ tools |
| Apple Silicon Performance | HIGH | Metal/MPS acceleration on M4 |
| Multi-User / Concurrency | HIGH | Serve multiple users simultaneously |
| EC2 Deployment | HIGH | GPU inference on AWS (A10G, L4, etc.) |
| API Compatibility | MED | OpenAI-compatible API for LangChain integration |
| Model Variety | MED | Support for Mistral, Qwen, Llama, etc. |
| Memory Efficiency | MED | Fit 7B-14B models in 24GB unified memory |
| Ease of Setup | LOW | Developer experience |

## Candidates

### 1. Ollama (Current)
- **What:** CLI wrapper around llama.cpp with model management
- **Pros:** Dead simple setup, model pull/run, Apple Silicon optimized, keeps model in VRAM
- **Cons:** Tool calling fragile on small models, no multi-user, no batching, limited config
- **API:** OpenAI-compatible at `/v1/chat/completions`
- **Apple Silicon:** ✅ Metal backend via llama.cpp
- **Multi-user:** ❌ Single-request (has basic parallel request handling but no true queuing)
- **EC2:** Possible but not designed for it

### 2. llama.cpp (llama-server)
- **What:** Raw C++ inference engine, Ollama is built on top of it
- **Pros:** Maximum control, continuous batching, speculative decoding, grammar constraints
- **Cons:** Manual model management (download GGUF files), more complex setup
- **API:** OpenAI-compatible at `/v1/chat/completions`
- **Apple Silicon:** ✅ Metal backend (same as Ollama, but direct access to all flags)
- **Multi-user:** ✅ `--parallel N` flag for concurrent slots
- **EC2:** Works with CUDA on GPU instances
- **Key flags:** `--parallel 4 --cont-batching --flash-attn --ctx-size 32768`
- **OpenCode support:** ✅ Native provider in OpenCode

### 3. vLLM
- **What:** High-performance inference engine with PagedAttention
- **Pros:** Best throughput for multi-user, continuous batching, tensor parallelism, KV cache paging
- **Cons:** **No Apple Silicon support** (CUDA only), heavier resource usage
- **API:** OpenAI-compatible
- **Apple Silicon:** ❌ CUDA-only (Linux + NVIDIA GPU)
- **Multi-user:** ✅ Designed for it — best option for high-concurrency serving
- **EC2:** ✅ Ideal on g5.xlarge (A10G) or g6.xlarge (L4)
- **Best for:** Production EC2 deployment with multiple users

### 4. LM Studio
- **What:** Desktop app with local model inference and OpenAI-compatible API
- **Pros:** Nice GUI, easy model discovery, Apple Silicon optimized
- **Cons:** Desktop app (not headless), no multi-user, not designed for production serving
- **API:** OpenAI-compatible at `localhost:1234/v1`
- **Apple Silicon:** ✅ Metal backend
- **Multi-user:** ❌ Single user
- **EC2:** ❌ Desktop app
- **OpenCode support:** ✅ Native provider in OpenCode

### 5. LocalAI
- **What:** Drop-in OpenAI API replacement with multiple backends
- **Pros:** Many backends (llama.cpp, transformers, etc.), Docker-ready, function calling support
- **Cons:** Complex config, less mature than vLLM for production
- **API:** OpenAI-compatible
- **Apple Silicon:** ✅ (via llama.cpp backend)
- **Multi-user:** ✅ Thread-based
- **EC2:** ✅ Docker-based deployment

### 6. GPT4All
- **What:** Desktop app for running local models
- **Pros:** Simple, good Apple Silicon support
- **Cons:** Limited API, no production serving, limited tool calling
- **API:** Basic chat API
- **Apple Silicon:** ✅
- **Multi-user:** ❌
- **EC2:** ❌

### 7. OpenCode (as Agent Runtime, not LLM server)
- **What:** Open-source AI coding agent (141k stars) — NOT an LLM server
- **Pros:** Can use Ollama/llama.cpp/LM Studio as backends, mature tool system, provider-agnostic
- **Cons:** Replaces our entire agent stack (LangChain/LangGraph), different architecture
- **Key insight:** OpenCode explicitly supports Ollama and notes "If tool calls aren't working, try increasing `num_ctx` to 16k-32k"
- **Providers:** Ollama, llama.cpp, LM Studio, OpenRouter, Anthropic, OpenAI, 30+ more
- **Lightspeed (ikigai-digital):** Uses OpenCode + OpenRouter (not local models)

## Comparison Matrix

| Feature | Ollama | llama.cpp | vLLM | LM Studio | LocalAI |
|---------|--------|-----------|------|-----------|---------|
| Apple Silicon | ✅ | ✅ | ❌ | ✅ | ✅ |
| Multi-user | ❌ | ✅ | ✅✅ | ❌ | ✅ |
| Tool calling | ⚠️ fragile | ⚠️ same engine | ✅ | ⚠️ | ✅ |
| EC2 GPU | ⚠️ | ✅ | ✅✅ | ❌ | ✅ |
| OpenAI-compat API | ✅ | ✅ | ✅ | ✅ | ✅ |
| LangChain support | ✅ | ✅ | ✅ | ✅ | ✅ |
| Setup complexity | Low | Medium | High | Low | Medium |
| Production ready | ❌ | ✅ | ✅✅ | ❌ | ✅ |

## Recommended Path

### Phase 1: Immediate (Dev Machine)
**Switch from Ollama to llama-server (llama.cpp direct)**
- Same inference engine but with `--parallel` for concurrency and more control
- Test if tool calling improves with `--ctx-size 32768` (vs Ollama's 8192)
- Our LangChain code works unchanged (same OpenAI-compatible API)

### Phase 2: Short-term (Better Models)
**Try larger/better models for tool calling:**
- `qwen3:30b-a3b` (MoE, only 3B active = fast, but 30B quality)
- Models with proven tool calling (Qwen3-Coder, Mistral-Nemo)
- Consider OpenRouter for complex tasks (hybrid local+cloud)

### Phase 3: Production (EC2 Multi-user)
**Deploy vLLM on EC2 GPU instance:**
- g5.xlarge (A10G 24GB VRAM) — fits 7B-14B models
- g5.2xlarge for 30B+ models
- vLLM serves multiple users with PagedAttention
- Keep LangChain/LangGraph agent code, just swap the LLM endpoint

### Phase 4: Hybrid Architecture
**Local dev + Cloud production:**
- Dev: llama-server on Mac for fast iteration
- Prod: vLLM on EC2 for multi-user
- Optional: OpenRouter fallback for tasks that need Claude/GPT-4

## Phases

- [Phase 1: Benchmarks & llama.cpp](phase-1_benchmarks/TASKS.md)
- [Phase 2: Model Selection](phase-2_models/TASKS.md)
- [Phase 3: EC2 Deployment](phase-3_ec2-deployment/TASKS.md)
- [Phase 4: Hybrid Architecture](phase-4_hybrid/TASKS.md)
