# Troubleshooting: Agent Tooling Issues

**Status:** Documentation  
**Created:** 2025-07-22  
**Hardware:** MacBook Pro M4, 24GB, Apple Silicon  
**Stack:** Ollama + LangChain/LangGraph + Chainlit + mistral:7b

---

## Executive Summary

Native tool calling on local LLMs (especially mistral:7b via Ollama) is extremely fragile. Through extensive debugging across multiple sessions, we traced failures to **three independent root causes** that compound each other. All three must be addressed simultaneously.

## Root Causes Identified

### 1. Tool Count Overflow (Model Limitation)

**Finding:** mistral:7b cannot handle more than ~5 tools reliably at the raw Ollama API level. With 28 tools bound, it outputs JSON text describing tools instead of making native `tool_calls`.

| Model | 28 Tools | 5 Tools | Notes |
|-------|----------|---------|-------|
| mistral:7b | ✗ (JSON text) | ✓ | Primary model |
| qwen3:8b | ✗ | ✗ | Fails even with few tools |
| gemma4 | ✓ (25s latency) | ✓ | LangChain incompatible (thinking field) |
| qwen2.5-coder:7b | ✗ | ✗ | No native tool_calls support |
| llama3.2:3b | ✗ | ✗ | Too small |

**Fix Applied:** On-demand tool loading with `MAX_TOOLS=12` cap, round-robin category balancing across 8 intent categories. Tools filtered per-message based on user intent.

### 2. System Prompt Sensitivity (Prompt Poisoning)

**Finding:** Specific words and patterns in the system prompt cause mistral:7b to describe tools instead of calling them. This was proven by bisection testing — adding one word to a working prompt breaks tool calling.

**Patterns that BREAK tool calling:**
- Mentioning tool names: `"Use search_knowledge_base to read them"`
- Role words: `"Architect"`, `"software architect"`, `"design"`
- Action domains: `"code review"`, `"system design"`
- Structured output templates: XML/JSON schemas in prompts
- Meta-instructions: `"NEVER output JSON tool schemas"`
- OPERATING RULES sections
- KB topic suffix: `"\n\nKB topics: ... Use search_knowledge_base to read them."`

**Safe pattern discovered:**
```
"You are a helpful [generic noun]. Be concise."
```
Where `[generic noun]` is: "coding assistant", "assistant that manages plans", "assistant that drafts professional messages", "assistant for software projects".

**Fix Applied:** All persona files stripped to minimal safe patterns. System prompt reduced to `"You are a helpful coding assistant. Be concise."`

### 3. KB Topic Suffix (Identified, Fix Pending → Now Fixed)

**Finding:** `main.py` appended a KB topic suffix to ALL prompts:
```
\n\nKB topics: agent-tools-research, architecture, code-guidelines, tdd-workflow. Use search_knowledge_base to read them.
```
This mentions the tool name `search_knowledge_base` in the system prompt, which triggers issue #2.

**Fix:** Remove `_kb_topic_suffix` from `load_system_prompt()` or make it conditional.

## Solutions Implemented

| Solution | File | Status |
|----------|------|--------|
| On-demand tool loading (MAX_TOOLS=12) | `tools/__init__.py` | ✅ Done |
| Round-robin category balancing | `tools/__init__.py` | ✅ Done |
| Per-message agent rebuild with shared checkpointer | `ui.py` | ✅ Done |
| System prompt stripped to minimal | `system_prompt.txt` | ✅ Done |
| Persona prompts stripped to safe patterns | `personas/*.txt` | ✅ Done |
| KB topic suffix removal | `main.py` | ✅ Done |
| Integration tests updated for filtered tools | `tests/test_integration.py` | ✅ Done |
| 117 unit tests passing | `tests/` | ✅ Done |

## Remaining Concerns

1. **Model quality ceiling:** Even with all fixes, mistral:7b has limited reasoning. Complex multi-step tasks require better models.
2. **Tool descriptions matter:** Vague or overlapping descriptions can cause wrong tool selection even within the 12-tool limit.
3. **No fallback:** If on-demand filtering picks the wrong tools, the model has no way to request more.
4. **Ollama itself may be suboptimal** — see `works/llm_backend_evaluation/` for alternatives analysis.

## Verification Commands

```bash
# Run unit tests
cd /Users/rdamacedo/agents-renan && source venv/bin/activate && python -m pytest tests/ -v

# Test tool calling at raw API level (5 tools)
curl http://localhost:11434/api/chat -d '{
  "model": "mistral:7b",
  "messages": [{"role": "user", "content": "list the current directory"}],
  "tools": [{"type": "function", "function": {"name": "list_directory", "description": "List directory contents", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}}],
  "stream": false
}'

# Benchmark latency
python bench.py --model mistral:7b
```
