import os
import git
from langchain_core.tools import tool


def _get_repo(path: str) -> git.Repo:
    """Resolve a git repo from a path (walks up to find .git)."""
    expanded = os.path.expanduser(path)
    return git.Repo(expanded, search_parent_directories=True)


@tool
def git_status(path: str = ".") -> str:
    """Shows the git status of a repository: staged, unstaged, and untracked files. Provide the repo path or any path inside it."""
    try:
        repo = _get_repo(path)

        lines = [f"**Branch**: `{repo.active_branch.name}`"]

        # Staged (index vs HEAD)
        staged = [d.a_path for d in repo.index.diff("HEAD")] if repo.head.is_valid() else []
        if staged:
            lines.append(f"\n**Staged** ({len(staged)}):")
            for f in staged[:30]:
                lines.append(f"  - `{f}`")

        # Unstaged (working tree vs index)
        unstaged = [d.a_path for d in repo.index.diff(None)]
        if unstaged:
            lines.append(f"\n**Modified** ({len(unstaged)}):")
            for f in unstaged[:30]:
                lines.append(f"  - `{f}`")

        # Untracked
        untracked = repo.untracked_files
        if untracked:
            lines.append(f"\n**Untracked** ({len(untracked)}):")
            for f in untracked[:30]:
                lines.append(f"  - `{f}`")

        if not staged and not unstaged and not untracked:
            lines.append("\nWorking tree clean.")

        return "\n".join(lines)
    except git.InvalidGitRepositoryError:
        return f"**Error**: `{path}` is not inside a git repository."
    except Exception as e:
        return f"**Error**: {e}"


@tool
def git_diff(path: str = ".", ref: str = "") -> str:
    """Shows git diff — unstaged changes by default. Provide a ref like 'HEAD~1' or 'main..feature' to compare specific refs. Truncates large diffs."""
    try:
        repo = _get_repo(path)

        if ref:
            diff_text = repo.git.diff(ref, stat=False)
        else:
            diff_text = repo.git.diff()

        if not diff_text.strip():
            return "No differences found." + (f" (ref: `{ref}`)" if ref else " (working tree is clean)")

        # Truncate large diffs
        if len(diff_text) > 5000:
            diff_text = diff_text[:5000] + f"\n\n*(diff truncated — {len(diff_text)} chars total)*"

        return f"```diff\n{diff_text}\n```"
    except git.InvalidGitRepositoryError:
        return f"**Error**: `{path}` is not inside a git repository."
    except Exception as e:
        return f"**Error**: {e}"


@tool
def git_log(path: str = ".", count: int = 10) -> str:
    """Shows recent git commit history. Returns the last N commits (default 10) in oneline format with date and author."""
    try:
        repo = _get_repo(path)

        if not repo.head.is_valid():
            return "**Error**: Repository has no commits yet."

        commits = list(repo.iter_commits(max_count=count))
        if not commits:
            return "No commits found."

        lines = []
        for c in commits:
            date = c.committed_datetime.strftime("%Y-%m-%d %H:%M")
            short_sha = c.hexsha[:7]
            msg = c.message.strip().split("\n")[0][:80]
            author = c.author.name
            lines.append(f"`{short_sha}` {date} **{author}** — {msg}")

        return "\n".join(lines)
    except git.InvalidGitRepositoryError:
        return f"**Error**: `{path}` is not inside a git repository."
    except Exception as e:
        return f"**Error**: {e}"


@tool
def git_commit(path: str, files: str, message: str) -> str:
    """Stages specific files (comma-separated paths) and commits with a message. No 'git add .' for safety."""
    try:
        repo = _get_repo(path)

        # Safety: refuse blanket add
        file_list = [f.strip() for f in files.split(",") if f.strip()]
        dangerous = {'.', '-A', '--all', '*'}
        if any(f in dangerous for f in file_list):
            return "**Refused**: Cannot use `.`, `-A`, `--all`, or `*`. List specific files for safety."

        if not file_list:
            return "**Error**: No files specified to commit."

        if not message.strip():
            return "**Error**: Commit message cannot be empty."

        # Stage files
        repo.index.add(file_list)

        # Commit
        repo.index.commit(message)

        return f"**Committed** {len(file_list)} file(s): `{message}`\nFiles: {', '.join(f'`{f}`' for f in file_list)}"
    except git.InvalidGitRepositoryError:
        return f"**Error**: `{path}` is not inside a git repository."
    except Exception as e:
        return f"**Error**: {e}"
