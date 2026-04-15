# Phase 1 — UI & Visible Reasoning

> **Goal:** You see the agent think, use tools, and show results — in an Ikigai-branded dark UI.

## Tasks

### 1.1 Ikigai Theme for Chainlit

- **Status:** `DONE`
- **Source:** `ai-assets/ikigai-web-app/branding/ikigai_theme.py`
- **Target:** `agents-renan/public/theme.css`
- **What:**
  - Extract color tokens: Cyan `#2DFFFF`, Purple `#7822FF`, Dark `#0C0028`
  - Create Chainlit-compatible CSS (not Streamlit's `data-testid` selectors)
  - Style: chat bubbles, input bar, sidebar, code blocks, buttons
  - Font: Inter from Google Fonts
- **Config changes:**
  - `.chainlit/config.toml` → `custom_css = "/public/theme.css"`
  - `.chainlit/config.toml` → `default_theme = "dark"`
  - `.chainlit/config.toml` → `name = "Ikigai Agent"`

### 1.2 Streaming Chain-of-Thought

- **Status:** `DONE`
- **Target:** `agents-renan/ui.py`
- **What:**
  - `cot = "full"` already set in config — tool calls show automatically
  - Add explicit `cl.Step` wrappers around tool executions for richer display
  - Show tool name, input, and output as collapsible blocks in the UI
  - Stream the final response token-by-token using `astream_events`
- **Depends on:** 1.1 (theme makes it readable)

### 1.3 Structured Tool Output

- **Status:** `DONE`
- **Target:** `agents-renan/tools.py`
- **What:**
  - `run_shell_command` → output wrapped in ` ```bash ` code block
  - `analyze_code_structure` → output wrapped in ` ```tree ` code block
  - `read_url_and_update_knowledge_base` → show source URL + summary
  - Consistent header format: `**Tool:** name | **Input:** value`
- **Depends on:** Nothing (can be done in parallel with 1.1)

## Acceptance Criteria

- [x] UI loads with dark Ikigai theme (purple/cyan accents)
- [x] Agent's tool calls are visible as expandable steps
- [x] Final response streams token-by-token
- [x] Tool outputs are formatted, not raw text dumps
