import os
import re
from langchain_core.tools import tool


@tool
def explore_codebase(path: str, question: str) -> str:
    """Explores a codebase to answer a question. Scans dirs, greps for patterns, reads key files. Read-only."""
    expanded = os.path.expanduser(path)
    if not os.path.isdir(expanded):
        return f"**Error**: `{path}` is not a directory or does not exist."

    ignore_dirs = {'.git', 'node_modules', '__pycache__', 'venv', '.venv', '.idea', '.vscode', 'dist', 'build'}
    results = []

    # --- Step 1: Broad scan — project structure ---
    tree_lines = []
    file_list = []
    for root, dirs, files in os.walk(expanded):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith('.')]
        level = root.replace(expanded, '').count(os.sep)
        indent = '  ' * level
        rel = os.path.basename(root) if root != expanded else os.path.basename(expanded)
        tree_lines.append(f"{indent}{rel}/")
        subindent = '  ' * (level + 1)
        visible = [f for f in files if not f.startswith('.')]
        for fname in visible[:15]:
            tree_lines.append(f"{subindent}{fname}")
            file_list.append(os.path.join(root, fname))
        if len(visible) > 15:
            tree_lines.append(f"{subindent}... ({len(visible) - 15} more)")
        if len(tree_lines) > 200:
            tree_lines.append("... (truncated)")
            break

    results.append("## Structure\n```\n" + "\n".join(tree_lines) + "\n```")

    # --- Step 2: Smart grep — search for keywords from the question ---
    keywords = [w for w in question.lower().split() if len(w) > 3 and w not in {
        'what', 'where', 'which', 'this', 'that', 'with', 'from', 'have', 'does',
        'how', 'they', 'their', 'there', 'about', 'into', 'been', 'being', 'each',
        'some', 'more', 'when', 'will', 'than', 'then', 'only', 'also', 'could',
    }]

    grep_hits = []
    if keywords:
        pattern = re.compile("|".join(re.escape(k) for k in keywords[:5]), re.IGNORECASE)
        for fpath in file_list[:100]:
            try:
                with open(fpath, "r", errors="ignore") as f:
                    for i, line in enumerate(f, 1):
                        if pattern.search(line):
                            rel_path = os.path.relpath(fpath, expanded)
                            grep_hits.append(f"- `{rel_path}:{i}` — {line.strip()[:120]}")
                            if len(grep_hits) >= 30:
                                break
            except (OSError, UnicodeDecodeError):
                continue
            if len(grep_hits) >= 30:
                break

    if grep_hits:
        results.append("## Grep Matches\n" + "\n".join(grep_hits))

    # --- Step 3: Read key files — entry points, configs, READMEs ---
    key_patterns = ['README', 'main.py', 'app.py', 'index.', 'package.json',
                    'pom.xml', 'build.gradle', 'Cargo.toml', 'go.mod', 'Makefile',
                    'Dockerfile', 'docker-compose', 'requirements.txt', 'pyproject.toml']
    key_files_content = []
    for fpath in file_list:
        basename = os.path.basename(fpath)
        if any(pat in basename for pat in key_patterns):
            try:
                with open(fpath, "r", errors="ignore") as f:
                    content = f.read(2000)
                rel_path = os.path.relpath(fpath, expanded)
                key_files_content.append(f"### `{rel_path}`\n```\n{content}\n```")
            except (OSError, UnicodeDecodeError):
                continue
            if len(key_files_content) >= 5:
                break

    if key_files_content:
        results.append("## Key Files\n" + "\n\n".join(key_files_content))

    return "\n\n".join(results)
