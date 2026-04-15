import os
import re
from langchain_core.tools import tool


@tool
def grep_search(pattern: str, path: str = ".", include: str = "") -> str:
    """Searches file contents for a regex pattern recursively. Filter by extension with include (e.g. '*.py')."""
    expanded = os.path.expanduser(path)
    if not os.path.isdir(expanded):
        return f"**Error**: `{path}` is not a directory."

    try:
        regex = re.compile(pattern, re.IGNORECASE)
    except re.error as e:
        return f"**Error**: Invalid regex `{pattern}`: {e}"

    ignore_dirs = {'.git', 'node_modules', '__pycache__', 'venv', '.venv', '.idea', '.vscode', 'dist', 'build'}
    # Parse include filter (e.g. "*.py" → ".py")
    ext_filter = None
    if include:
        ext_filter = include.lstrip("*")

    hits = []
    for root_dir, dirs, files in os.walk(expanded):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith('.')]
        for fname in files:
            if fname.startswith('.'):
                continue
            if ext_filter and not fname.endswith(ext_filter):
                continue
            fpath = os.path.join(root_dir, fname)
            try:
                with open(fpath, "r", errors="ignore") as f:
                    for i, line in enumerate(f, 1):
                        if regex.search(line):
                            rel = os.path.relpath(fpath, expanded)
                            hits.append(f"{rel}:{i}: {line.rstrip()[:150]}")
                            if len(hits) >= 50:
                                break
            except (OSError, UnicodeDecodeError):
                continue
            if len(hits) >= 50:
                break
        if len(hits) >= 50:
            break

    if not hits:
        return f"No matches for `{pattern}` in `{path}`."

    truncated = " (showing first 50)" if len(hits) >= 50 else ""
    return f"**{len(hits)} matches**{truncated}:\n```\n" + "\n".join(hits) + "\n```"
