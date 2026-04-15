import os
from langchain_core.tools import tool


@tool
def edit_file(file_path: str, old_string: str, new_string: str) -> str:
    """Replaces one exact occurrence of old_string with new_string in a file. Fails if not found or ambiguous."""
    expanded = os.path.expanduser(file_path)
    if not os.path.isfile(expanded):
        return f"**Error**: `{file_path}` does not exist."
    try:
        with open(expanded, "r") as f:
            content = f.read()

        count = content.count(old_string)
        if count == 0:
            # Show a snippet of the file to help the agent find the right string
            preview = content[:500] + ("..." if len(content) > 500 else "")
            return f"**Error**: old_string not found in `{file_path}`.\n\nFile preview:\n```\n{preview}\n```"
        if count > 1:
            return f"**Error**: old_string appears {count} times in `{file_path}`. Include more context to make it unique."

        new_content = content.replace(old_string, new_string, 1)
        with open(expanded, "w") as f:
            f.write(new_content)

        return f"**Edited** `{file_path}` — replaced 1 occurrence ({len(old_string)} → {len(new_string)} chars)."
    except Exception as e:
        return f"**Error** editing file: {e}"
