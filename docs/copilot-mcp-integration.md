# Copilot ↔ Ikigai Agent — MCP Integration Guide

## What This Does

Exposes your local agent's 28 tools as an **MCP (Model Context Protocol) server** that GitHub Copilot Chat in VS Code can call directly. Copilot uses its own models (Claude, GPT-4o) for reasoning but delegates execution to your local tools — shell commands, codebase exploration, Jira, knowledge base, git, etc.

**Result:** Copilot gains access to your local environment through your agent's tools, for free, running on your hardware.

---

## Architecture

```mermaid
graph LR
    subgraph VS Code
        Copilot["Copilot Chat<br/>(Claude / GPT-4o)<br/>Reasoning + UI"]
    end

    subgraph Local Machine
        MCP["mcp_server.py<br/>(stdio)"]
        subgraph Tools["28 Tools"]
            Shell["Shell<br/>run_shell_command<br/>python_exec"]
            FS["Filesystem<br/>read / write / edit<br/>grep / glob / list"]
            Code["Code<br/>explore_codebase<br/>git_status / diff / log"]
            Web["Web<br/>web_search<br/>fetch_url / ingest"]
            KB["Knowledge<br/>search_knowledge_base"]
            Jira["Jira<br/>6 CRUD tools"]
            Utils["Utils<br/>calculator / datetime / json"]
        end
        Ollama["Ollama<br/>(gemma4)"]
    end

    Copilot -- "MCP stdio" --> MCP
    MCP --> Shell & FS & Code & Web & KB & Jira & Utils
    MCP -. "ask_agent<br/>(optional)" .-> Ollama
```

---

## Prerequisites

- VS Code with GitHub Copilot Chat extension
- Python venv at `/Users/rdamacedo/agents-renan/venv`
- `mcp` SDK already installed (v1.27.0 confirmed)
- Ollama running with gemma4 loaded (only needed for the `ask_agent` delegation tool)

---

## Step 1 — Create the MCP Server (`mcp_server.py`)

Create a file `mcp_server.py` at the project root. It wraps your existing LangChain `@tool`-decorated functions as MCP tools using the `mcp` SDK.

**Key design decisions:**

| Decision | Approach |
|---|---|
| Transport | `stdio` — Copilot spawns the process, no port needed |
| Tool wrapping | Import tools via `discover_tools()`, auto-register each |
| Agent delegation | Optional `ask_agent` tool that sends a prompt to gemma4 |
| Safety | Shell/write tools included (Copilot already has these natively) |

**Skeleton:**

```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import asyncio
import json
from tools import discover_tools

app = Server("ikigai-agent")

# Auto-discover all LangChain tools
_lc_tools = {t.name: t for t in discover_tools()}

@app.list_tools()
async def list_tools() -> list[Tool]:
    """Expose each LangChain tool as an MCP tool."""
    mcp_tools = []
    for t in _lc_tools.values():
        # Convert LangChain tool schema → MCP Tool
        schema = t.args_schema.schema() if t.args_schema else {"properties": {}, "type": "object"}
        mcp_tools.append(Tool(
            name=t.name,
            description=t.description or "",
            inputSchema=schema,
        ))
    return mcp_tools

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Route MCP tool calls to LangChain tool functions."""
    tool = _lc_tools.get(name)
    if not tool:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]
    try:
        result = tool.invoke(arguments)
        return [TextContent(type="text", text=str(result))]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {e}")]

async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

### Optional: `ask_agent` Delegation Tool

Add a tool that delegates full reasoning tasks to your local gemma4:

```python
from main import create_agent, get_auto_model
from tools import discover_tools, filter_tools_for_message

@app.call_tool()  # Add inside the existing call_tool or register separately
async def ask_agent(prompt: str) -> str:
    """Delegate a complex task to the local Ikigai agent (gemma4 via Ollama)."""
    base_tools = discover_tools()
    filtered = filter_tools_for_message(prompt, base_tools)
    model = get_auto_model("default")
    agent = create_agent("default", model, filtered)
    result = await agent.ainvoke({"messages": [("user", prompt)]})
    return result["messages"][-1].content
