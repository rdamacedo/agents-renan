# Finding: KB Topic Suffix Breaks Tool Calling

**Date discovered:** 2025-07-21  
**Date fixed:** 2025-07-22  
**File:** `main.py` — `load_system_prompt()` function

---

## Problem

At import time, `main.py` scanned the `kb/` directory and built a suffix:

```python
_kb_topic_suffix = "\n\nKB topics: agent-tools-research, architecture, code-guidelines, tdd-workflow. Use search_knowledge_base to read them."
```

This was appended to **every** system prompt via `load_system_prompt()`:

```python
return prompt + _kb_topic_suffix
```

## Why It Breaks

The suffix contains the tool name `search_knowledge_base`. As documented in `prompt-sensitivity.md`, mentioning a tool name in the system prompt triggers mistral:7b to describe the tool instead of calling it.

Even with the minimal safe prompt `"You are a helpful coding assistant. Be concise."`, appending the KB suffix would produce:

```
You are a helpful coding assistant. Be concise.

KB topics: agent-tools-research, architecture, code-guidelines, tdd-workflow. Use search_knowledge_base to read them.
```

This combined prompt FAILS tool calling.

## Fix

Removed the entire `_kb_topic_suffix` mechanism from `main.py`. The function now returns just the base prompt:

```python
def load_system_prompt(persona="default"):
    filepath = f"personas/{persona}.txt" if persona != "default" else "system_prompt.txt"
    try:
        with open(filepath, "r") as f:
            prompt = f.read()
    except FileNotFoundError:
        prompt = "You are a helpful AI assistant."
    return prompt  # No suffix appended
```

## Impact

- KB topics are still discoverable via the `search_knowledge_base` tool itself
- The tool's description mentions it searches the KB — that's enough for the model
- No information was lost; the suffix was just noise that broke tool calling
