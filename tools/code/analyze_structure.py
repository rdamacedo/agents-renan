import os
from langchain_core.tools import tool


@tool
def analyze_code_structure(path: str) -> str:
    """Analyzes the directory structure of a project to understand its architecture. Provide a valid folder path."""
    try:
        expanded_path = os.path.expanduser(path)

        if not os.path.isdir(expanded_path):
            return f"Error: '{path}' is not a directory or does not exist."

        tree = []
        ignore_dirs = {'.git', 'node_modules', '__pycache__', 'venv', '.venv'}

        for root, dirs, files in os.walk(expanded_path):
            dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith('.')]

            level = root.replace(expanded_path, '').count(os.sep)
            indent = ' ' * 4 * level

            rel_name = os.path.basename(root) if root != expanded_path else path
            tree.append(f'{indent}{rel_name}/')

            subindent = ' ' * 4 * (level + 1)
            visible_files = [f for f in files if not f.startswith('.')]
            for f in visible_files[:20]:
                tree.append(f'{subindent}{f}')

            if len(visible_files) > 20:
                tree.append(f'{subindent}... ({len(visible_files)-20} more files)')

            if len(tree) > 500:
                tree.append("... (overall output truncated)")
                break

        tree_str = "\n".join(tree)
        return f"```\n{tree_str}\n```"
    except Exception as e:
        return f"Failed to read structure: {e}"
