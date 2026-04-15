import json
import os

from langchain_core.tools import tool


@tool
def json_tool(input_data: str, action: str = "format", query: str = "") -> str:
    """JSON operations: 'format', 'validate', or 'query' (dot-path like 'data.items.0.name'). Accepts JSON string or file path."""
    # If input looks like a file path, try reading it
    raw = input_data
    if not raw.strip().startswith(("{", "[", '"')) and os.path.isfile(os.path.expanduser(raw)):
        try:
            with open(os.path.expanduser(raw), "r") as f:
                raw = f.read()
        except Exception as e:
            return f"**Error** reading file: {e}"

    # Parse JSON
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        if action == "validate":
            return f"**Invalid JSON**: {e}"
        return f"**Error** parsing JSON: {e}"

    if action == "validate":
        return "**Valid JSON** ✓"

    if action == "format":
        formatted = json.dumps(data, indent=2, ensure_ascii=False)
        if len(formatted) > 5000:
            formatted = formatted[:5000] + "\n...(truncated)"
        return f"```json\n{formatted}\n```"

    if action == "query":
        if not query:
            return "**Error**: `query` parameter required for action='query'. Use dot notation like `data.items.0.name`."
        try:
            result = data
            for key in query.split("."):
                if isinstance(result, list):
                    result = result[int(key)]
                elif isinstance(result, dict):
                    result = result[key]
                else:
                    return f"**Error**: Cannot traverse into `{type(result).__name__}` at key `{key}`."
            if isinstance(result, (dict, list)):
                return f"```json\n{json.dumps(result, indent=2, ensure_ascii=False)}\n```"
            return f"**Result**: `{result}`"
        except (KeyError, IndexError, ValueError) as e:
            return f"**Error** querying `{query}`: {e}"

    return f"**Error**: Unknown action `{action}`. Use 'format', 'validate', or 'query'."
