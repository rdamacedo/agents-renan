# Sync with Ikigai — Master Plan

> Bring the highest-impact assets from `core-ikigai/ai-assets` into `agents-renan`.
> Everything stays **open source**, **local-first** (Ollama), and **independent**.

## Source Assets

| Asset | Path | What We Take |
|-------|------|--------------|
| Ikigai Theme | `ai-assets/ikigai-web-app/branding/ikigai_theme.py` | Color tokens, typography, dark UI |
| Agent Orchestration | `ai-assets/opencode-config/agents/` | Delegation patterns, cost-aware routing |
| Coding Guidelines | `ai-assets/projectcore/core-guidelines/` | Architecture, SOLID, TDD → local KB |
| KB Generator | `ai-assets/agent-kb-generator/` | 3-layer knowledge base structure |

## Phases

| Phase | Folder | Status | Summary |
|-------|--------|--------|---------|
| 1 | [phase-1_ui-and-reasoning/](phase-1_ui-and-reasoning/) | `DONE` | Ikigai theme + visible chain-of-thought |
| 2 | [phase-2_skills-and-kb/](phase-2_skills-and-kb/) | `DONE` | KB, tools, planner persona, cost routing |
| 3 | [phase-3_self-improving-kb/](phase-3_self-improving-kb/) | `DONE` | Agent builds & maintains its own KB |

## Target Architecture

```
agents-renan/
├── main.py                    # Agent factory + model-per-persona
├── tools.py                   # All tools (shell, explore, KB, ingest)
├── ui.py                      # Chainlit UI + streaming steps
├── public/theme.css           # Ikigai dark theme
├── personas/                  # System prompts per role
├── kb/                        # 3-layer local knowledge base
│   ├── KB_INDEX.md            # Layer 1: always in context
│   └── *.md                   # Layer 2: topic files
├── plans/                     # Agent-generated implementation plans
└── works/                     # Human project plans (this folder)
```

## Principles

- **Ollama only** — no cloud LLM, no API keys
- **LangChain + LangGraph** — Apache 2.0
- **Chainlit** — Apache 2.0
- **Local KB** — plain Markdown files, no vector DB
- **Tools** — pure Python + subprocess
