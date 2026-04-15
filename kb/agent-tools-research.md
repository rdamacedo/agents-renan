# Common AI Agent Tools — Research Compilation

> Researched from: LangChain/LangGraph, AutoGPT, CrewAI, OpenHands (OpenDevin), Claude Code, Cursor, Aider, and general agent patterns. Focus on **local-first, developer-workflow** tools.

---

## 1. File & Filesystem Operations

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **read_file** | Read file content (with optional line range/offset) | LangChain (`ReadFileTool`), AutoGPT, CrewAI (`FileReadTool`), OpenHands, Claude Code | `pathlib` (stdlib) |
| **write_file** | Write/create file with content | LangChain (`WriteFileTool`), AutoGPT, CrewAI (`FileWriterTool`), Claude Code | `pathlib` (stdlib) |
| **edit_file / str_replace** | Patch a file by replacing exact strings (surgical edit) | Claude Code, LangChain v2 (`text_editor`), AutoGPT | `pathlib` (stdlib) |
| **list_directory** | List files and folders in a directory | LangChain (`ListDirectoryTool`), AutoGPT, CrewAI (`DirectoryReadTool`) | `os` / `pathlib` (stdlib) |
| **glob_search** | Find files by glob pattern (`**/*.py`) | LangChain, Claude Code, AutoGPT | `pathlib.glob` (stdlib) |
| **grep_search** | Search file contents with regex | LangChain, Claude Code, AutoGPT | `re` (stdlib), optional `ripgrep` CLI |
| **move_file** | Move/rename files | LangChain (`MoveFileTool`), AutoGPT | `shutil` (stdlib) |
| **copy_file** | Copy files | LangChain (`CopyFileTool`), AutoGPT | `shutil` (stdlib) |
| **delete_file** | Delete a file | LangChain (`DeleteFileTool`), AutoGPT | `os` (stdlib) |
| **file_info** | Get file size, modified time, permissions | AutoGPT | `os.stat` (stdlib) |
| **file_search (semantic)** | RAG-based semantic search over file contents | CrewAI (`DirectorySearchTool`), LangChain | `chromadb` or `faiss-cpu` |
| **compress_files** | Create zip/tar archives | CrewAI (`FileCompressorTool`) | `zipfile` / `tarfile` (stdlib) |

---

## 2. Web / Internet Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **fetch_url** | Fetch a URL and extract content as text/markdown | AutoGPT (`fetch_webpage`), LangChain (`RequestsGetTool`), most agents | `requests` or `httpx`, `trafilatura` for content extraction |
| **web_search (DuckDuckGo)** | Search the web without API keys | AutoGPT (DDGS fallback), LangChain (`DuckDuckGoSearchTool`) | `duckduckgo-search` |
| **web_search (Brave)** | Search via Brave Search API (free tier: 2000 queries/mo) | CrewAI (`BraveSearchTool`), AutoGPT | `requests` + free API key |
| **web_search (SearXNG)** | Self-hosted meta search engine | LangChain (`SearxSearchRun`) | `requests` (self-hosted SearXNG instance) |
| **scrape_website** | Full website scraping with JS rendering | CrewAI (`ScrapeWebsiteTool`, `SeleniumScrapingTool`) | `beautifulsoup4`, `selenium`, `playwright` |
| **wikipedia_search** | Search Wikipedia articles | LangChain (`WikipediaQueryRun`) | `wikipedia` |
| **arxiv_search** | Search/download academic papers from arXiv | CrewAI (`ArxivPaperTool`), LangChain | `arxiv` |
| **youtube_search** | Search YouTube videos | LangChain (`YouTubeSearchTool`) | `youtube-search-python` |
| **requests_tool** (GET/POST/PUT/DELETE) | Raw HTTP requests | LangChain (`RequestsGetTool`, `RequestsPostTool`, etc.) | `requests` |
| **browser_navigate / browser_act** | Headless browser automation | AutoGPT (Playwright), CrewAI (`StagehandTool`) | `playwright` |

---

