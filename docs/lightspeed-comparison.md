# Lightspeed vs agents-renan — Comparison

**Date**: 2025-07-24

---

## What Each Project Does

| | **agents-renan** | **lightspeed** |
|-|-----------------|----------------|
| **Purpose** | General-purpose local coding assistant (interactive chat) | Automated PR review platform — "Council of Reviewers" |
| **Interaction** | User chats, agent acts | CI/CD trigger or Studio one-shot; no ongoing conversation |
| **Scope** | Swiss Army knife: files, shell, git, web, KB, comms, math | Narrow focus: read PR diff → produce structured review findings |

---

## Architecture

| Aspect | **agents-renan** | **lightspeed** |
|--------|-----------------|----------------|
| **LLM Backend** | Ollama (local, free) — gemma4 8B | OpenRouter (cloud, paid) — Claude Sonnet/Opus |
| **Framework** | LangGraph + LangChain (Python) | OpenCode (proprietary agent runtime, Go binary) |
| **UI** | Chainlit chat (localhost:8000) | Next.js Studio web app + GitHub Actions CI mode |
| **Agent Model** | Single main agent + 2 sub-agents (architect, planner) via delegation tools | Multi-agent council: Secretary proposes agents → deterministic orchestrator runs them |
| **Tool Calling** | Native LLM tool_calls via Ollama API | ReAct loop mediated by OpenCode (not native Claude tool_use) |
| **Distribution** | Local Python venv, single machine | Dockerized agents as versioned images via GHCR |
| **Memory** | LangGraph MemorySaver (per-thread, persistent across turns) | Stateless agents; orchestrator-managed state files (GitHub artifacts / Inngest) |
| **Parallelism** | Ollama handles concurrent requests (5.7x at 8 parallel) | GitHub Actions matrix / Inngest parallel steps |

---

## Tools & Capabilities

### agents-renan — 22 tools (general purpose)

| Category | Tools |
|----------|-------|
| Filesystem | read_file, write_file, edit_file, list_directory, glob_search, grep_search |
| Shell | run_shell_command, python_exec |
| Git | git_status, git_diff, git_log, git_commit |
| Code | explore_codebase, analyze_code_structure |
| Web | web_search, fetch_url, ingest_to_kb |
| Knowledge | search_knowledge_base |
| Comms | draft_professional_message |
| Utils | calculator, get_datetime, json_tool |
| Delegation | Ask_Software_Architect, Ask_Planner |

### lightspeed — 7 tools (PR review focused)

| Tool | Purpose |
|------|---------|
| list_kb_files | List agent's knowledge base files |
| read_kb_file | Read specific KB files |
| search_code | Search PR codebase |
| read_file | Read files from the PR repo |
| run_command | Execute shell commands (sandboxed) |
| start_container | Launch Docker containers for tests |
| task | Spawn sub-agents for focused analysis |

### lightspeed — 11 skills (CLI integrations)

jira-cli, confluence-cli, glab-cli, argocd, enterprise-architect, extract-lessons, ikigai-github-terraform, ikigai-static-site, vault-sc-rollout, sc-time-travel, mermaid-sequence-diagram

---

## Key Differences

### 1. Complementary, Not Competing
- **agents-renan** = day-to-day dev assistant (you talk to it while coding)
- **lightspeed** = CI/CD review pipeline (runs when you push a PR)
- They solve different problems at different points in the workflow

### 2. Local vs Cloud
- agents-renan runs entirely local — no API keys, no cost, no data leaves the machine
- lightspeed requires OpenRouter API key + Claude credits (~$3-15/review depending on model tier)

### 3. Model Quality Gap
- gemma4 (8B, Q4_K_M) is good for tool routing and short tasks
- Claude Opus (unknown params, cloud) is vastly better at deep reasoning, multi-file analysis, architectural review
- This gap matters for review quality but not for task execution

### 4. Agent Orchestration
- agents-renan: main agent decides when to delegate (LLM-driven, ad-hoc)
- lightspeed: Secretary proposes council → deterministic orchestrator executes (two-tier, predictable)
- lightspeed's pattern is more robust — LLM decides WHAT, infrastructure decides HOW

### 5. KB Approach
- agents-renan: markdown files in `kb/`, searched by keyword match
- lightspeed: "Retrieval-Led Reasoning" — agent uses tools to browse KB, LLM decides what's relevant. AGENTS.md index file. 100% recall vs 79% for embedding-based search

---

## Can lightspeed use Ollama / gemma4?

**Technically possible, practically unusable.**

1. OpenRouter is hardcoded in every agent's `opencode.json` — must modify all configs + rebuild Docker images
2. Would need an OpenRouter-compatible API proxy in front of Ollama
3. gemma4 (8B) lacks the reasoning depth for lightspeed's tasks (deep architectural analysis, multi-file risk assessment, nuanced code review)
4. Context window: gemma4 at 8192 tokens vs Claude at 200K — PR diffs alone can exceed gemma4's capacity

---

## What agents-renan Could Adopt from lightspeed

| Pattern | Current State | Adoption Path |
|---------|--------------|---------------|
| Council of Reviewers | Single agent + 2 sub-agents (one-way delegation) | Build a `council_review` tool — see [multi-agent-council.md](multi-agent-council.md) |
| Secretary agent (triage) | `filter_tools_for_message()` keyword matching | Could add an LLM-based triage step (but adds latency) |
| Retrieval-Led Reasoning for KB | Keyword search via `search_knowledge_base` | Give agent `list_kb_files` + `read_kb_file` tools instead |
| Per-agent permissions | All agents share all tools | Add tool filtering per persona |
| Structured output (severity levels) | Free-form text responses | Add output schemas for review/analysis tasks |
| AGENTS.md KB index | KB_INDEX.md exists but basic | Compress KB into a navigable index the agent reads first |
