"""Tests for tools/__init__.py — auto-discovery and intent-based filtering."""

from tools import discover_tools, filter_tools_for_message, TOOL_CATEGORIES
from langchain_core.tools import BaseTool


class TestDiscoverTools:
    def test_discovers_all_tools(self):
        tools = discover_tools()
        assert len(tools) >= 22

    def test_all_are_base_tools(self):
        tools = discover_tools()
        for t in tools:
            assert isinstance(t, BaseTool), f"{t.name} is not a BaseTool"

    def test_unique_names(self):
        tools = discover_tools()
        names = [t.name for t in tools]
        assert len(names) == len(set(names)), f"Duplicate tool names: {[n for n in names if names.count(n) > 1]}"

    def test_expected_tools_present(self):
        tools = discover_tools()
        names = {t.name for t in tools}
        expected = {
            "read_file", "write_file", "edit_file", "list_directory",
            "glob_search", "grep_search", "run_shell_command", "python_exec",
            "web_search", "fetch_url", "ingest_to_kb",
            "explore_codebase", "analyze_code_structure",
            "git_status", "git_diff", "git_log", "git_commit",
            "search_knowledge_base", "draft_professional_message",
            "get_datetime", "calculator", "json_tool",
        }
        missing = expected - names
        assert not missing, f"Missing tools: {missing}"


class TestFilterToolsForMessage:
    """Tests for intent-based tool filtering."""

    def setup_method(self):
        self.tools = discover_tools()
        self.all_names = {t.name for t in self.tools}

    def _names(self, msg):
        return {t.name for t in filter_tools_for_message(msg, self.tools)}

    def test_ambiguous_returns_capped(self):
        """Messages with no clear signal should return capped set (MAX_TOOLS)."""
        result = filter_tools_for_message("help me with my project", self.tools)
        assert len(result) <= 12
        # Core tools always included
        names = {t.name for t in result}
        assert "read_file" in names
        assert "search_knowledge_base" in names

    def test_jira_signal_filters(self):
        names = self._names("list my jira tickets")
        # At least some jira tools included
        jira_names = {n for n in names if n.startswith("jira_")}
        assert len(jira_names) >= 3
        assert "jira_get_issue" in names
        # Core tools always included
        assert "read_file" in names
        assert "search_knowledge_base" in names
        # Non-relevant tools excluded
        assert "web_search" not in names
        assert "git_commit" not in names

    def test_code_signal_filters(self):
        names = self._names("show me the git diff for main.py")
        assert "git_diff" in names
        assert "read_file" in names
        # Jira tools not included for code queries
        jira_names = {n for n in names if n.startswith("jira_")}
        assert len(jira_names) == 0

    def test_web_signal_filters(self):
        names = self._names("fetch https://example.com and summarize")
        assert "fetch_url" in names
        assert "web_search" in names
        assert "git_commit" not in names

    def test_multiple_signals_union(self):
        """Multiple domains matched → union of their tools + core."""
        names = self._names("check jira ticket and show git diff")
        # Both jira and code tools present
        jira_names = {n for n in names if n.startswith("jira_")}
        code_names = names & {"analyze_code_structure", "explore_codebase", "git_commit", "git_diff", "git_log", "git_status"}
        assert len(jira_names) >= 1
        assert len(code_names) >= 1
        assert "read_file" in names

    def test_categories_cover_all_base_tools(self):
        """Every discovered tool should belong to at least one category."""
        all_categorized = set()
        for names in TOOL_CATEGORIES.values():
            all_categorized |= names
        for t in self.tools:
            assert t.name in all_categorized, f"{t.name} not in any TOOL_CATEGORIES"
