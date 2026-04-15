"""Tests for tools/knowledge/ and tools/comms/."""

import os

from tools.knowledge.search_kb import search_knowledge_base
from tools.comms.draft_message import draft_professional_message


# ── search_knowledge_base ──────────────────────────────────

class TestSearchKnowledgeBase:
    def test_finds_topic(self, tmp_dir, monkeypatch):
        kb_dir = os.path.join(tmp_dir, "kb")
        os.makedirs(kb_dir)

        # Create a KB index
        with open(os.path.join(kb_dir, "KB_INDEX.md"), "w") as f:
            f.write("[architecture]:{architecture.md}\n")
            f.write("[code-guidelines]:{code-guidelines.md}\n")

        # Create the actual file
        with open(os.path.join(kb_dir, "architecture.md"), "w") as f:
            f.write("# Architecture\nMicroservices pattern")

        monkeypatch.setattr("tools.knowledge.search_kb._kb_dir", lambda: kb_dir)

        result = search_knowledge_base.invoke({"topic": "architecture"})
        assert "Architecture" in result
        assert "Microservices" in result

    def test_fuzzy_match(self, tmp_dir, monkeypatch):
        kb_dir = os.path.join(tmp_dir, "kb")
        os.makedirs(kb_dir)

        with open(os.path.join(kb_dir, "KB_INDEX.md"), "w") as f:
            f.write("[code-guidelines]:{code-guidelines.md}\n")

        with open(os.path.join(kb_dir, "code-guidelines.md"), "w") as f:
            f.write("# Code Guidelines\nUse type hints")

        monkeypatch.setattr("tools.knowledge.search_kb._kb_dir", lambda: kb_dir)

        result = search_knowledge_base.invoke({"topic": "guidelines"})
        assert "Code Guidelines" in result

    def test_no_match(self, tmp_dir, monkeypatch):
        kb_dir = os.path.join(tmp_dir, "kb")
        os.makedirs(kb_dir)

        with open(os.path.join(kb_dir, "KB_INDEX.md"), "w") as f:
            f.write("[architecture]:{architecture.md}\n")

        with open(os.path.join(kb_dir, "architecture.md"), "w") as f:
            f.write("# Architecture")

        monkeypatch.setattr("tools.knowledge.search_kb._kb_dir", lambda: kb_dir)

        result = search_knowledge_base.invoke({"topic": "xyzxyz"})
        assert "No matching" in result or "Available topics" in result

    def test_missing_index(self, tmp_dir, monkeypatch):
        monkeypatch.setattr("tools.knowledge.search_kb._kb_dir", lambda: tmp_dir)
        result = search_knowledge_base.invoke({"topic": "anything"})
        assert "Error" in result


# ── draft_professional_message ─────────────────────────────

class TestDraftMessage:
    def test_basic_draft(self):
        result = draft_professional_message.invoke({
            "context": "Schedule a meeting about Q3 planning",
            "recipient": "John",
            "tone": "friendly",
        })
        assert "John" in result
        assert "friendly" in result
        assert "Q3 planning" in result

    def test_default_tone(self):
        result = draft_professional_message.invoke({
            "context": "Follow up on PR review",
            "recipient": "Team",
        })
        assert "professional" in result
        assert "Team" in result
