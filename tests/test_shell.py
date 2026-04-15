"""Tests for tools/shell/ — run_shell_command, python_exec."""

from tools.shell.run_shell import run_shell_command
from tools.shell.python_exec import python_exec


# ── run_shell_command ──────────────────────────────────────

class TestRunShellCommand:
    def test_echo(self):
        result = run_shell_command.invoke({"command": "echo hello"})
        assert "hello" in result

    def test_exit_code_error(self):
        result = run_shell_command.invoke({"command": "ls /nonexistent_dir_12345"})
        assert "Exit Code" in result or "Error" in result or "No such file" in result

    def test_returns_stdout(self):
        result = run_shell_command.invoke({"command": "echo -n 42"})
        assert "42" in result


# ── python_exec ────────────────────────────────────────────

class TestPythonExec:
    def test_basic_print(self):
        result = python_exec.invoke({"code": "print(2 + 2)"})
        assert "4" in result

    def test_stderr(self):
        result = python_exec.invoke({"code": "import sys; sys.stderr.write('oops\\n')"})
        assert "oops" in result

    def test_syntax_error(self):
        result = python_exec.invoke({"code": "def ("})
        assert "Error" in result or "SyntaxError" in result

    def test_multiline(self):
        code = "for i in range(3):\n    print(i)"
        result = python_exec.invoke({"code": code})
        assert "0" in result
        assert "1" in result
        assert "2" in result
