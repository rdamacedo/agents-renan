"""
Integration tests for the Modular Local Autonomous Agent.
These tests verify that given a specific prompt, the agent correctly identifies 
and invokes the appropriate tool via the LLM (Ollama).
"""

import pytest
from main import create_agent, MODEL_TIERS
from tools import discover_tools

# We use the 'cheap' model for integration tests to keep it fast, 
# but you can switch to 'expensive' if the cheap one fails to call tools.
TEST_MODEL = MODEL_TIERS["cheap"] 

# Mapping of tools to prompts that should trigger them
TOOL_PROMPTS = {
    "read_file": "Read the first 10 lines of README.md",
    "write_file": "Create a file named 'test_integration.txt' with the content 'hello world'",
    "edit_file": "In the file 'test_integration.txt', replace 'hello' with 'hi'",
    "list_directory": "List the files in the current directory",
    "glob_search": "Find all python files in the tests folder",
    "grep_search": "Search for the word 'pytest' in the tests folder",
    "run_shell_command": "Run the shell command 'echo integration-test'",
    "python_exec": "Run a python snippet that calculates the first 5 prime numbers",
    "web_search": "Search the web for the latest version of LangGraph",
    "fetch_url": "Fetch the content of https://example.com",
    "ingest_to_kb": "Save the content of README.md to the knowledge base under the topic 'Project Overview'",
    "explore_codebase": "Use explore_codebase to scan this project and explain the tool organization",
    "analyze_code_structure": "Analyze the directory structure of the current project",
    "git_status": "What is the current git status?",
    "git_diff": "Show me the git diff of my changes",
    "git_log": "Show me the last 3 git commits",
    "git_commit": "Commit the file 'test_integration.txt' with the message 'test commit'",
    "search_knowledge_base": "Search the KB for information about 'architecture'",
    "draft_professional_message": "Draft a message to recipient 'Boss' with context 'Project is on track, 80% complete'",
    "get_datetime": "What time is it now in America/New_York?",
    "calculator": "Calculate the square root of 256 plus 1024",
    "json_tool": "Format this JSON string: {'a':1, 'b':2}",
}

@pytest.fixture(scope="module")
def tools():
    return discover_tools()

@pytest.mark.parametrize("tool_name, prompt", TOOL_PROMPTS.items())
def test_tool_activation(tools, tool_name, prompt):
    """
    Checks if the LLM correctly decides to use a tool for a given prompt.
    Uses filtered tools per-message (on-demand loading) to stay within model limits.
    """
    from tools import filter_tools_for_message

    print(f"\n[Test] Testing tool: {tool_name} with prompt: '{prompt}'")

    filtered = filter_tools_for_message(prompt, tools)
    agent = create_agent("default", TEST_MODEL, filtered)
    
    # We use a short window/timeout for integration tests
    response = agent.invoke({"messages": [("user", prompt)]})
    
    # Check if any message in the history contains a tool call for the expected tool
    tool_was_called = False
    for msg in response["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for call in msg.tool_calls:
                if call["name"] == tool_name:
                    tool_was_called = True
                    print(f"  [✓] Tool '{tool_name}' was correctly called.")
                    break
        if tool_was_called:
            break
            
    assert tool_was_called, f"LLM failed to call tool '{tool_name}' for prompt: '{prompt}'"