## 3. Shell / Terminal Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **shell_exec / bash_exec** | Execute shell commands and return stdout/stderr | LangChain (`ShellTool`), AutoGPT (`BashExecTool`), OpenHands (`CmdRunAction`), Claude Code | `subprocess` (stdlib) |
| **python_exec** | Execute Python code in a sandboxed environment | OpenHands (`IPythonRunCellAction`), CrewAI (`CodeInterpreterTool`), AutoGPT | `subprocess` or `exec()` (stdlib) |
| **execute_command** | Run shell commands with timeout and truncation | AutoGPT, CrewAI (Bedrock toolkit) | `subprocess` (stdlib) |

> **Security note**: Most serious frameworks add sandboxing (Docker, bubblewrap, or E2B) around shell execution.

---

## 4. Code Analysis Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **ast_parse** | Parse Python source into AST, extract functions/classes/imports | Custom agents | `ast` (stdlib) |
| **code_docs_search** | RAG semantic search over code documentation | CrewAI (`CodeDocsSearchTool`) | `chromadb`, `requests` |
| **pylint / ruff** | Lint Python code for errors and style | Custom agents, wrappable as tool | `ruff` (pip), `pylint` |
| **tree-sitter parse** | Multi-language AST parsing (Python, JS, Java, etc.) | Aider, custom agents | `tree-sitter`, `tree-sitter-languages` |
| **dependency analysis** | Parse requirements.txt / pyproject.toml / package.json | Custom agents | `toml` (stdlib 3.11+), `json` (stdlib) |
| **ctags / symbols** | Extract symbol definitions from codebase | Aider | `universal-ctags` (system) |
| **repo_map** | Generate a map of repository structure with key symbols | Aider | `tree-sitter`, `grep` |

---

## 5. Git Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **git_status** | Show working tree status | AutoGPT (`GitOperationsComponent`), LangChain (GitHub toolkit) | `gitpython` or `subprocess` + git CLI |
| **git_diff** | Show changes between commits/working tree | Most coding agents | `gitpython` or git CLI |
| **git_log** | View commit history | Most coding agents | `gitpython` or git CLI |
| **git_commit** | Stage and commit changes | AutoGPT, Aider | `gitpython` or git CLI |
| **git_branch** | Create/switch branches | AutoGPT, LangChain | `gitpython` or git CLI |
| **git_apply_patch** | Apply a unified diff patch | Aider, OpenHands | `subprocess` + `git apply` |
| **github_create_pr** | Create pull request via GitHub API | LangChain (`GitHubToolkit`) | `PyGithub` or `requests` |
| **github_get_issue** | Read GitHub issue details | LangChain (`GitHubToolkit`) | `PyGithub` or `requests` |
| **github_search_code** | Search code in GitHub repos | LangChain, CrewAI (`GithubSearchTool`) | `PyGithub` or `requests` |

---

## 6. Communication Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **slack_send_message** | Send messages to Slack channels | LangChain (`SlackToolkit`) | `slack-sdk` |
| **slack_get_message** | Read Slack messages | LangChain (`SlackToolkit`) | `slack-sdk` |
| **email_draft (O365)** | Draft/send emails via Office 365 | LangChain (`O365Toolkit`) | `O365` |
| **gmail_send** | Draft/send via Gmail API | LangChain (`GmailToolkit`) | `google-api-python-client` |
| **ask_user** | Prompt the human operator for input | AutoGPT (`UserInteractionComponent`), Claude Code | built-in (stdin/UI) |

---

## 7. Data / Document Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **pdf_search** | Read and search PDF content (RAG) | CrewAI (`PDFSearchTool`), LangChain | `pypdf` or `pdfplumber`, `chromadb` |
| **csv_search** | Semantic search within CSV files | CrewAI (`CSVSearchTool`) | `pandas`, `chromadb` |
| **json_search** | Search/query JSON file content | CrewAI (`JSONSearchTool`), LangChain (`JsonToolkit`) | `json` (stdlib) |
| **docx_search** | Read and search DOCX files | CrewAI (`DOCXSearchTool`) | `python-docx` |
| **txt_search** | RAG over plain text files | CrewAI (`TXTSearchTool`) | `chromadb` |
| **xml_search** | Search XML documents | CrewAI (`XMLSearchTool`) | `lxml` or `xml.etree` (stdlib) |
| **mdx_search** | Search Markdown/MDX files | CrewAI (`MDXSearchTool`) | `chromadb` |
| **youtube_transcript** | Get transcript from YouTube video | LangChain, CrewAI (`YoutubeVideoSearchTool`) | `youtube-transcript-api` |
| **ocr_tool** | Extract text from images | CrewAI (`OCRTool`) | `pytesseract` or `easyocr` |
| **sql_query** | Execute SQL queries against databases | LangChain (`QuerySQLDataBaseTool`), CrewAI | `sqlalchemy` |

