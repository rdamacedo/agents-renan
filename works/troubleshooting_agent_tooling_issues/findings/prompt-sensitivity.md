# Finding: System Prompt Sensitivity on mistral:7b

**Date discovered:** 2025-07-21  
**Severity:** Critical — breaks all tool calling  
**Method:** Bisection testing on raw Ollama `/api/chat` endpoint

---

## Summary

Specific words and phrases in the system prompt cause mistral:7b to describe tools as text instead of emitting native `tool_calls`. This is a model-level behavior — it happens at the raw API, not a LangChain issue.

## Bisection Results

### Prompts that WORK (tool_calls emitted correctly)

```
"You are a helpful coding assistant. Be concise."
"You are a helpful assistant that manages plans. Be concise."
"You are a helpful assistant that drafts professional messages. Be concise."
"You are a helpful assistant for software projects. Be concise."
```

### Prompts that FAIL (model outputs JSON text instead of tool_calls)

```
"You are a software architect. Be concise."
"You are a helpful assistant. Perform code review."
"You are a helpful assistant. Never output JSON."
"You are a helpful coding assistant. Be concise. Use search_knowledge_base to find info."
```

### Toxic patterns identified

| Pattern | Effect |
|---------|--------|
| `"Architect"` | Model starts generating design docs |
| `"software architect"` | Same — role word triggers generation mode |
| `"design"` | Triggers code generation instead of tool calls |
| `"code review"` | Model describes code instead of calling tools |
| Tool name in prompt | Model describes the tool instead of calling it |
| `"NEVER output JSON"` | Paradoxically makes model output JSON text |
| XML/JSON templates | Model fills templates instead of tool calling |
| OPERATING RULES blocks | General confusion; model ignores tools |

## Hypothesis

Mistral's instruction-tuned model has learned patterns:
- "Architect" + "design" → generate detailed analysis (no tool needed)
- Tool name in context → describe tool capability (not call it)
- "NEVER do X" → model focuses on X and does it

This is consistent with the model's RLHF training — it learned to be helpful by generating content, not by deferring to tools.

## Safe Pattern Template

```
"You are a helpful [GENERIC_NOUN]. Be concise."
```

Where GENERIC_NOUN ∈ {"coding assistant", "assistant that manages plans", "assistant that drafts professional messages", "assistant for software projects"}.

**Rules:**
1. No tool names anywhere in the system prompt
2. No domain-specific role words (architect, designer, reviewer)
3. No structured output templates
4. No meta-instructions about what NOT to do
5. Keep it under 20 words
