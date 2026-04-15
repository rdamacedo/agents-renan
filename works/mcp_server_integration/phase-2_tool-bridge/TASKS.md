# Phase 2 — Tool Bridge (LangChain → MCP)

> Create an adapter that automatically converts all LangChain `@tool`-decorated functions into MCP tools. Zero modifications to existing tool source files.

## Tasks

- [ ] **2.1** Create `tools/_mcp_bridge.py` with a `register_langchain_tools(mcp_server, tools)` function that:
  - Iterates over each `BaseTool` from `discover_tools()`
  - Extracts `name`, `description`, and `args_schema` (Pydantic model) from each LangChain tool
  - Registers an equivalent MCP tool via `@mcp.tool()` dynamically (using `mcp.add_tool()` or equivalent)
  - Handles both sync and async tool functions
  - Maps LangChain tool input schema → MCP JSON Schema for `inputSchema`
- [ ] **2.2** Update `mcp_server.py` to:
  - Import `discover_tools` and `register_langchain_tools`
  - Call `register_langchain_tools(mcp, discover_tools())` at startup
  - Remove the hardcoded `ping` test tool
- [ ] **2.3** Verify all tools appear in `mcp dev mcp_server.py` → `tools/list`
  - Expected: ~20 tools (run_shell_command, read_file, write_file, edit_file, list_directory, glob_search, grep_search, fetch_url, web_search, ingest_to_kb, explore_codebase, analyze_code_structure, git_status, git_diff, git_log, git_commit, search_knowledge_base, draft_professional_message, python_exec, calculator, get_datetime, json_tool, jira_*)
- [ ] **2.4** Test calling each tool category through MCP Inspector:
  - `read_file` with a known file path
  - `list_directory` with `.`
  - `grep_search` with a pattern
  - `calculator` with a simple expression
  - `get_datetime` with no args
- [ ] **2.5** Handle edge cases in the bridge:
  - Tools with optional parameters (default values)
  - Tools that return non-string results (ensure string conversion)
  - Error propagation (tool errors → MCP error responses, not server crashes)

## Acceptance
- All tools from `discover_tools()` appear in MCP `tools/list`
- Each tool is callable via MCP `tools/call` with correct parameters
- Tool descriptions and parameter schemas are accurate
- Errors in tool execution return proper MCP error content (not crash the server)
- Existing tool files are completely unchanged
