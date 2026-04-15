# Phase 1 — MCP Server Scaffold

> Set up the FastMCP server entry point with minimal viable configuration. Verify it starts and responds to initialization + `tools/list`.

## Tasks

- [ ] **1.1** Add `mcp[cli]` to `requirements.txt` (the Python MCP SDK with CLI tools)
- [ ] **1.2** Create `mcp_server.py` at project root with:
  - `FastMCP("agents-renan")` instance
  - A single hardcoded test tool (`ping` → returns "pong") to verify the pipeline
  - `mcp.run(transport="stdio")` entry point
  - Proper logging to stderr (never stdout — it breaks STDIO transport)
- [ ] **1.3** Verify the server starts: `python mcp_server.py` (should block waiting for MCP client)
- [ ] **1.4** Test with MCP Inspector: `mcp dev mcp_server.py` — confirm `tools/list` returns the ping tool and `tools/call` returns "pong"
- [ ] **1.5** Add `sys.path` setup so `tools/` package is importable from `mcp_server.py` (same pattern as `src/app.py`)

## Acceptance
- `python mcp_server.py` starts without errors
- `mcp dev mcp_server.py` opens the inspector; the `ping` tool appears and returns "pong" when called
- No interference with existing Chainlit app (`chainlit run src/app.py` still works)
