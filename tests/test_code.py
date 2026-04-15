"""Tests for tools/code/ — analyze_code_structure, explore_codebase, git_tools."""

import os
import git as gitlib

import pytest

from tools.code.analyze_structure import analyze_code_structure
from tools.code.explore_codebase import explore_codebase
from tools.code.git_tools import git_status, git_diff, git_log, git_commit


# ── analyze_code_structure ─────────────────────────────────

class TestAnalyzeCodeStructure:
    def test_analyzes_dir(self, tmp_dir):
        os.makedirs(os.path.join(tmp_dir, "src"))
        with open(os.path.join(tmp_dir, "src", "main.py"), "w") as f:
            f.write("print('hi')")
        with open(os.path.join(tmp_dir, "README.md"), "w") as f:
            f.write("# Readme")

        result = analyze_code_structure.invoke({"path": tmp_dir})
        assert "src/" in result
        assert "main.py" in result
        assert "README.md" in result

    def test_invalid_path(self):
        result = analyze_code_structure.invoke({"path": "/nonexistent_dir_xyz"})
        assert "Error" in result or "not a directory" in result


# ── explore_codebase ───────────────────────────────────────

class TestExplorCodebase:
    def test_explores_project(self, tmp_dir):
        with open(os.path.join(tmp_dir, "main.py"), "w") as f:
            f.write("from auth import login\n\ndef main():\n    pass\n")
        with open(os.path.join(tmp_dir, "README.md"), "w") as f:
            f.write("# Project\nAuthentication module")

        result = explore_codebase.invoke({"path": tmp_dir, "question": "Where is the auth logic?"})
        assert "Structure" in result
        assert "main.py" in result

    def test_invalid_dir(self):
        result = explore_codebase.invoke({"path": "/nonexistent_xyz", "question": "anything"})
        assert "Error" in result


# ── git_status ─────────────────────────────────────────────

class TestGitStatus:
    def test_clean_repo(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        # Need at least one commit
        fpath = os.path.join(tmp_dir, "init.txt")
        with open(fpath, "w") as f:
            f.write("init")
        repo.index.add(["init.txt"])
        repo.index.commit("initial commit")

        result = git_status.invoke({"path": tmp_dir})
        assert "Branch" in result
        assert "clean" in result.lower()

    def test_untracked_file(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        fpath = os.path.join(tmp_dir, "init.txt")
        with open(fpath, "w") as f:
            f.write("init")
        repo.index.add(["init.txt"])
        repo.index.commit("initial")

        # Create untracked file
        with open(os.path.join(tmp_dir, "new.txt"), "w") as f:
            f.write("untracked")

        result = git_status.invoke({"path": tmp_dir})
        assert "Untracked" in result
        assert "new.txt" in result

    def test_modified_file(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        fpath = os.path.join(tmp_dir, "file.txt")
        with open(fpath, "w") as f:
            f.write("original")
        repo.index.add(["file.txt"])
        repo.index.commit("initial")

        with open(fpath, "w") as f:
            f.write("modified")

        result = git_status.invoke({"path": tmp_dir})
        assert "Modified" in result
        assert "file.txt" in result

    def test_not_a_repo(self, tmp_dir):
        result = git_status.invoke({"path": tmp_dir})
        assert "Error" in result


# ── git_diff ───────────────────────────────────────────────

class TestGitDiff:
    def test_shows_diff(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        fpath = os.path.join(tmp_dir, "f.txt")
        with open(fpath, "w") as f:
            f.write("line1\n")
        repo.index.add(["f.txt"])
        repo.index.commit("init")

        with open(fpath, "w") as f:
            f.write("line1\nline2\n")

        result = git_diff.invoke({"path": tmp_dir})
        assert "line2" in result
        assert "diff" in result.lower()

    def test_clean_tree(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        fpath = os.path.join(tmp_dir, "f.txt")
        with open(fpath, "w") as f:
            f.write("ok\n")
        repo.index.add(["f.txt"])
        repo.index.commit("init")

        result = git_diff.invoke({"path": tmp_dir})
        assert "No differences" in result

    def test_not_a_repo(self, tmp_dir):
        result = git_diff.invoke({"path": tmp_dir})
        assert "Error" in result


# ── git_log ────────────────────────────────────────────────

class TestGitLog:
    def test_shows_commits(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        fpath = os.path.join(tmp_dir, "f.txt")
        with open(fpath, "w") as f:
            f.write("v1")
        repo.index.add(["f.txt"])
        repo.index.commit("first commit")

        with open(fpath, "w") as f:
            f.write("v2")
        repo.index.add(["f.txt"])
        repo.index.commit("second commit")

        result = git_log.invoke({"path": tmp_dir, "count": 5})
        assert "first commit" in result
        assert "second commit" in result

    def test_not_a_repo(self, tmp_dir):
        result = git_log.invoke({"path": tmp_dir})
        assert "Error" in result


# ── git_commit ─────────────────────────────────────────────

class TestGitCommit:
    def test_commits_files(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        fpath = os.path.join(tmp_dir, "init.txt")
        with open(fpath, "w") as f:
            f.write("init")
        repo.index.add(["init.txt"])
        repo.index.commit("initial")

        new_file = os.path.join(tmp_dir, "new.py")
        with open(new_file, "w") as f:
            f.write("print('new')")

        result = git_commit.invoke({"path": tmp_dir, "files": "new.py", "message": "add new file"})
        assert "Committed" in result

        # Verify commit exists in log
        log = git_log.invoke({"path": tmp_dir, "count": 1})
        assert "add new file" in log

    def test_refuses_dot_add(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        with open(os.path.join(tmp_dir, "x.txt"), "w") as f:
            f.write("x")
        repo.index.add(["x.txt"])
        repo.index.commit("init")

        result = git_commit.invoke({"path": tmp_dir, "files": ".", "message": "bad"})
        assert "Refused" in result

    def test_refuses_all_flag(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        with open(os.path.join(tmp_dir, "x.txt"), "w") as f:
            f.write("x")
        repo.index.add(["x.txt"])
        repo.index.commit("init")

        result = git_commit.invoke({"path": tmp_dir, "files": "-A", "message": "bad"})
        assert "Refused" in result

    def test_refuses_star(self, tmp_dir):
        repo = gitlib.Repo.init(tmp_dir)
        with open(os.path.join(tmp_dir, "x.txt"), "w") as f:
            f.write("x")
        repo.index.add(["x.txt"])
        repo.index.commit("init")

        result = git_commit.invoke({"path": tmp_dir, "files": "*", "message": "bad"})
        assert "Refused" in result

    def test_empty_files(self, tmp_dir):
        result = git_commit.invoke({"path": tmp_dir, "files": "", "message": "test"})
        assert "Error" in result

    def test_empty_message(self, tmp_dir):
        result = git_commit.invoke({"path": tmp_dir, "files": "f.txt", "message": ""})
        assert "Error" in result