```

This lets Copilot say: *"Let me delegate this to the local agent"* — free inference on your M4.

---

## Step 2 — Configure VS Code

Add to your VS Code settings (`.vscode/settings.json` or User Settings):

```jsonc
{
  "github.copilot.chat.mcp.servers": [
    {
      "name": "ikigai-agent",
      "type": "stdio",
      "command": "/Users/rdamacedo/agents-renan/venv/bin/python",
      "args": ["/Users/rdamacedo/agents-renan/mcp_server.py"],
      "env": {
        "PYTHONPATH": "/Users/rdamacedo/agents-renan"
      }
    }
  ]
}
```

Or use the project-level `.vscode/mcp.json` (recommended):

```json
{
  "servers": {
    "ikigai-agent": {
      "type": "stdio",
      "command": "${workspaceFolder}/venv/bin/python",
      "args": ["${workspaceFolder}/mcp_server.py"],
      "env": {
        "PYTHONPATH": "${workspaceFolder}"
      }
    }
  }
}
```

---

## Step 3 — Test

1. **Restart VS Code** (or reload window: `Cmd+Shift+P` → "Reload Window")
2. Open Copilot Chat in **Agent mode** (the `@` icon should show `ikigai-agent`)
3. Try: *"Use ikigai-agent to search the knowledge base for architecture"*
4. Try: *"Run `git status` using the ikigai agent tools"*
5. Check the MCP tool calls appear in Copilot's step-by-step output

### Troubleshooting

| Issue | Fix |
|---|---|
| Tools don't appear | Check `mcp_server.py` runs standalone: `venv/bin/python mcp_server.py` — should hang waiting for stdio |
| Import errors | Ensure `PYTHONPATH` includes the project root |
| Ollama not responding | Only needed for `ask_agent` — other tools work without it |
| Timeout on tool calls | Increase Copilot's MCP timeout in settings, or reduce tool output size |

### Verify MCP server standalone:

```bash
cd /Users/rdamacedo/agents-renan
source venv/bin/activate
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | python mcp_server.py
```

Should return a JSON response with server capabilities.

---

## Which Tools Copilot Gets

| Category | Tools | Notes |
|---|---|---|
| **Shell** | `run_shell_command`, `python_exec` | 30s timeout each |
| **Filesystem** | `read_file`, `write_file`, `edit_file`, `list_directory`, `grep_search`, `glob_search` | Copilot has its own — yours add line ranges, depth control |
| **Code** | `analyze_code_structure`, `explore_codebase`, `git_status`, `git_diff`, `git_log`, `git_commit` | Your `explore_codebase` is unique — LLM-guided exploration |
| **Web** | `web_search`, `fetch_url`, `ingest_to_kb` | DuckDuckGo search, no API key |
| **Knowledge** | `search_knowledge_base` | Your local KB with fuzzy matching |
| **Jira** | 6 tools (get, search, sprint, comment, transition, create) | Requires env vars |
| **Utils** | `calculator`, `get_datetime`, `json_tool` | Safe math eval, timezone-aware |
| **Comms** | `draft_professional_message` | Template-based drafting |
| **Delegation** | `ask_agent` (optional) | Full gemma4 reasoning — free local LLM |

**Total: 28 tools + 1 optional delegation tool**

---

## Security Notes

- All tools run locally — no data leaves your machine (except `web_search`/`fetch_url`)
- Shell commands have a 30s timeout and Copilot confirms before running
- `git_commit` blocks `git add .` / `--all` patterns
- Jira tools require explicit env var configuration
- The `ask_agent` delegation stays fully local (Ollama)

---

## What's Different From Native Copilot Tools

| Feature | Copilot Native | Your MCP Tools |
|---|---|---|
| Shell | `run_in_terminal` (interactive) | `run_shell_command` (returns output directly) |
| Codebase search | `semantic_search`, `grep_search` | `explore_codebase` (multi-step: structure → grep → read, LLM-guided) |
| Git | Basic via terminal | Dedicated `git_status`, `git_diff`, `git_log`, `git_commit` with safety guards |
| Knowledge base | None | `search_knowledge_base` with fuzzy matching on local KB |
| Jira | None | Full CRUD: issues, sprints, comments, transitions |
| Web search | `fetch_webpage` | `web_search` (DuckDuckGo) + `fetch_url` + `ingest_to_kb` |
| Local LLM | None | `ask_agent` — delegate to gemma4 for free inference |
