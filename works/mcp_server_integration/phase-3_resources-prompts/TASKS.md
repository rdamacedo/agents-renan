# Phase 3 — Resources & Prompts

> Expose the knowledge base as MCP resources and personas as MCP prompt templates. This gives MCP hosts context about the project beyond just tool calling.

## Tasks

### Resources (Knowledge Base)

- [ ] **3.1** Add MCP resource registration for KB articles:
  - List all `.md` files in `kb/` directory
  - Register each as a resource with URI pattern `kb://{filename}` (e.g., `kb://architecture.md`)
  - Resource `read` returns the full markdown content
  - Include the topic name from `KB_INDEX.md` as the resource description
- [ ] **3.2** Add a dynamic resource for KB index:
  - URI: `kb://index`
  - Returns the contents of `KB_INDEX.md` — serves as a table of contents
- [ ] **3.3** Verify resources in MCP Inspector:
  - `resources/list` shows all KB articles + index
  - `resources/read` for each resource returns correct content

### Prompts (Personas)

- [ ] **3.4** Add MCP prompt registration for each persona:
  - Read `personas/*.txt` files at startup
  - Register each as an MCP prompt template
  - Prompt name = filename without extension (e.g., `software_architect`, `planner`, `secretary`)
  - Prompt description = first line of the persona file (or a generated summary)
  - Prompt messages = `[{"role": "system", "content": <persona_content>}]`
- [ ] **3.5** Add a parameterized prompt for task delegation:
  - Name: `delegate_to_persona`
  - Arguments: `persona` (enum of available personas), `task` (string)
  - Returns system prompt from the selected persona + user message with the task
- [ ] **3.6** Verify prompts in MCP Inspector:
  - `prompts/list` shows all personas + delegate_to_persona
  - `prompts/get` for each returns correct message structure

## Acceptance
- All KB `.md` files appear as MCP resources
- Resource content matches actual file content
- All persona `.txt` files appear as MCP prompts
- `delegate_to_persona` prompt works with persona selection
- Adding a new `.md` to `kb/` or `.txt` to `personas/` auto-registers on next server start
