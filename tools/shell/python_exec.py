import subprocess
from langchain_core.tools import tool


@tool
def python_exec(code: str) -> str:
    """Executes a Python code snippet and returns stdout and stderr. Runs in a subprocess with a 30-second timeout. Use this for calculations, data processing, or testing small scripts."""
    try:
        result = subprocess.run(
            ["python3", "-c", code],
            capture_output=True,
            text=True,
            timeout=30,
        )

        output = result.stdout.strip()
        error = result.stderr.strip()

        parts = []
        if output:
            parts.append(f"**stdout**:\n```\n{output}\n```")
        if error:
            parts.append(f"**stderr**:\n```\n{error}\n```")
        if not parts:
            parts.append("(no output)")
        if result.returncode != 0:
            parts.insert(0, f"**Exit code: {result.returncode}**")

        return "\n\n".join(parts)
    except subprocess.TimeoutExpired:
        return "**Timeout** — code exceeded 30s limit."
    except Exception as e:
        return f"**Error**: {e}"
