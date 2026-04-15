# Phase 1: Benchmarks & llama.cpp Direct

## Tasks

### TASK-1.1: Baseline Ollama Benchmarks ✅
- [x] Run `bench.py --all` to get latencies for all 8 models
- [x] Test tool calling at raw API level for each model (1 tool, 5 tools, 12 tools, 28 tools)
- [x] Record: prompt eval speed (tokens/s), generation speed (tokens/s), tool call success rate
- [x] Document results in `findings/benchmark-results.md`

### TASK-1.2: Install llama-server ✅
- [x] `brew install llama.cpp` (already available at /opt/homebrew/bin/llama-server)
- [x] Reuse Ollama GGUF blobs (no separate download needed)
- [x] Start server: `llama-server -m <gguf> --port 8090 --ctx-size 32768 --parallel 4 -ngl 99 --cont-batching`
- [x] Note: `--flash-attn` causes startup failure on M4, removed

### TASK-1.3: llama-server Benchmarks ✅
- [x] Tested via OpenAI-compatible /v1/chat/completions endpoint
- [x] Tool calling: 4/4 pass (1, 5, 12, 28 tools) — same as Ollama
- [x] Concurrent: 4x parallel tool-calling = 3.95x speedup (near-linear!)
- [x] Concurrent: 4x parallel simple = 1.6x speedup

### TASK-1.4: Compare & Document ✅
- [x] Side-by-side comparison table in `findings/benchmark-results.md`
- [x] Tool calling is model-dependent, not backend-dependent (same results)
- [x] llama-server parallel mode confirmed working for multi-user
- [x] Recommendation: Ollama for dev, llama-server for multi-user deployment

### TASK-1.5: LangChain Integration Test ✅
- [x] Installed `langchain-openai` for ChatOpenAI compatibility
- [x] ChatOpenAI with base_url=http://localhost:8090/v1 → basic + bind_tools works
- [x] Full create_react_agent via ChatOpenAI → loops (llama-server chat template issue)
- [x] ChatOllama with llama3.2 → full agent works perfectly (3.58s)
- [x] ChatOllama with gemma4 → full agent works (15.14s)
- [x] MODEL_TIERS updated: cheap=llama3.2, expensive=gemma4
- [x] 117 unit tests pass, 1 flaky integration test (model behavior diff)
