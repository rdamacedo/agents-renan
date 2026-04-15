"""Tests for tools/filesystem/ — read_file, write_file, edit_file, list_directory, glob_search, grep_search."""

import os

from tools.filesystem.read_file import read_file
from tools.filesystem.write_file import write_file
from tools.filesystem.edit_file import edit_file
from tools.filesystem.list_directory import list_directory
from tools.filesystem.glob_search import glob_search
from tools.filesystem.grep_search import grep_search


# ── read_file ──────────────────────────────────────────────

class TestReadFile:
    def test_reads_full_file(self, sample_file):
        result = read_file.invoke({"file_path": sample_file})
        assert "Line 1:" in result
        assert "Line 20:" in result
        assert "lines 1–20 of 20" in result

    def test_reads_line_range(self, sample_file):
        result = read_file.invoke({"file_path": sample_file, "start_line": 5, "end_line": 7})
        assert "Line 5:" in result
        assert "Line 7:" in result
        assert "Line 8:" not in result

    def test_missing_file(self):
        result = read_file.invoke({"file_path": "/nonexistent/file.txt"})
        assert "Error" in result

    def test_start_beyond_end(self, sample_file):
        result = read_file.invoke({"file_path": sample_file, "start_line": 999})
        assert "Error" in result
        assert "beyond" in result


# ── write_file ─────────────────────────────────────────────

class TestWriteFile:
    def test_creates_file(self, tmp_dir):
        path = os.path.join(tmp_dir, "new.txt")
        result = write_file.invoke({"file_path": path, "content": "hello\nworld"})
        assert "Written" in result
        assert os.path.isfile(path)
        with open(path) as f:
            assert f.read() == "hello\nworld"

    def test_creates_nested_dirs(self, tmp_dir):
        path = os.path.join(tmp_dir, "a", "b", "c", "deep.txt")
        result = write_file.invoke({"file_path": path, "content": "deep"})
        assert "Written" in result
        assert os.path.isfile(path)

    def test_overwrites_existing(self, sample_file):
        write_file.invoke({"file_path": sample_file, "content": "overwritten"})
        with open(sample_file) as f:
            assert f.read() == "overwritten"


# ── edit_file ──────────────────────────────────────────────

class TestEditFile:
    def test_replaces_exact_match(self, tmp_dir):
        path = os.path.join(tmp_dir, "edit_me.txt")
        with open(path, "w") as f:
            f.write("foo bar baz\nhello world\n")

        result = edit_file.invoke({"file_path": path, "old_string": "hello world", "new_string": "hi earth"})
        assert "Edited" in result
        with open(path) as f:
            assert "hi earth" in f.read()

    def test_fails_when_not_found(self, tmp_dir):
        path = os.path.join(tmp_dir, "edit_me.txt")
        with open(path, "w") as f:
            f.write("only this content\n")

        result = edit_file.invoke({"file_path": path, "old_string": "nonexistent", "new_string": "x"})
        assert "Error" in result
        assert "not found" in result

    def test_fails_when_multiple_matches(self, tmp_dir):
        path = os.path.join(tmp_dir, "dups.txt")
        with open(path, "w") as f:
            f.write("dup\ndup\n")

        result = edit_file.invoke({"file_path": path, "old_string": "dup", "new_string": "x"})
        assert "Error" in result
        assert "2 times" in result

    def test_missing_file(self):
        result = edit_file.invoke({"file_path": "/nonexistent", "old_string": "a", "new_string": "b"})
        assert "Error" in result


# ── list_directory ─────────────────────────────────────────

class TestListDirectory:
    def test_lists_contents(self, tmp_dir):
        # Create some files and dirs
        os.makedirs(os.path.join(tmp_dir, "subdir"))
        with open(os.path.join(tmp_dir, "file.txt"), "w") as f:
            f.write("x")

        result = list_directory.invoke({"path": tmp_dir})
        assert "subdir/" in result
        assert "file.txt" in result

    def test_invalid_path(self):
        result = list_directory.invoke({"path": "/nonexistent_dir_12345"})
        assert "Error" in result

    def test_empty_dir(self, tmp_dir):
        empty = os.path.join(tmp_dir, "empty")
        os.makedirs(empty)
        result = list_directory.invoke({"path": empty})
        assert "empty" in result.lower()


# ── glob_search ────────────────────────────────────────────

class TestGlobSearch:
    def test_finds_files(self, tmp_dir):
        os.makedirs(os.path.join(tmp_dir, "src"))
        with open(os.path.join(tmp_dir, "src", "app.py"), "w") as f:
            f.write("x")
        with open(os.path.join(tmp_dir, "readme.md"), "w") as f:
            f.write("y")

        result = glob_search.invoke({"pattern": "**/*.py", "root": tmp_dir})
        assert "app.py" in result
        assert "readme.md" not in result

    def test_no_matches(self, tmp_dir):
        result = glob_search.invoke({"pattern": "**/*.xyz", "root": tmp_dir})
        assert "No files" in result

    def test_invalid_root(self):
        result = glob_search.invoke({"pattern": "*", "root": "/nonexistent_12345"})
        assert "Error" in result


# ── grep_search ────────────────────────────────────────────

class TestGrepSearch:
    def test_finds_pattern(self, tmp_dir):
        with open(os.path.join(tmp_dir, "code.py"), "w") as f:
            f.write("def hello():\n    pass\n\ndef world():\n    return 42\n")

        result = grep_search.invoke({"pattern": "def \\w+", "path": tmp_dir})
        assert "hello" in result
        assert "world" in result

    def test_include_filter(self, tmp_dir):
        with open(os.path.join(tmp_dir, "code.py"), "w") as f:
            f.write("target_word\n")
        with open(os.path.join(tmp_dir, "notes.md"), "w") as f:
            f.write("target_word\n")

        result = grep_search.invoke({"pattern": "target_word", "path": tmp_dir, "include": "*.py"})
        assert "code.py" in result
        assert "notes.md" not in result

    def test_no_matches(self, tmp_dir):
        with open(os.path.join(tmp_dir, "empty.txt"), "w") as f:
            f.write("nothing here\n")

        result = grep_search.invoke({"pattern": "zzz_nonexistent", "path": tmp_dir})
        assert "No matches" in result

    def test_invalid_regex(self, tmp_dir):
        result = grep_search.invoke({"pattern": "[invalid", "path": tmp_dir})
        assert "Error" in result
