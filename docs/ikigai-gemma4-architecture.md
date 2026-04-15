# Ikigai Gemma4 — Architecture Diagram

```mermaid
graph TB
    subgraph USER_LAYER["🖥️ User Layer"]
        USER["👤 User"]
        CHAINLIT_UI["Chainlit Web UI<br/><i>Chat • File Upload • Settings</i>"]
        THEME["theme.css<br/><i>Dark/Light Branding</i>"]
    end

    subgraph AUTH["🔐 Auth"]
        AUTH_CB["Password Auth<br/><i>Local auth callback</i>"]
    end

    subgraph APP_LAYER["⚙️ Application Core — src/app.py"]
        SETTINGS["Settings Panel<br/><i>ModelStrategy • Model<br/>Persona • CustomModel</i>"]
        MSG_HANDLER["Message Handler<br/><i>on_message</i>"]
        RESUME["Chat Resume<br/><i>Restore thread history</i>"]
        FILE_PROC["File Processor<br/><i>PDF extraction (PyMuPDF)<br/>Binary detection • Text read</i>"]
        CMD_HANDLER["Slash Commands<br/><i>/rewind N</i>"]
    end

    subgraph AGENT_LAYER["🧠 Agent Engine"]
        AGENT_FACTORY["Agent Factory<br/><i>create_agent()</i>"]
        MODEL_ROUTER["Model Router<br/><i>cheap / expensive tiers</i>"]
        TOOL_FILTER["Tool Filter<br/><i>Intent detection<br/>MAX_TOOLS = 12<br/>Core + matched categories</i>"]

        subgraph PERSONAS["Personas"]
            P_DEFAULT["Default<br/><i>DevOps & Coding</i>"]
            P_ARCHITECT["Software Architect<br/><i>System Design • DDD</i>"]
            P_SECRETARY["Secretary<br/><i>Drafting • Summaries</i>"]
            P_PLANNER["Planner<br/><i>Structured Plans • KB</i>"]
        end

        REACT["LangGraph ReAct Agent<br/><i>Stateful • Checkpointed</i>"]
        STREAMING["Streaming Engine<br/><i>astream_events<br/>300ms token flush<br/>JSON fallback parser</i>"]
    end

    subgraph DELEGATION["🤝 Sub-Agent Delegation"]
        DEL_ARCH["Ask_Software_Architect<br/><i>Filtered tools • Async</i>"]
        DEL_PLAN["Ask_Planner<br/><i>KB-grounded • Filtered</i>"]
    end

    subgraph LLM["🦙 LLM Backend"]
        OLLAMA["Ollama (Local)<br/><i>ChatOllama</i>"]
        subgraph MODELS["Available Models"]
            GEMMA4["gemma4<br/><i>★ default tier</i>"]
            LLAMA["llama3.2"]
            QWEN_CODER["qwen2.5-coder"]
            DEEPSEEK["deepseek-coder-v2"]
            MISTRAL["mistral"]
            PHI4["phi4"]
            QWEN3["qwen3"]
            CODELLAMA["codellama"]
        end
    end

    subgraph TOOLS["🔧 Tool Ecosystem — 30+ Tools"]
        subgraph T_FS["Filesystem"]
            FS_READ["read_file"]
            FS_WRITE["write_file"]
            FS_EDIT["edit_file"]
            FS_LIST["list_directory"]
            FS_GLOB["glob_search"]
            FS_GREP["grep_search"]
        end

        subgraph T_CODE["Code & Git"]
            CODE_EXPLORE["explore_codebase"]
            CODE_ANALYZE["analyze_structure"]
            GIT_STATUS["git_status"]
            GIT_DIFF["git_diff"]
            GIT_LOG["git_log"]
            GIT_COMMIT["git_commit"]
        end

        subgraph T_SHELL["Shell"]
            SHELL_CMD["run_shell_command<br/><i>aws • kubectl • docker</i>"]
            PYTHON_EXEC["python_exec<br/><i>30s timeout</i>"]
        end

        subgraph T_WEB["Web"]
            FETCH["fetch_url"]
            SEARCH["web_search<br/><i>DuckDuckGo</i>"]
            INGEST["ingest_to_kb"]
        end

        subgraph T_JIRA["Jira"]
            JIRA_GET["jira_get_issue"]
            JIRA_SEARCH["jira_search"]
            JIRA_CREATE["jira_create_issue"]
            JIRA_SPRINT["jira_list_sprint"]
            JIRA_TRANSITION["jira_transition"]
            JIRA_COMMENT["jira_add_comment"]
        end

        subgraph T_KB["Knowledge Base"]
            KB_SEARCH["search_knowledge_base<br/><i>Fuzzy match • KB_INDEX.md</i>"]
        end

        subgraph T_COMMS["Communications"]
            DRAFT["draft_professional_message"]
        end

        subgraph T_UTILS["Utilities"]
            CALC["calculator"]
            DATETIME["get_datetime"]
            JSON_TOOL["json_tool"]
        end
    end

    subgraph STORAGE["💾 Persistence Layer"]
        SQLITE[("SQLite<br/><i>local_chat_history.db</i>")]
        TABLES["users • threads • steps<br/>elements • feedbacks<br/>generations"]
        FILE_STORE[".files/<br/><i>LocalStorageClient</i>"]
        CHECKPOINTER["MemorySaver<br/><i>LangGraph state</i>"]
        KB_DIR["kb/<br/><i>Knowledge docs<br/>KB_INDEX.md</i>"]
    end

    subgraph EXTERNAL["🌐 External Services"]
        JIRA_API["Jira Cloud API<br/><i>JIRA_URL • JIRA_EMAIL<br/>JIRA_API_TOKEN</i>"]
        DDG["DuckDuckGo<br/><i>No API key</i>"]
        WEB_URLS["Web URLs<br/><i>Scraping targets</i>"]
    end

    %% User Flow
    USER --> CHAINLIT_UI
    CHAINLIT_UI --> THEME
    CHAINLIT_UI --> AUTH_CB
    AUTH_CB --> MSG_HANDLER
    CHAINLIT_UI --> SETTINGS
    CHAINLIT_UI --> FILE_PROC

    %% App to Agent
    MSG_HANDLER --> TOOL_FILTER
    MSG_HANDLER --> CMD_HANDLER
    SETTINGS --> AGENT_FACTORY
    RESUME --> STREAMING
    TOOL_FILTER --> REACT
    AGENT_FACTORY --> MODEL_ROUTER
    AGENT_FACTORY --> PERSONAS
    MODEL_ROUTER --> OLLAMA
    AGENT_FACTORY --> REACT

    %% Agent execution
    REACT --> STREAMING
    STREAMING --> CHAINLIT_UI
    REACT --> TOOLS
    REACT --> DELEGATION

    %% Delegation
    DEL_ARCH --> AGENT_FACTORY
    DEL_PLAN --> AGENT_FACTORY

    %% LLM
    OLLAMA --> MODELS
    GEMMA4 ~~~ LLAMA
    LLAMA ~~~ QWEN_CODER
    QWEN_CODER ~~~ DEEPSEEK

    %% External integrations
    T_JIRA --> JIRA_API
    SEARCH --> DDG
    FETCH --> WEB_URLS
    INGEST --> KB_DIR

    %% Storage connections
    MSG_HANDLER --> SQLITE
    SQLITE --> TABLES
    FILE_PROC --> FILE_STORE
    REACT --> CHECKPOINTER
    KB_SEARCH --> KB_DIR
    CMD_HANDLER --> SQLITE

    %% Styling
    classDef primary fill:#4F46E5,stroke:#3730A3,color:#fff,stroke-width:2px
    classDef agent fill:#7C3AED,stroke:#5B21B6,color:#fff,stroke-width:2px
    classDef tool fill:#059669,stroke:#047857,color:#fff,stroke-width:1px
    classDef storage fill:#D97706,stroke:#B45309,color:#fff,stroke-width:1px
    classDef external fill:#DC2626,stroke:#B91C1C,color:#fff,stroke-width:1px
    classDef model fill:#2563EB,stroke:#1D4ED8,color:#fff,stroke-width:1px
    classDef persona fill:#8B5CF6,stroke:#6D28D9,color:#fff,stroke-width:1px

    class CHAINLIT_UI,MSG_HANDLER,SETTINGS,FILE_PROC,CMD_HANDLER,RESUME primary
    class AGENT_FACTORY,REACT,STREAMING,TOOL_FILTER,MODEL_ROUTER agent
    class P_DEFAULT,P_ARCHITECT,P_SECRETARY,P_PLANNER persona
    class FS_READ,FS_WRITE,FS_EDIT,FS_LIST,FS_GLOB,FS_GREP,CODE_EXPLORE,CODE_ANALYZE,GIT_STATUS,GIT_DIFF,GIT_LOG,GIT_COMMIT,SHELL_CMD,PYTHON_EXEC,FETCH,SEARCH,INGEST,JIRA_GET,JIRA_SEARCH,JIRA_CREATE,JIRA_SPRINT,JIRA_TRANSITION,JIRA_COMMENT,KB_SEARCH,DRAFT,CALC,DATETIME,JSON_TOOL,DEL_ARCH,DEL_PLAN tool
    class SQLITE,TABLES,FILE_STORE,CHECKPOINTER,KB_DIR storage
    class JIRA_API,DDG,WEB_URLS external
    class GEMMA4,LLAMA,QWEN_CODER,DEEPSEEK,MISTRAL,PHI4,QWEN3,CODELLAMA,OLLAMA model
```