---

## 8. Utility Tools

| Tool | Description | Used By | Python Libraries |
|------|------------|---------|-----------------|
| **calculator / math_eval** | Evaluate mathematical expressions | LangChain (numexpr-based), general | `numexpr` or `sympy` |
| **datetime_tool** | Get current date/time, timezone conversions | General agent pattern | `datetime` (stdlib) |
| **sleep_tool** | Wait for specified duration | LangChain (`SleepTool`) | `time` (stdlib) |
| **base64_encode/decode** | Encode/decode base64 strings | General | `base64` (stdlib) |
| **json_format** | Pretty-print / validate JSON | General | `json` (stdlib) |
| **hash_tool** | Compute MD5/SHA256 of string or file | General | `hashlib` (stdlib) |
| **regex_tool** | Test and apply regex patterns | General | `re` (stdlib) |
| **clipboard** | Read/write system clipboard | General | `pyperclip` |
| **todo_write** | Manage task checklist for the agent | AutoGPT / Claude Code (`TodoWrite`) | built-in (file-based) |
| **wolfram_alpha** | Advanced math/knowledge queries (free limited API) | LangChain (`WolframAlphaQueryRun`) | `wolframalpha` |
| **stack_exchange** | Search Stack Overflow | LangChain (`StackExchangeTool`) | `stackapi` |

---

## Summary: Minimum Viable Tool Set for a Local Developer Agent

If you're building a practical local agent, here's the **priority tier** of what to implement:

### Tier 1 — Essential (implement first)
1. `read_file` — Read file contents with line ranges
2. `write_file` — Create/overwrite files
3. `edit_file` — Surgical string-replace edits (most frameworks use this)
4. `list_directory` — List folder contents
5. `glob_search` — Find files by pattern
6. `grep_search` — Search file contents with regex
7. `shell_exec` — Run shell commands
8. `python_exec` — Execute Python code

### Tier 2 — High Value
9. `fetch_url` — Fetch and extract webpage content
10. `web_search` — DuckDuckGo search (no API key needed)
11. `git_status` / `git_diff` / `git_commit` — Basic git operations
12. `ask_user` — Request human input when uncertain

### Tier 3 — Nice to Have
13. `pdf_read` / `csv_read` / `json_query` — Document parsing
14. `ast_parse` / `lint` — Code analysis
15. `calculator` — Math evaluation
16. `datetime` — Current date/time
17. `browser_navigate` — Headless browser for JS-heavy pages

---

## Key Python Libraries (Free, No API Keys)

| Library | Purpose | Install |
|---------|---------|---------|
| `duckduckgo-search` | Free web search | `pip install duckduckgo-search` |
| `trafilatura` | Web content extraction (HTML→text) | `pip install trafilatura` |
| `beautifulsoup4` | HTML parsing | `pip install beautifulsoup4` |
| `requests` / `httpx` | HTTP client | `pip install requests` |
| `gitpython` | Git operations | `pip install gitpython` |
| `tree-sitter` | Multi-language AST parsing | `pip install tree-sitter tree-sitter-languages` |
| `pypdf` | PDF reading | `pip install pypdf` |
| `python-docx` | DOCX reading | `pip install python-docx` |
| `pandas` | CSV/data manipulation | `pip install pandas` |
| `ruff` | Fast Python linter | `pip install ruff` |
| `playwright` | Browser automation | `pip install playwright && playwright install` |
| `pyperclip` | Clipboard access | `pip install pyperclip` |
| `sympy` | Symbolic math | `pip install sympy` |
| `pdfplumber` | PDF text extraction | `pip install pdfplumber` |
