# LLM Backend Candidate Comparison

**Date:** 2025-07-22  
**Context:** MacBook Pro M4 24GB (dev) → EC2 (production, multi-user)

---

## Current State: Ollama

- Model: mistral:7b (Q4_K_M, 4.4GB)
- Config: `num_ctx=8192, num_predict=1024, keep_alive=30m`
- Tool calling: FRAGILE — fails with >5 tools, prompt-sensitive
- Multi-user: ❌
- EC2: Not designed for it

## Candidate Matrix

| | Ollama | llama.cpp server | vLLM | LM Studio | LocalAI |
|---|---|---|---|---|---|
| **Type** | CLI + API wrapper | Raw inference engine | High-perf GPU server | Desktop app | Multi-backend API |
| **Engine** | llama.cpp | llama.cpp (direct) | Custom (PagedAttention) | llama.cpp | Multiple |
| **Apple Silicon** | ✅ Metal | ✅ Metal | ❌ CUDA only | ✅ Metal | ✅ via llama.cpp |
| **Multi-user** | ❌ basic | ✅ `--parallel N` | ✅✅ designed for it | ❌ | ✅ threads |
| **Tool calling** | ⚠️ fragile | ⚠️ same engine | ✅ robust | ⚠️ same engine | ✅ |
| **EC2 GPU** | ⚠️ possible | ✅ CUDA | ✅✅ ideal | ❌ desktop | ✅ Docker |
| **OpenAI API** | ✅ `/v1/` | ✅ `/v1/` | ✅ `/v1/` | ✅ `/v1/` | ✅ `/v1/` |
| **LangChain** | ChatOllama | ChatOpenAI | ChatOpenAI | ChatOpenAI | ChatOpenAI |
| **Context ctrl** | via API | `--ctx-size` flag | `--max-model-len` | GUI | config file |
| **Batch/cont** | ❌ | ✅ `--cont-batching` | ✅ PagedAttention | ❌ | partial |
| **Setup** | `brew install` | `brew install` or build | pip + CUDA | Download app | Docker |
| **Production** | ❌ | ✅ | ✅✅ | ❌ | ✅ |

## Decision Framework

### For Dev Machine (MacBook M4)
**Best: llama.cpp server (llama-server)**
- Same engine as Ollama but with `--parallel` and `--ctx-size 32768`
- Direct control over inference parameters
- Can test if higher context fixes tool calling
- Zero code changes to our agent (same OpenAI-compatible API)

### For Production EC2 (Multi-user)
**Best: vLLM**
- PagedAttention gives 2-4x throughput vs naive serving
- Built for concurrent users
- Tensor parallelism for larger models
- g5.xlarge (A10G 24GB) ~$1/hr or spot ~$0.35/hr

### For Hybrid (Dev + Prod)
**Keep Ollama/llama-server locally, vLLM on EC2**
- Same models, same API format
- Just change `base_url` in LangChain config
- Optional OpenRouter fallback for Claude/GPT-4 quality tasks

## Models Available Locally (Ollama)

| Model | Size | Params | Quant | Tool Calling |
|-------|------|--------|-------|--------------|
| mistral:7b | 4.4GB | 7.2B | Q4_K_M | ⚠️ fragile (≤5 tools) |
| qwen2.5-coder:7b | 4.7GB | 7.6B | Q4_K_M | ✗ no native support |
| qwen3:8b | 5.2GB | 8.2B | Q4_K_M | ✗ fails |
| phi4:14b | 9.1GB | 14.7B | Q4_K_M | ? untested |
| codellama:13b | 7.4GB | 13B | Q4_0 | ? untested |
| deepseek-coder-v2 | 8.9GB | 15.7B | Q4_0 | ? untested |
| gemma4 | 9.6GB | 8.0B | Q4_K_M | ✓ works, 25s latency |
| llama3.2 | 2.0GB | 3.2B | Q4_K_M | ✗ too small |

## Cost Estimates (EC2)

| Instance | GPU | VRAM | On-Demand | Spot | Fits |
|----------|-----|------|-----------|------|------|
| g5.xlarge | A10G | 24GB | $1.006/hr | ~$0.35/hr | 7B-14B |
| g5.2xlarge | A10G | 24GB | $1.212/hr | ~$0.42/hr | 7B-14B (more CPU) |
| g6.xlarge | L4 | 24GB | $0.805/hr | ~$0.28/hr | 7B-14B (newer) |
| g5.12xlarge | 4×A10G | 96GB | $5.672/hr | ~$2.00/hr | 70B+ |
