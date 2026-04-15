# Phase 2: Model Selection for Tool Calling

## Tasks

### TASK-2.1: Research Tool-Calling-Capable Models
- [ ] Identify models known for reliable tool/function calling
- [ ] Candidates: Qwen3-Coder, Mistral-Nemo-12B, Hermes-3, Command-R
- [ ] Check GGUF availability and quantization options
- [ ] Check if models fit in 24GB (Mac) and 24GB VRAM (A10G)

### TASK-2.2: Test MoE Models
- [ ] Pull `qwen3:30b-a3b` (MoE: 30B total, 3B active = fast inference)
- [ ] Benchmark latency and tool calling reliability
- [ ] Compare against mistral:7b baseline

### TASK-2.3: Test Larger Dense Models
- [ ] Test phi4:14b with tool calling (already installed)
- [ ] Test deepseek-coder-v2 with tool calling (already installed)
- [ ] Identify the best quality/speed tradeoff

### TASK-2.4: Model Recommendation
- [ ] Document best model for: fast tasks, complex tasks, tool-heavy tasks
- [ ] Update MODEL_TIERS in main.py based on findings
- [ ] Consider "cheap" vs "expensive" tier using different models
