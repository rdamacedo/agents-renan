import subprocess
from langchain_core.tools import tool


@tool
def run_shell_command(command: str) -> str:
    """Runs a shell command. ONLY for commands with NO dedicated tool (aws, kubectl, docker, brew, npm, curl). NEVER for cat, ls, grep, find, git, python."""
    print(f"\n[Shell]: {command}")

    try:
        result = subprocess.run(
            command,
            shell=True,
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )

        output = result.stdout
        error = result.stderr

        if result.returncode == 0:
            display = output.strip() if output.strip() else "(no output)"
            return f"```\n$ {command}\n{display}\n```"
        else:
            return f"**Exit Code {result.returncode}**\n```\n{error.strip()}\n```"

    except subprocess.TimeoutExpired:
        return f"**Timeout** — `{command}` exceeded 30s limit."
    except Exception as e:
        return f"An error occurred during command execution: {str(e)}"
