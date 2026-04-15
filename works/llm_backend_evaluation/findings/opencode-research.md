# Research: OpenCode as Agent Runtime

**Date:** 2025-07-22  
**Source:** https://github.com/anomalyco/opencode (141k stars, MIT license)  
**Docs:** https://opencode.ai/docs/providers

---

## What is OpenCode?

Open-source AI coding agent (TUI + Desktop + IDE). It's NOT an LLM server — it's a complete agent runtime that connects to various LLM providers.

Think of it as: **Claude Code but open source and provider-agnostic.**

## Provider Support (relevant to us)

OpenCode supports **75+ providers** via the AI SDK. Key local options:

### Ollama (our current backend)
```json
{
  "provider": {
    "ollama": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Ollama (local)",
      "options": { "baseURL": "http://localhost:11434/v1" },
      "models": { "mistral:7b": { "name": "Mistral 7B" } }
    }
  }
}
```
**OpenCode docs note:** "If tool calls aren't working, try increasing `num_ctx` in Ollama. Start around 16k-32k."  
→ This confirms our finding that `num_ctx=8192` is too low for reliable tool calling!

### llama.cpp (llama-server)
```json
{
  "provider": {
    "llama.cpp": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "llama-server (local)",
      "options": { "baseURL": "http://127.0.0.1:8080/v1" },
      "models": {
        "qwen3-coder:a3b": {
          "name": "Qwen3-Coder: a3b-30b (local)",
          "limit": { "context": 128000, "output": 65536 }
        }
      }
    }
  }
}
```

### LM Studio
```json
{
  "provider": {
    "lmstudio": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "LM Studio (local)",
      "options": { "baseURL": "http://127.0.0.1:1234/v1" },
      "models": { "google/gemma-3n-e4b": { "name": "Gemma 3n-e4b (local)" } }
    }
  }
}
```

### Custom OpenAI-compatible (any backend)
Any server exposing `/v1/chat/completions` works via `@ai-sdk/openai-compatible`.

## Key Architectural Differences from Our Agent

| Aspect | Our Agent | OpenCode |
|--------|-----------|----------|
| Runtime | LangChain/LangGraph | AI SDK (Vercel) |
| Language | Python | TypeScript |
| UI | Chainlit | TUI / Desktop / IDE |
| Tool system | 28 tools, on-demand filtered | Built-in + custom tools |
| Multi-user | ❌ | Client/server architecture |
| Tool calling | Fragile (MAX_TOOLS workaround) | Mature, 75+ providers tested |

## Relevance to Our Project

1. **OpenCode validates Ollama issues** — their docs explicitly warn about `num_ctx` for tool calling
2. **Not a replacement for our stack** — it's a coding agent, not a general autonomous agent
3. **Could be used as alternative runtime** if we pivot from LangChain
4. **Provider config pattern** is worth studying — `@ai-sdk/openai-compatible` unifies all local backends

## Lightspeed (ikigai-digital) Context

Lightspeed uses OpenCode as its agent runtime but with **OpenRouter exclusively** (Claude Sonnet/Opus, not local models). Architecture:
- Three-layer Docker: KB (data) → Agent (prompt+config+KB) → Bundle (curated kit)
- KB via tool-calling (list_kb_files, read_kb_file) — NO vector DB
- CI/CD mode (GitHub Actions) + Studio mode (Next.js + FastAPI + Inngest)
- **Not useful for our local model work** — designed for cloud-hosted LLMs only
