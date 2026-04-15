import os
from langchain_core.tools import tool


@tool
def read_file(file_path: str, start_line: int = 1, end_line: int = 0) -> str:
    """Reads the contents of a file. Optionally specify start_line and end_line (1-indexed) to read a range. If end_line is 0, reads to the end of the file."""
    expanded = os.path.expanduser(file_path)
    if not os.path.isfile(expanded):
        return f"**Error**: `{file_path}` does not exist or is not a file."
    try:
        with open(expanded, "r", errors="ignore") as f:
            lines = f.readlines()

        total = len(lines)
        start = max(1, start_line) - 1  # convert to 0-indexed
        end = total if end_line <= 0 else min(end_line, total)

        if start >= total:
            return f"**Error**: start_line {start_line} is beyond the file's {total} lines."

        selected = lines[start:end]
        # Prefix each line with its line number
        numbered = []
        for i, line in enumerate(selected, start=start + 1):
            numbered.append(f"{i:>4} | {line.rstrip()}")

        result = "\n".join(numbered)
        header = f"`{file_path}` — lines {start + 1}–{end} of {total}"
        return f"{header}\n```\n{result}\n```"
    except Exception as e:
        return f"**Error** reading file: {e}"
