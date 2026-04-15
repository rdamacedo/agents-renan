# Finding: Tool Count Limits per Model

**Date discovered:** 2025-07-20  
**Severity:** Critical — prevents scaling beyond 5 tools on mistral:7b  
**Method:** Raw Ollama `/api/chat` testing with incrementally more tools  

---

## Summary

Small local models have a hard limit on how many tools they can process in a single request. Beyond this limit, they output JSON text describing tool schemas instead of making native `tool_calls`.

## Test Results

Tests done at raw Ollama API level with `curl`, not through LangChain — this confirms it's a model limitation, not a framework issue.

| Model | 1 Tool | 5 Tools | 12 Tools | 28 Tools | Notes |
|-------|--------|---------|----------|----------|-------|
| mistral:7b (Q4_K_M, 4.4GB) | ✓ | ✓ | ⚠️ flaky | ✗ | Primary model |
| qwen2.5-coder:7b (Q4_K_M, 4.7GB) | ✗ | ✗ | ✗ | ✗ | No native tool support |
| qwen3:8b (Q4_K_M, 5.2GB) | ✗ | ✗ | ✗ | ✗ | Fails at any count |
| llama3.2:3b (Q4_K_M, 2.0GB) | ✗ | ✗ | ✗ | ✗ | Too small |
| gemma4 (Q4_K_M, 9.6GB) | ✓ | ✓ | ✓ | ✓ | Works but 25s latency + LangChain incompatible (thinking field) |
| phi4:14b (Q4_K_M, 9.1GB) | ? | ? | ? | ? | Not tested yet |
| codellama:13b (Q4_0, 7.4GB) | ? | ? | ? | ? | Not tested yet |
| deepseek-coder-v2 (Q4_0, 8.9GB) | ? | ? | ? | ? | Not tested yet |

## Root Cause Analysis

When too many tool schemas are serialized into the prompt, the model's attention gets diluted across all the tool definitions. Instead of selecting and calling a tool, it tries to be "helpful" by describing the available tools or generating a JSON object that looks like a tool call but is plain text.

**Key indicator:** When this happens, `message.tool_calls` is empty but `message.content` contains JSON like:
```json
{"name": "list_directory", "arguments": {"path": "."}}
```

This is text output, not a structured tool call. LangGraph expects `tool_calls` and throws an error.

## Solution Implemented

`tools/__init__.py` filters tools per-message:
- MAX_TOOLS = 12 (conservative ceiling)
- 8 intent categories with keyword matching
- Round-robin balancing when cap is hit
- Core tools always included: list_directory, read_file, write_file, grep_search, search_knowledge_base, run_shell_command

## Follow-up Needed

- Test phi4:14b and larger models for higher tool limits
- Test with `num_ctx=32768` (currently 8192) — more context may help
- Benchmark llama.cpp server directly (same engine, more control)
- Consider MoE models (qwen3:30b-a3b) which may handle more tools
