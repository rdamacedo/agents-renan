"""Tests for tools/web/ — web_search, fetch_url, ingest_to_kb."""

import os
from unittest.mock import patch, MagicMock

from tools.web.web_search import web_search
from tools.web.fetch_url import fetch_url
from tools.web.ingest_to_kb import ingest_to_kb


# ── web_search ─────────────────────────────────────────────

class TestWebSearch:
    def test_returns_results(self):
        mock_results = [
            {"title": "Python Docs", "href": "https://docs.python.org", "body": "Official docs"},
            {"title": "Real Python", "href": "https://realpython.com", "body": "Tutorials"},
        ]
        with patch("tools.web.web_search.DDGS") as MockDDGS:
            mock_instance = MagicMock()
            mock_instance.__enter__ = MagicMock(return_value=mock_instance)
            mock_instance.__exit__ = MagicMock(return_value=False)
            mock_instance.text.return_value = mock_results
            MockDDGS.return_value = mock_instance

            result = web_search.invoke({"query": "python tutorial", "max_results": 2})
            assert "Python Docs" in result
            assert "Real Python" in result

    def test_no_results(self):
        with patch("tools.web.web_search.DDGS") as MockDDGS:
            mock_instance = MagicMock()
            mock_instance.__enter__ = MagicMock(return_value=mock_instance)
            mock_instance.__exit__ = MagicMock(return_value=False)
            mock_instance.text.return_value = []
            MockDDGS.return_value = mock_instance

            result = web_search.invoke({"query": "xyznonexistent123"})
            assert "No results" in result

    def test_handles_exception(self):
        with patch("tools.web.web_search.DDGS") as MockDDGS:
            MockDDGS.side_effect = Exception("Network error")
            result = web_search.invoke({"query": "test"})
            assert "Error" in result


# ── fetch_url ──────────────────────────────────────────────

class TestFetchUrl:
    def test_invalid_url(self):
        result = fetch_url.invoke({"url": "not-a-url"})
        assert "Error" in result

    def test_extracts_content(self):
        with patch("tools.web.fetch_url.trafilatura") as mock_traf:
            mock_traf.fetch_url.return_value = "<html><body>Article text here</body></html>"
            mock_traf.extract.return_value = "Article text here"
            result = fetch_url.invoke({"url": "https://example.com/article"})
            assert "Article text here" in result

    def test_empty_content(self):
        with patch("tools.web.fetch_url.trafilatura") as mock_traf:
            mock_traf.fetch_url.return_value = "<html></html>"
            mock_traf.extract.return_value = ""
            result = fetch_url.invoke({"url": "https://example.com/empty"})
            assert "Error" in result

    def test_download_failure(self):
        with patch("tools.web.fetch_url.trafilatura") as mock_traf:
            mock_traf.fetch_url.return_value = None
            result = fetch_url.invoke({"url": "https://example.com/down"})
            assert "Error" in result


# ── ingest_to_kb ───────────────────────────────────────────

class TestIngestToKb:
    def test_ingest_local_file(self, tmp_dir, monkeypatch):
        # Create a source file
        src = os.path.join(tmp_dir, "source.md")
        with open(src, "w") as f:
            f.write("# Some Content\nLorem ipsum dolor sit amet.")

        # Point _kb_dir to a temp location
        kb_dir = os.path.join(tmp_dir, "kb")
        os.makedirs(kb_dir)
        monkeypatch.setattr("tools.web.ingest_to_kb._kb_dir", lambda: kb_dir)
        monkeypatch.setattr("tools.web.ingest_to_kb._rebuild_kb_index", lambda: ["test"])

        result = ingest_to_kb.invoke({"source": src, "topic": "Test Topic"})
        assert "Saved" in result
        assert os.path.isfile(os.path.join(kb_dir, "test-topic.md"))

    def test_empty_topic(self, monkeypatch):
        monkeypatch.setattr("tools.web.ingest_to_kb._kb_dir", lambda: "/tmp/fakekb")
        result = ingest_to_kb.invoke({"source": "http://example.com", "topic": "!!!"})
        assert "Error" in result

    def test_missing_local_file(self, monkeypatch):
        monkeypatch.setattr("tools.web.ingest_to_kb._kb_dir", lambda: "/tmp/fakekb")
        result = ingest_to_kb.invoke({"source": "/nonexistent/file.txt", "topic": "test"})
        assert "Error" in result
