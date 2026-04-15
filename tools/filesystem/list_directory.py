import os
from langchain_core.tools import tool


@tool
def list_directory(path: str = ".", max_depth: int = 2) -> str:
    """Lists the contents of a directory up to a given depth. Returns files and folders with type indicators (/ for directories). Defaults to current directory, depth 2."""
    expanded = os.path.expanduser(path)
    if not os.path.isdir(expanded):
        return f"**Error**: `{path}` is not a directory or does not exist."

    ignore = {'.git', 'node_modules', '__pycache__', 'venv', '.venv', '.idea', '.vscode'}
    lines = []

    def _walk(dir_path, depth, prefix=""):
        if depth > max_depth:
            return
        try:
            entries = sorted(os.listdir(dir_path))
        except PermissionError:
            lines.append(f"{prefix}(permission denied)")
            return

        dirs = []
        files = []
        for e in entries:
            if e.startswith(".") and e not in ('.env',):
                continue
            full = os.path.join(dir_path, e)
            if os.path.isdir(full):
                if e not in ignore:
                    dirs.append(e)
            else:
                files.append(e)

        for d in dirs:
            lines.append(f"{prefix}{d}/")
            _walk(os.path.join(dir_path, d), depth + 1, prefix + "  ")
        for f in files:
            lines.append(f"{prefix}{f}")

        if len(lines) > 500:
            lines.append("... (truncated)")
            return

    _walk(expanded, 1)
    if not lines:
        return f"`{path}` is empty."
    return f"`{path}`\n```\n" + "\n".join(lines) + "\n```"
