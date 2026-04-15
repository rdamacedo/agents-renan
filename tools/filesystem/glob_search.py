import os
import pathlib
from langchain_core.tools import tool


@tool
def glob_search(pattern: str, root: str = ".") -> str:
    """Finds files matching a glob pattern (e.g. '**/*.py', 'src/**/*.ts'). Searches from the given root directory. Returns relative paths."""
    expanded = os.path.expanduser(root)
    if not os.path.isdir(expanded):
        return f"**Error**: `{root}` is not a directory."

    root_path = pathlib.Path(expanded)
    matches = []
    for match in sorted(root_path.glob(pattern)):
        # Skip hidden dirs and common ignores
        parts = match.relative_to(root_path).parts
        if any(p.startswith('.') or p in ('node_modules', '__pycache__', 'venv', '.venv') for p in parts):
            continue
        suffix = "/" if match.is_dir() else ""
        matches.append(str(match.relative_to(root_path)) + suffix)
        if len(matches) >= 200:
            matches.append(f"... (truncated, >200 results)")
            break

    if not matches:
        return f"No files matching `{pattern}` in `{root}`."
    return f"**{len(matches)} matches** for `{pattern}` in `{root}`:\n```\n" + "\n".join(matches) + "\n```"