## Data Flow Summary

```mermaid
sequenceDiagram
    actor User
    participant UI as Chainlit UI
    participant App as app.py
    participant Filter as Tool Filter
    participant Agent as ReAct Agent
    participant LLM as Ollama (gemma4)
    participant Tools as Tool Ecosystem
    participant DB as SQLite

    User->>UI: Send message / Upload file
    UI->>App: on_message(msg)
    App->>Filter: filter_tools_for_message()
    Note over Filter: Intent detection<br/>Core tools always included<br/>MAX 12 tools
    Filter-->>App: filtered tools
    App->>Agent: run_agent(agent, config, msg)
    
    loop ReAct Loop
        Agent->>LLM: Prompt + tool descriptions
        LLM-->>Agent: Tool call or final answer
        
        alt Tool Call
            Agent->>Tools: Execute tool
            Tools-->>Agent: Tool result
            Agent->>UI: Stream Step (tool name + output)
        else Final Answer
            Agent->>UI: Stream tokens (300ms flush)
        end
    end

    App->>DB: Persist thread + steps
    UI-->>User: Display response

    opt Sub-Agent Delegation
        Agent->>Agent: Ask_Software_Architect / Ask_Planner
        Note over Agent: Creates child agent<br/>with filtered tools<br/>& specialist persona
    end
```
