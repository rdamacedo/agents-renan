# Multi-Agent Council — Feasibility & Requirements

**Date**: 2025-07-24  
**Hardware**: MacBook Pro M4, 24GB unified memory  
**Model**: gemma4 (8.0B, Q4_K_M, ~60 t/s generation)

---

## Goal

Enable multiple specialist agents to review each other's work and reach better conclusions — a "council" pattern where agents interact to validate decisions.

---

## Current State

### What We Have
- **Main agent** (default persona) handles user requests with 22 tools
- **2 sub-agents** available as delegation tools:
  - `Ask_Software_Architect` — design reasoning
  - `Ask_Planner` — plan creation and tracking
- **One-way delegation**: main agent calls sub-agent → gets response → continues
- **No interaction between sub-agents** — they never see each other's output
- **No review step** — work is done and returned without validation

### What's Missing
- Agents can't critique each other's output
- No synthesis step that merges multiple perspectives
- No structured verdict format (pass/fail/concerns)
- No parallel execution of reviewers

---

## Proposed Patterns (Simple → Complex)

### Pattern 1: Post-Task Review Council ← RECOMMENDED START

```
User request
    │
    ▼
Main Agent does the work → produces result
    │
    ▼
council_review tool triggered (manually or auto for complex tasks)
    │
    ├── Architect Agent: "Is the design sound?"
    ├── Planner Agent: "Does this match the plan?"
    └── (optional) Devil's Advocate: "What could go wrong?"
    │
    ▼
Synthesizer: merges reviews → structured verdict
    │
    ▼
User sees: result + council verdict
```

**Why start here:**
- Agents don't need to debate — they just check from their angle
- gemma4 is good at focused analysis with a specific lens
- Each reviewer gets bounded context (the work output + their persona prompt)
- Can run reviewers in parallel via Ollama (proven 5.7x speedup)

**Estimated latency:** ~20-25s (parallel reviewers) + ~10s (synthesizer) = ~30-35s total

### Pattern 2: Sequential Refinement

```
User request → Agent A proposes → Agent B critiques → Agent A revises → done
```

- 2-3 rounds max
- Each round ~15-20s = 45-60s total
- Risk: gemma4 may just agree with itself (8B models tend to be agreeable)

### Pattern 3: Parallel Debate (Advanced)

```
User request → 3 agents propose independently → debate moderator identifies conflicts → targeted follow-up → consensus
```

- Most capable but slowest (~90s+)
- Requires strong reasoning to identify genuine disagreements
- Likely too ambitious for gemma4 8B

---

## Hardware Constraints

| Constraint | Impact | Mitigation |
|-----------|--------|------------|
| **Single GPU (M4)** | Only one model loaded at a time; all agents share the same gemma4 instance | Fine — Ollama handles concurrent requests to the same model |
| **24GB unified memory** | gemma4 uses ~10.6GB VRAM; no room for a second model | All agents use the same model, different prompts (already how it works) |
| **8192 context window** | Each reviewer must fit: work output + persona prompt + review instructions in ~8K tokens | Truncate/summarize work output if too long; keep review prompts short |
| **~60 t/s generation** | Each agent response ~10-20s | Run reviewers in parallel (Ollama proven at 5.7x for 8 concurrent) |
| **gemma4 reasoning depth** | 8B model may not produce genuinely critical reviews — tends to agree | Use structured review templates with specific checklist items to force evaluation |

---

## Implementation Requirements

### 1. New Persona: `reviewer.txt`
A focused review persona that checks work against specific criteria. Not a general assistant — a critic.

```
You are a Code Reviewer. Your job is to find problems, not praise.
Given the WORK OUTPUT below, evaluate it against these criteria:
1. Correctness: Does it do what was asked?
2. Completeness: Is anything missing?
3. Risks: What could break?
4. Alternatives: Is there a simpler/better approach?

Respond with a structured verdict:
- PASS / CONCERNS / FAIL
- Findings (bullet points, severity-tagged)
```

### 2. New Tool: `council_review`
A tool the main agent (or user) can invoke to trigger a review council.

```python
@tool
def council_review(work_description: str, work_output: str) -> str:
    """Submit completed work to a council of specialist agents for review."""
    # 1. Spin up 2-3 reviewer agents in parallel (asyncio.gather)
    # 2. Each gets: work_description + work_output + their persona prompt
    # 3. Collect structured verdicts
    # 4. Synthesizer merges into final verdict
    # 5. Return consolidated review
```

### 3. Structured Review Output
Each reviewer returns JSON-like structured output:

```
## Review: [Persona Name]
**Verdict**: PASS | CONCERNS | FAIL
### Findings:
- [CRITICAL] ...
- [WARNING] ...
- [ADVISORY] ...
### Recommendation:
...
```

### 4. Parallel Execution
Use `asyncio.gather` to run reviewers concurrently via Ollama:

```python
results = await asyncio.gather(
    run_reviewer("software_architect", work_desc, work_output),
    run_reviewer("planner", work_desc, work_output),
    run_reviewer("reviewer", work_desc, work_output),  # new critic persona
)
```

### 5. Synthesizer Step
A final LLM call that merges reviewer outputs:

```python
synthesis_prompt = f"""
You are a Review Synthesizer. Three reviewers evaluated this work:
{formatted_reviews}

Produce a final verdict:
- Overall: PASS / CONCERNS / FAIL
- Key findings (deduplicated, severity-ranked)
- Action items (if any)
"""
```

---

## What We DON'T Need

- **Vector DB / embeddings** — reviewers get work output directly, no retrieval needed
- **New models** — all reviewers use the same gemma4 instance with different prompts
- **Complex orchestration framework** — `asyncio.gather` + existing `create_agent` is enough
- **Persistent state between reviews** — each review is one-shot

---

## Risks & Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| gemma4 produces empty/agreeable reviews ("looks good!") | HIGH | Use structured templates with mandatory checklist items; explicitly instruct "find at least 1 concern" |
| Context window overflow (work output too large) | MEDIUM | Truncate work output to ~4000 tokens; summarize if needed |
| Latency too high for interactive use | MEDIUM | Only trigger council for significant changes; make it opt-in (user calls it explicitly) |
| Reviewers contradict each other without substance | MEDIUM | Synthesizer resolves conflicts; if all say PASS, it's PASS |
| Infinite loops if council is in the agent's tool loop | LOW | council_review is a standalone tool — no recursion into the agent graph |

---

## Implementation Plan

| Step | Task | Effort |
|------|------|--------|
| 1 | Create `personas/reviewer.txt` with critic persona | Small |
| 2 | Create `tools/code/council_review.py` with parallel reviewer execution | Medium |
| 3 | Add `council_review` to `TOOL_CATEGORIES` and `_INTENT_SIGNALS` | Small |
| 4 | Test with a real task: write code → council reviews it | Medium |
| 5 | Tune reviewer prompts based on output quality (iterative) | Medium |
| 6 | Add Chainlit UI integration (show reviews as expandable steps) | Small |

---

## Success Criteria

1. Council produces reviews that identify at least 1 genuine concern per task
2. Total latency under 45 seconds for a 3-reviewer council
3. Reviews are structured and actionable (not vague praise)
4. No regressions in existing agent behavior (council is additive)
5. User can opt-in to council review (not forced on every interaction)
