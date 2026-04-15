# Phase 3 — Architecture Optimizations

**Status:** DONE ✅

## Tasks

### TASK-3.1: Single-model strategy ✅
**Files:** `start.sh`, `.env.example`, `ui.py`
**Done:** Added `OLLAMA_MAX_LOADED_MODELS=1` to `.env.example` and `start.sh`.
Sub-agents in `ui.py` now use the same model as the parent (no more routing to
different models for planner/architect).

### TASK-3.2: Cache sub-agent instances ✅
**File:** `ui.py`
**Done:** `setup_agent()` pre-builds `architect_agent` and `planner_agent` once at
session init. Closures reference cached instances instead of calling `create_agent()`
on every tool invocation. Zero model load overhead on delegation.

### TASK-3.3: Create benchmark script ✅
**File:** `bench.py`
**Done:** Created earlier in Phase 1. Measures cold/warm latency, cached prompt,
generation speed.
