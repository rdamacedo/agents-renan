# Phase 4 — Copilot & OpenCode Configuration

> Create the host-specific configuration files so VS Code Copilot and OpenCode auto-detect the MCP server.

## Tasks

### GitHub Copilot (VS Code Agent Mode)

- [ ] **4.1** Create `.vscode/mcp.json` with the MCP server configuration:
  ```json
  {
    "servers": {
      "agents-renan": {
        "command": "python",
        "args": ["mcp_server.py"],
        "cwd": "${workspaceFolder}"
      }
    }
  }
  ```
  - Use `python` (not `uv`) since the project uses `pip` + `venv`
  - Alternatively support `uv run mcp_server.py` if `uv` is available
- [ ] **4.2** Test in VS Code Copilot Agent Mode:
  - Open the project in VS Code
  - Open Copilot Chat in Agent mode
  - Verify the tools icon shows "agents-renan" MCP server
  - Ask Copilot to use a tool (e.g., "list the files in this directory using the agent tools")
  - Confirm Copilot calls the MCP tool and gets results
- [ ] **4.3** Add `.vscode/settings.json` entry (if needed) to ensure MCP is enabled:
  ```json
  {
    "chat.mcp.enabled": true
  }
  ```

### OpenCode

- [ ] **4.4** Create `.opencode/mcp.json` (or `opencode.json` at root — follow OpenCode's format):
  ```json
  {
    "mcpServers": {
      "agents-renan": {
        "command": "python",
        "args": ["mcp_server.py"],
        "cwd": "."
      }
    }
  }
  ```
- [ ] **4.5** Test in OpenCode:
  - Open the project directory
  - Verify OpenCode detects the MCP server
  - Test tool calling from OpenCode chat

### Claude Desktop (bonus)

- [ ] **4.6** Document the Claude Desktop config snippet for users who want it:
  ```json
  {
    "mcpServers": {
      "agents-renan": {
        "command": "python",
        "args": ["/absolute/path/to/agents-renan/mcp_server.py"]
      }
    }
  }
  ```
  - Add to `claude_desktop_config.json` at `~/Library/Application Support/Claude/`

## Acceptance
- VS Code Copilot Agent Mode shows the MCP server and its tools
- Copilot can call tools and receive results
- OpenCode detects and uses the MCP server
- Claude Desktop config is documented (manual setup)
- All three hosts can use the same `mcp_server.py` — no host-specific code
