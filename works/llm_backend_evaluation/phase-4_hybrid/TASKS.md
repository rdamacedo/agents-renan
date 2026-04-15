# Phase 4: Hybrid Architecture

## Tasks

### TASK-4.1: Design Hybrid Routing
- [ ] Local LLM for fast/simple tasks (shell commands, file reads)
- [ ] Cloud LLM for complex tasks (architecture, multi-step reasoning)
- [ ] Define routing rules based on task complexity
- [ ] Update MODEL_TIERS to include remote models

### TASK-4.2: OpenRouter Integration
- [ ] Add OpenRouter as a LangChain provider
- [ ] Configure API key and model selection
- [ ] Test Claude Sonnet / GPT-4o-mini for complex tool calling
- [ ] Cost tracking per request

### TASK-4.3: Lightspeed Architecture Learnings
- [ ] Lightspeed (ikigai-digital) uses: OpenCode + OpenRouter + Docker
- [ ] KB via tool-calling (list/read files) — no vector DB
- [ ] Three-layer Docker build: KB → Agent → Bundle
- [ ] Evaluate: adopt Docker packaging for our agents?
- [ ] Evaluate: adopt OpenCode as runtime instead of LangChain?

### TASK-4.4: Multi-User Chainlit
- [ ] Research Chainlit multi-user authentication
- [ ] Session isolation per user
- [ ] Shared LLM backend (vLLM) with per-user agent state
- [ ] Deploy Chainlit behind reverse proxy (nginx/Caddy)

### TASK-4.5: OpenCode as Alternative Runtime
- [ ] Install OpenCode: `brew install anomalyco/tap/opencode`
- [ ] Configure with Ollama provider (localhost:11434)
- [ ] Test tool calling reliability vs our LangChain setup
- [ ] Evaluate: OpenCode handles 28+ tools better?
- [ ] Note: OpenCode suggests `num_ctx` 16k-32k for tool calling
