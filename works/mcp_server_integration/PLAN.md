# MCP Server Integration — Plan

> **Goal**: Expose the agents-renan toolset as an **MCP (Model Context Protocol) server** so it can be consumed by GitHub Copilot (VS Code Agent Mode), OpenCode, Claude Desktop, and any other MCP-compatible host — without modifying the existing Chainlit UI or CLI flows.

## Why MCP?

MCP is the universal integration path. It works with:
- **GitHub Copilot** — VS Code natively supports MCP servers in Agent Mode (`.vscode/mcp.json`)
- **OpenCode** — supports MCP servers via `mcp.json` configuration
- **Claude Desktop / Claude Code** — the original MCP host
- **Any future MCP client** — the protocol is an open standard

The alternative (VS Code Chat Participant extension) would require building and maintaining a full VS Code extension with TypeScript — far more effort for a single-host solution.

## Current State

- **20+ LangChain tools** in `tools/` with auto-discovery (`discover_tools()`)
- Tools organized in 8 categories: shell, filesystem, web, code, knowledge, comms, utils, jira
- Each tool is a `@tool`-decorated function with typed parameters and docstrings
- **Chainlit UI** for web chat + **CLI** (`main.py`) for terminal use
- **Ollama** LLM backend with multi-persona agents (default, software_architect, planner)
- **Subagent delegation** built into the agent graph

## Target State

```
agents-renan/
    mcp_server.py                 # FastMCP server — exposes tools, resources, prompts
    .vscode/mcp.json              # Copilot Agent Mode config (auto-detected by VS Code)
    .opencode/mcp.json            # OpenCode config
    tools/
        _mcp_bridge.py            # LangChain @tool → MCP @mcp.tool() adapter
        ...existing tools...
    personas/
        ...existing personas...   # Exposed as MCP prompts
    kb/
        ...existing kb...         # Exposed as MCP resources
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│  MCP Hosts (choose any)                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │
│  │ Copilot  │  │ OpenCode │  │  Claude   │  │ Other  │ │
│  │ (VSCode) │  │          │  │ Desktop   │  │        │ │
│  └────┬─────┘  └────┬─────┘  └────┬──────┘  └───┬────┘ │
│       │              │             │             │       │
│       └──────────────┴─────┬───────┴─────────────┘       │
│                            │ MCP Protocol (stdio)        │
│                      ┌─────▼──────┐                      │
│                      │ mcp_server │                      │
│                      │  .py       │                      │
│                      └─────┬──────┘                      │
│                            │                              │
│              ┌─────────────┼─────────────┐               │
│              │             │             │               │
│        ┌─────▼──┐   ┌──────▼──┐   ┌──────▼──┐           │
│        │ Tools  │   │Resources│   │ Prompts │           │
│        │ (20+)  │   │  (KB)   │   │(Personas│           │
│        └────────┘   └─────────┘   └─────────┘           │
└─────────────────────────────────────────────────────────┘
```

### MCP Primitives Mapping

| MCP Primitive | Source                     | What it exposes                                    |
|---------------|----------------------------|----------------------------------------------------|
| **Tools**     | `tools/*/*.py`             | All 20+ LangChain tools → MCP tools               |
| **Resources** | `kb/*.md`                  | Knowledge base articles as readable resources      |
| **Prompts**   | `personas/*.txt`           | System prompts as reusable prompt templates        |

### Key Design Decisions

1. **Bridge pattern, not rewrite** — A thin adapter converts existing LangChain `@tool` functions to MCP `@mcp.tool()` at registration time. Zero changes to existing tool code.
2. **STDIO transport** — Local process, fastest path, works with all hosts.
3. **No Ollama dependency in MCP server** — The MCP server exposes *tools/resources/prompts only*. The LLM is provided by the host (Copilot uses its own model, Claude Desktop uses Claude, etc.). The agent chain/LangGraph logic stays in `src/app.py` for the Chainlit UI.
4. **Security boundary** — `run_shell_command` and `python_exec` require user confirmation in MCP hosts (tools are called with user approval by default in Copilot/Claude).

## Phases

### Phase 1 — MCP Server Scaffold
Set up the FastMCP server entry point, install dependencies, verify it starts and responds to `tools/list`.

### Phase 2 — Tool Bridge
Create the LangChain → MCP tool adapter. Register all discovered tools automatically. Verify each tool is callable via MCP.

### Phase 3 — Resources & Prompts
Expose KB articles as MCP resources. Expose personas as MCP prompt templates.

### Phase 4 — Copilot & OpenCode Configuration
Create `.vscode/mcp.json` for Copilot Agent Mode. Create `.opencode/mcp.json` for OpenCode. Test end-to-end in both hosts.

### Phase 5 — Testing & Documentation
Integration tests with MCP Inspector. Update README and docs. Add usage examples.

## Requirements

### Functional
- All existing tools callable via MCP `tools/call`
- KB articles browseable via MCP `resources/list` + `resources/read`
- Personas available as MCP prompt templates
- Works with Copilot, OpenCode, and Claude Desktop simultaneously
- Existing Chainlit UI and CLI unaffected

### Non-Functional
- No changes to existing tool source files
- Startup time < 2 seconds
- Tool call latency overhead < 100ms (bridge only, not tool execution)
- Python 3.10+ compatible
- Single `uv run mcp_server.py` or `python mcp_server.py` to start
