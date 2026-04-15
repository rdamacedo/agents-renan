"""
tools/ — Auto-discovering tool package.

Drop a .py file with @tool-decorated functions into any subfolder
(shell/, web/, code/, knowledge/, comms/, filesystem/, utils/)
and it will be picked up automatically by discover_tools().
"""

import importlib
import pkgutil
import pathlib
from langchain_core.tools import BaseTool


def discover_tools() -> list[BaseTool]:
    """Walk tools/*/*.py, import each module, collect @tool-decorated objects."""
    tools = []
    pkg_dir = pathlib.Path(__file__).parent

    for subfolder in sorted(pkg_dir.iterdir()):
        if not subfolder.is_dir() or subfolder.name.startswith("_"):
            continue
        for mod_info in pkgutil.iter_modules([str(subfolder)]):
            module = importlib.import_module(f"tools.{subfolder.name}.{mod_info.name}")
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if isinstance(attr, BaseTool):
                    tools.append(attr)

    return tools


# ── Tool filtering by intent ──────────────────────────────────────────

TOOL_CATEGORIES = {
    "code": {
        "analyze_code_structure",
        "explore_codebase",
        "git_commit",
        "git_diff",
        "git_log",
        "git_status",
    },
    "filesystem": {
        "edit_file",
        "glob_search",
        "grep_search",
        "list_directory",
        "read_file",
        "write_file",
    },
    "jira": {
        "jira_add_comment",
        "jira_create_issue",
        "jira_get_issue",
        "jira_list_sprint_issues",
        "jira_search",
        "jira_transition_issue",
    },
    "web": {"fetch_url", "web_search"},
    "knowledge": {"search_knowledge_base", "ingest_to_kb"},
    "shell": {"python_exec", "run_shell_command"},
    "utils": {"calculator", "get_datetime", "json_tool"},
    "comms": {"draft_professional_message"},
    "delegation": {"Ask_Software_Architect", "Ask_Planner", "Ask_Personal_Trainer"},
}

# Keywords that signal specific tool categories (checked via substring match)
_INTENT_SIGNALS = {
    "jira": ["jira", "ticket", "sprint", "backlog", "story point", "issue"],
    "code": [
        "git ",
        "commit",
        "branch ",
        "diff ",
        "codebase",
        "repo ",
        "analyze code",
        "structure",
    ],
    "web": [
        "http://",
        "https://",
        "url ",
        "website",
        "scrape",
        "search the web",
        "google",
        "fetch",
    ],
    "comms": [
        "draft message",
        "draft email",
        "write email",
        "compose",
        "email",
        "draft",
    ],
    "utils": [
        "calculate ",
        "what time",
        "what date",
        "parse json",
        "format json",
        "json",
        "math",
    ],
    "filesystem": [
        "file",
        "folder",
        "directory",
        "read file",
        "write file",
        "edit file",
        "grep",
        "glob",
    ],
    "shell": [
        "run ",
        "command",
        "install",
        "brew",
        "npm",
        "docker",
        "kubectl",
        "aws ",
        "shell",
    ],
    "knowledge": [
        "knowledge",
        "kb ",
        "guideline",
        "docs",
        "documentation",
        "ingest",
        "save to",
        "treino",
        "training",
        "workout",
        "exercise",
        "exercício",
        "M.A.F.",
        "maf",
        "personal trainer",
        "substituição",
        "substitution",
        "acumulação",
        "intensificação",
        "iniciante",
        "avançado",
        "em casa",
        "home workout",
    ],
}

# Core tools always included — minimal set that covers most requests
_CORE_TOOLS = {
    "list_directory",
    "read_file",
    "write_file",
    "grep_search",
    "search_knowledge_base",
    "run_shell_command",
}

# Max tools to send to a local model (prevents native tool calling breakdown)
MAX_TOOLS = 12


def filter_tools_for_message(message: str, tools: list[BaseTool]) -> list[BaseTool]:
    """Return tools relevant to the user's message.

    Always limits to MAX_TOOLS to stay within local model capabilities.
    Prioritizes: matched categories → core tools → remaining by relevance.
    """
    msg = message.lower()

    matched_categories = set()
    for category, keywords in _INTENT_SIGNALS.items():
        if any(kw in msg for kw in keywords):
            matched_categories.add(category)

    # Build allowed set: core + matched categories
    allowed = set(_CORE_TOOLS)
    if matched_categories:
        for cat in matched_categories:
            allowed |= TOOL_CATEGORIES.get(cat, set())
    else:
        # No clear intent — add filesystem + code (most common tasks)
        allowed |= TOOL_CATEGORIES["filesystem"] | TOOL_CATEGORIES["code"]

    # Always include delegation tools if present
    allowed |= TOOL_CATEGORIES.get("delegation", set())

    # Filter and cap
    filtered = [t for t in tools if t.name in allowed]

    if len(filtered) > MAX_TOOLS:
        # Prioritize: core first, then distribute evenly across matched categories
        core = [t for t in filtered if t.name in _CORE_TOOLS]
        remaining_slots = MAX_TOOLS - len(core)
        if matched_categories and remaining_slots > 0:
            # Round-robin from each matched category
            cat_tools = {}
            for cat in matched_categories:
                cat_names = TOOL_CATEGORIES.get(cat, set()) - set(_CORE_TOOLS)
                cat_tools[cat] = [t for t in filtered if t.name in cat_names]
            per_cat = max(1, remaining_slots // len(cat_tools))
            rest = []
            for cat_list in cat_tools.values():
                rest.extend(cat_list[:per_cat])
            filtered = (core + rest)[:MAX_TOOLS]
        else:
            rest = [t for t in filtered if t.name not in _CORE_TOOLS]
            filtered = (core + rest)[:MAX_TOOLS]

    return filtered if filtered else tools[:MAX_TOOLS]
