# Phase 5 — Testing & Documentation

> Integration tests, error handling hardening, and user-facing documentation.

## Tasks

### Testing

- [ ] **5.1** Create `tests/test_mcp_server.py` with integration tests:
  - Server starts without errors
  - `tools/list` returns expected tool count
  - Each tool's `inputSchema` is valid JSON Schema
  - Tool call with valid params returns content
  - Tool call with invalid params returns error (not crash)
  - Resources list includes KB articles
  - Prompts list includes all personas
- [ ] **5.2** Test with MCP Inspector (`mcp dev mcp_server.py`) — full walkthrough:
  - Initialize → list tools → call each tool → list resources → read resources → list prompts → get prompts
- [ ] **5.3** Security review:
  - `run_shell_command` and `python_exec` descriptions clearly state they execute arbitrary code
  - MCP hosts will prompt user confirmation for these (standard MCP behavior)
  - No secrets/credentials leaked in tool descriptions or resource content
  - Tool inputs are the same validated inputs as the LangChain versions (no bypass)

### Documentation

- [ ] **5.4** Update `README.md` with MCP server section:
  - What it is and why
  - Quick start: `pip install "mcp[cli]"` → `python mcp_server.py`
  - How to connect from Copilot, OpenCode, Claude Desktop
  - Available tools, resources, and prompts
- [ ] **5.5** Create `docs/mcp-server.md` with detailed documentation:
  - Architecture diagram
  - How the tool bridge works
  - How to add new tools (same as before — drop a file, it auto-registers in both Chainlit and MCP)
  - Troubleshooting common issues
  - How to test with MCP Inspector
- [ ] **5.6** Update `kb/project-overview.md` to mention MCP server capability

## Acceptance
- All tests pass
- MCP Inspector walkthrough completes without errors
- README has clear setup instructions for all three hosts
- Detailed docs explain the architecture and extension points
- No security issues in tool exposure
