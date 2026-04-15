# Ikigai Agent — Getting Started Guide

A local autonomous AI agent that runs entirely on your machine using open-source LLMs via Ollama. No API keys, no cloud bills, full privacy.

---

## Architecture Overview

```mermaid
graph TB
    UI["🖥️ Chainlit UI<br/>http://localhost:8000<br/>Dark theme · Settings · Chat history"]
    
    UI -->|"astream_events (v2)"| Agent["🤖 LangGraph ReAct Agent<br/>System prompt + Persona + KB_INDEX"]
    
    Agent --> Ollama["🧠 Ollama<br/>(local LLM inference)"]
    Agent --> Router["⚡ Tool Router<br/>(28 auto-discovered tools)"]
    
    Router --> FS["📁 Filesystem<br/>read · write · edit<br/>list · glob · grep"]
    Router --> Shell["🐚 Shell & Git<br/>run_shell · python_exec<br/>git status/diff/log/commit"]
    Router --> Web["🌐 Web & Jira<br/>search · fetch · ingest<br/>jira read/search/comment"]
    Router --> Code["🔍 Code Analysis<br/>explore · analyze"]
    Router --> KB["📚 Knowledge Base<br/>search_kb · ingest_to_kb"]
    Router --> Utils["🛠️ Utilities<br/>calculator · datetime<br/>json · draft_message"]
    
    Agent -->|"delegate"| SubArch["🏗️ Software Architect<br/>Sub-agent"]
    Agent -->|"delegate"| SubPlan["📋 Planner<br/>Sub-agent"]
    
    SubArch --> Ollama
    SubPlan --> Ollama

    style UI fill:#1a1a2e,stroke:#e94560,color:#fff
    style Agent fill:#16213e,stroke:#0f3460,color:#fff
    style Ollama fill:#0f3460,stroke:#e94560,color:#fff
    style Router fill:#16213e,stroke:#0f3460,color:#fff
    style FS fill:#1a1a2e,stroke:#533483,color:#fff
    style Shell fill:#1a1a2e,stroke:#533483,color:#fff
    style Web fill:#1a1a2e,stroke:#533483,color:#fff
    style Code fill:#1a1a2e,stroke:#533483,color:#fff
    style KB fill:#1a1a2e,stroke:#533483,color:#fff
    style Utils fill:#1a1a2e,stroke:#533483,color:#fff
    style SubArch fill:#0f3460,stroke:#e94560,color:#fff
    style SubPlan fill:#0f3460,stroke:#e94560,color:#fff
```

### How the pieces fit together

| Component | File(s) | What it does |
|-----------|---------|-------------|
| **Chainlit UI** | `src/app.py` | Web interface with streaming, tool call visualization, settings panel, stop button |
| **Agent factory** | `src/agent.py` | Creates LangGraph agents with a persona, model, and tools |
| **DB layer** | `src/db.py` | SQLite schema init + Chainlit data-layer setup |
| **Commands** | `src/commands.py` | Slash commands (`/rewind`) |
| **Streaming** | `src/streaming.py` | Agent streaming, tool visualization, JSON fallback |
| **System prompt** | `system_prompt.txt` | Default behavior rules, tool selection guidelines |
| **Personas** | `personas/*.txt` | Specialized system prompts (architect, planner, secretary) |
| **Tools** | `tools/*/*.py` | 28 auto-discovered tools organized by domain |
| **Knowledge Base** | `kb/` | Markdown files with guidelines, auto-indexed into `KB_INDEX.md` |
| **Sub-agents** | Created in `src/app.py` | Software Architect and Planner sub-agents the main agent can delegate to |
| **Startup script** | `start.sh` | One command to check Ollama, activate venv, load `.env`, and launch |

---

## Quick Start

```bash
# 1. Clone and enter the project
cd agents-renan

# 2. Create your .env file (for Jira — optional)
cp .env.example .env
# Edit .env with your Jira credentials

# 3. Start everything
./start.sh
# → Opens at http://localhost:8000
```

That's it. `start.sh` handles: checking Ollama is running, pulling the default model if needed, creating the Python venv, installing deps, loading `.env`, and launching Chainlit.

---

## Concepts

### Models

