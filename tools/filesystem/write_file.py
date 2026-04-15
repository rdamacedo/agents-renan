import os
from langchain_core.tools import tool


@tool
def write_file(file_path: str, content: str) -> str:
    """Creates or overwrites a file with the given content. Parent directories are created automatically if they don't exist. Use this to create new files."""
    expanded = os.path.expanduser(file_path)
    try:
        os.makedirs(os.path.dirname(expanded) or ".", exist_ok=True)
        with open(expanded, "w") as f:
            f.write(content)
        line_count = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
        return f"**Written** `{file_path}` ({line_count} lines, {len(content)} chars)."
    except Exception as e:
        return f"**Error** writing file: {e}"
