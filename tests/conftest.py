import os
import tempfile
import shutil

import pytest


@pytest.fixture
def tmp_dir():
    """Provide a temporary directory that's cleaned up after each test."""
    d = tempfile.mkdtemp(prefix="agent_test_")
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def sample_file(tmp_dir):
    """Create a sample file with numbered lines for testing."""
    path = os.path.join(tmp_dir, "sample.txt")
    lines = [f"Line {i}: content for line number {i}" for i in range(1, 21)]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path


@pytest.fixture
def sample_json_file(tmp_dir):
    """Create a sample JSON file for testing."""
    import json
    path = os.path.join(tmp_dir, "data.json")
    data = {"name": "Renan", "items": [1, 2, 3], "nested": {"key": "value"}}
    with open(path, "w") as f:
        json.dump(data, f)
    return path