All models run **locally** via [Ollama](https://ollama.com/). No internet required for inference.

Available models (defined in `src/agent.py` → `MODELS` dict):

| Key | Ollama tag | Size | Best for |
|-----|-----------|------|----------|
| llama3.2 | `llama3.2:latest` | ~2 GB | Fast general tasks |
| qwen2.5-coder | `qwen2.5-coder:7b` | ~4.7 GB | Code generation |
| deepseek-coder-v2 | `deepseek-coder-v2` | ~16 GB | Advanced code reasoning |
| gemma4 | `gemma4` | ~9.6 GB | Balanced reasoning + code |
| codellama | `codellama:13b` | ~7 GB | Code completion |
| mistral | `mistral:7b` | ~4 GB | Fast general + code |
| phi4 | `phi4:14b` | ~9 GB | Reasoning + code |
| qwen3 | `qwen3:8b` | ~5 GB | Multilingual + code |

**Install a model:**
```bash
ollama pull gemma4
```

**Switch models in the UI:** Click the ⚙️ Settings icon → change Model Strategy to "Manual" → pick from dropdown.

### Personas

Personas are specialized system prompts that change how the agent behaves:

| Persona | File | Behavior |
|---------|------|----------|
| **default** | `system_prompt.txt` | General-purpose agent — shell, files, git, web |
| **software_architect** | `personas/software_architect.txt` | Focuses on system design, architecture patterns |
| **planner** | `personas/planner.txt` | Creates structured implementation plans, tracks progress |
| **secretary** | `personas/secretary.txt` | Drafts professional messages, summarizes text |

**Switch personas in the UI:** ⚙️ Settings → Persona dropdown.

### Cost-Aware Model Routing (Auto mode)

When Model Strategy is "Auto", the agent picks a model based on the persona:

- **cheap tier** (`llama3.2:latest`) → default, secretary — fast mechanical tasks
- **expensive tier** (`qwen2.5-coder:7b`) → software_architect, planner — needs reasoning

This is configured in `src/agent.py` → `MODEL_ROUTING` and `MODEL_TIERS`.

### Tools (28 total)

Tools are auto-discovered from `tools/*/*.py`. Drop a new `.py` file with `@tool`-decorated functions into any subfolder and it's automatically available.

#### Filesystem (6 tools)
| Tool | What it does |
|------|-------------|
| `read_file` | Read file contents (supports line ranges) |
| `write_file` | Create or overwrite a file |
| `edit_file` | Surgical find-and-replace in a file |
| `list_directory` | List directory contents with depth control |
| `glob_search` | Find files by pattern (e.g. `**/*.py`) |
| `grep_search` | Search file contents with regex |

#### Shell & Python (2 tools)
| Tool | What it does |
|------|-------------|
| `run_shell_command` | Execute any shell command (aws, kubectl, docker, etc.) |
| `python_exec` | Run a Python code snippet and return output |

#### Git (4 tools)
| Tool | What it does |
|------|-------------|
| `git_status` | Show staged, modified, untracked files |
| `git_diff` | Show diffs (working tree or between refs) |
| `git_log` | Show recent commit history |
| `git_commit` | Stage files and commit with a message |

#### Web (3 tools)
| Tool | What it does |
|------|-------------|
| `web_search` | Search the internet via DuckDuckGo (no API key) |
| `fetch_url` | Fetch and extract clean text from a URL |
| `ingest_to_kb` | Scrape a URL or local file and save to knowledge base |

#### Jira (6 tools)
| Tool | What it does |
|------|-------------|
| `jira_get_issue` | Read full issue details (description, acceptance criteria) |
| `jira_search` | Search with JQL queries |
| `jira_list_sprint_issues` | List issues in active/future sprints |
| `jira_add_comment` | Post a comment to an issue |
| `jira_transition_issue` | Move issue through workflow (e.g. → "In Progress") |
| `jira_create_issue` | Create new issues (Task, Story, Bug, Epic) |

#### Code Analysis (2 tools)
| Tool | What it does |
|------|-------------|
| `explore_codebase` | Scan a project and answer questions about it |
| `analyze_code_structure` | Map directory structure and key files |

#### Knowledge Base (1 tool)
| Tool | What it does |
|------|-------------|
| `search_knowledge_base` | Search saved team guidelines and conventions |

#### Communication (1 tool)
| Tool | What it does |
|------|-------------|
| `draft_professional_message` | Draft emails/messages for a recipient |

#### Utilities (3 tools)
| Tool | What it does |
|------|-------------|
| `calculator` | Evaluate math expressions safely |
| `get_datetime` | Get current date/time in any timezone |
| `json_tool` | Format, validate, extract, or query JSON |

### Sub-Agents

The main agent can delegate to specialized sub-agents:

- **Ask_Software_Architect** — for complex system design tasks
- **Ask_Planner** — for creating or updating implementation plans (uses the expensive model tier)

Sub-agents get the same 28 tools but have their own persona/system prompt.

### Knowledge Base (KB)

The `kb/` folder holds Markdown files with team guidelines and conventions. The agent always has access to `KB_INDEX.md` (injected into the system prompt).

**Add knowledge:**
- Manually: create a `.md` file in `kb/`
- Via the agent: ask it to `ingest_to_kb` from a URL or local file
- The index (`KB_INDEX.md`) is rebuilt automatically when content is added

### Stop Button

While the agent is processing, a **stop button** appears in the UI. Clicking it cancels the current operation and shows "⏹️ Stopped by user."

---

## Jira Setup

1. Get an API token: https://id.atlassian.com/manage-profile/security/api-tokens
2. Copy the example env file and fill in your values:
   ```bash
   cp .env.example .env
   ```
3. Edit `.env`:
   ```
   JIRA_URL=https://your-domain.atlassian.net
   JIRA_EMAIL=your-email@example.com
   JIRA_API_TOKEN=your-api-token-here
   ```
4. Restart the agent (`./start.sh`) — it loads `.env` automatically.

**Example prompts:**
- "Read PROJ-42 and summarize the requirements"
- "Search Jira for open bugs in project PROJ"
- "Show me the current sprint for board 1"
- "Move PROJ-42 to In Progress"
- "Create a Story in PROJ: Implement user dashboard"

---

## Adding a New Tool

1. Create a `.py` file in the appropriate `tools/` subfolder (or create a new one):
   ```
   tools/my_category/my_tool.py
   ```
2. Use the `@tool` decorator from LangChain:
   ```python
   from langchain_core.tools import tool

   @tool
   def my_tool(param: str) -> str:
       """One-line description of what this tool does."""
       return f"Result: {param}"
   ```
3. Create an empty `__init__.py` in the subfolder if it's new.
4. Restart the agent — auto-discovery picks it up automatically.

---

## Project Structure

```
agents-renan/
├── main.py                # Backward-compat re-exports + CLI mode
├── start.sh               # One-command startup script
├── system_prompt.txt      # Default agent system prompt
├── requirements.txt       # Python dependencies
├── scripts/
│   └── bench.py           # Performance benchmark CLI
├── .env                   # Your secrets (git-ignored)
├── .env.example           # Template for .env
├── .gitignore
├── chainlit.md            # Chainlit welcome page
├── src/                   # Core application package
│   ├── __init__.py
│   ├── agent.py           # Agent factory, MODELS, routing
│   ├── app.py             # Chainlit handlers (auth, resume, settings, message)
│   ├── commands.py        # Slash commands (/rewind)
│   ├── db.py              # SQLite schema init + data layer
│   └── streaming.py       # Agent streaming + JSON fallback
├── personas/              # Specialized system prompts
│   ├── software_architect.txt
│   ├── planner.txt
│   └── secretary.txt
├── tools/                 # Auto-discovered tool modules
│   ├── __init__.py        # discover_tools() entry point
│   ├── _helpers.py        # Shared KB helpers
│   ├── filesystem/        # read, write, edit, list, glob, grep
│   ├── shell/             # run_shell_command, python_exec
│   ├── code/              # explore, analyze, git tools
│   ├── web/               # search, fetch, ingest
│   ├── jira/              # 6 Jira Cloud tools
│   ├── knowledge/         # search_kb
│   ├── comms/             # draft_message
│   └── utils/             # calculator, datetime, json
├── kb/                    # Knowledge base (Markdown)
│   ├── KB_INDEX.md        # Auto-generated index
│   └── *.md               # Guidelines & conventions
├── tests/                 # Unit + integration tests
│   ├── test_rewind.py     # Rewind command + DB schema tests
│   ├── test_jira.py       # 17 Jira tool tests
│   ├── test_code.py       # Git + code analysis tests
│   ├── test_filesystem.py
│   ├── test_shell.py
│   ├── test_web.py
│   └── ...
├── plans/                 # Agent-generated implementation plans
├── works/                 # Development work tracking
├── public/
│   └── theme.css          # Ikigai dark theme
└── .chainlit/
    └── config.toml        # Chainlit configuration
```

---

## FAQ

**Q: How do I change which model the agent uses?**
Click ⚙️ Settings in the UI → set Model Strategy to "Manual" → pick a model. Or set it to "Auto" and the persona decides.

**Q: The port is already in use when I run `./start.sh`**
Kill stale processes: `pkill -f chainlit` then run `./start.sh` again.

**Q: How do I add a new Ollama model?**
1. `ollama pull model-name`
2. Add it to `MODELS` dict in `src/agent.py`
3. Restart the agent

**Q: The agent outputs JSON instead of calling tools**
This is a known issue with some smaller models. The system prompt has guardrails for this, but if it keeps happening, switch to a larger model (gemma4 or qwen2.5-coder work best).

**Q: How do I run the tests?**
```bash
source venv/bin/activate
python -m pytest tests/ -v           # all unit tests
python -m pytest tests/test_jira.py  # just Jira tests
```

**Q: Can I use this without Jira?**
Yes. Jira tools gracefully error if env vars aren't set. Everything else works without them.

**Q: How do I add knowledge to the KB?**
Either drop a `.md` file in `kb/` or ask the agent: "Ingest https://some-article.com to the knowledge base."

**Q: What's the difference between the CLI and the UI?**
`python main.py` runs a basic CLI loop. `./start.sh` (or `chainlit run src/app.py`) launches the full web UI with streaming, tool visualization, settings, and chat history.
