"""Tests for /rewind command (DB operations) and database initialization."""

import os
import sqlite3
import tempfile

import pytest

from src.db import init_db
from src.commands import rewind_thread_db


@pytest.fixture
def test_db():
    """Create a temporary test database with full schema."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db(path)
    yield path
    os.unlink(path)


def _insert_step(conn, step_id, thread_id, step_type, output, created_at):
    conn.execute(
        'INSERT INTO steps ("id","type","threadId","output","createdAt") '
        "VALUES (?,?,?,?,?)",
        (step_id, step_type, thread_id, output, created_at),
    )


def _seed_conversation(db_path, thread_id, exchanges):
    """Insert a series of (user_msg, assistant_msg) pairs with ascending timestamps."""
    conn = sqlite3.connect(db_path)
    for i, (user_msg, asst_msg) in enumerate(exchanges):
        ts_user = f"2025-01-01T00:{i:02d}:00"
        ts_asst = f"2025-01-01T00:{i:02d}:30"
        _insert_step(conn, f"{thread_id}_u{i}", thread_id, "user_message", user_msg, ts_user)
        _insert_step(conn, f"{thread_id}_a{i}", thread_id, "assistant_message", asst_msg, ts_asst)
    conn.commit()
    conn.close()


# ── init_db tests ─────────────────────────────────────────────────────


class TestInitDb:
    def test_creates_all_tables(self, test_db):
        conn = sqlite3.connect(test_db)
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        conn.close()
        assert tables >= {"users", "threads", "steps", "elements", "feedbacks"}

    def test_idempotent(self, test_db):
        """Running init_db a second time must not raise."""
        init_db(test_db)
        conn = sqlite3.connect(test_db)
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        conn.close()
        assert "steps" in tables

    def test_steps_has_tags_and_language(self, test_db):
        conn = sqlite3.connect(test_db)
        cols = {r[1] for r in conn.execute("PRAGMA table_info(steps)").fetchall()}
        conn.close()
        assert "tags" in cols
        assert "language" in cols

    def test_elements_has_props(self, test_db):
        conn = sqlite3.connect(test_db)
        cols = {r[1] for r in conn.execute("PRAGMA table_info(elements)").fetchall()}
        conn.close()
        assert "props" in cols


# ── rewind_thread_db — info mode ──────────────────────────────────────


class TestRewindInfo:
    def test_returns_total(self, test_db):
        _seed_conversation(test_db, "t1", [("Hello", "Hi"), ("How?", "Fine")])
        result = rewind_thread_db(test_db, "t1", keep=None)
        assert result["action"] == "info"
        assert result["total"] == 2

    def test_empty_thread(self, test_db):
        result = rewind_thread_db(test_db, "nonexistent", keep=None)
        assert result["action"] == "info"
        assert result["total"] == 0


# ── rewind_thread_db — noop cases ────────────────────────────────────


class TestRewindNoop:
    def test_keep_negative(self, test_db):
        _seed_conversation(test_db, "t1", [("A", "B")])
        result = rewind_thread_db(test_db, "t1", keep=-1)
        assert result["action"] == "noop"

    def test_keep_equals_total(self, test_db):
        _seed_conversation(test_db, "t1", [("A", "B"), ("C", "D")])
        result = rewind_thread_db(test_db, "t1", keep=2)
        assert result["action"] == "noop"

    def test_keep_exceeds_total(self, test_db):
        _seed_conversation(test_db, "t1", [("A", "B")])
        result = rewind_thread_db(test_db, "t1", keep=5)
        assert result["action"] == "noop"


# ── rewind_thread_db — actual rewind ─────────────────────────────────


class TestRewindExecution:
    def test_keep_first_exchange(self, test_db):
        _seed_conversation(
            test_db, "t1", [("msg1", "resp1"), ("msg2", "resp2"), ("msg3", "resp3")]
        )
        result = rewind_thread_db(test_db, "t1", keep=1)
        assert result["action"] == "rewound"
        assert result["kept"] == 1
        assert result["deleted"] == 2
        assert result["history"] == [("user", "msg1"), ("assistant", "resp1")]
        assert len(result["deleted_ids"]) == 4  # 2 user + 2 assistant steps

    def test_keep_zero(self, test_db):
        _seed_conversation(test_db, "t1", [("msg1", "resp1"), ("msg2", "resp2")])
        result = rewind_thread_db(test_db, "t1", keep=0)
        assert result["action"] == "rewound"
        assert result["kept"] == 0
        assert result["deleted"] == 2
        assert result["history"] == []
        assert len(result["deleted_ids"]) == 4  # all steps removed

    def test_steps_actually_deleted_from_db(self, test_db):
        _seed_conversation(test_db, "t1", [("msg1", "resp1"), ("msg2", "resp2")])
        rewind_thread_db(test_db, "t1", keep=1)

        conn = sqlite3.connect(test_db)
        remaining = conn.execute(
            'SELECT COUNT(*) FROM steps WHERE "threadId" = ?', ("t1",)
        ).fetchone()[0]
        conn.close()
        assert remaining == 2  # 1 user + 1 assistant

    def test_other_threads_unaffected(self, test_db):
        _seed_conversation(test_db, "t1", [("A", "B"), ("C", "D")])
        _seed_conversation(test_db, "t2", [("X", "Y")])

        rewind_thread_db(test_db, "t1", keep=1)

        conn = sqlite3.connect(test_db)
        t2_count = conn.execute(
            'SELECT COUNT(*) FROM steps WHERE "threadId" = ?', ("t2",)
        ).fetchone()[0]
        conn.close()
        assert t2_count == 2  # t2 untouched

    def test_feedbacks_and_elements_cascade(self, test_db):
        _seed_conversation(test_db, "t1", [("msg1", "resp1"), ("msg2", "resp2")])

        conn = sqlite3.connect(test_db)
        # Attach feedback and element to the second exchange (will be deleted)
        conn.execute(
            'INSERT INTO feedbacks ("id","forId","threadId","value") VALUES (?,?,?,?)',
            ("fb1", "t1_u1", "t1", 1.0),
        )
        conn.execute(
            'INSERT INTO elements ("id","threadId","forId","type","name") VALUES (?,?,?,?,?)',
            ("el1", "t1", "t1_a1", "text", "test"),
        )
        conn.commit()
        conn.close()

        rewind_thread_db(test_db, "t1", keep=1)

        conn = sqlite3.connect(test_db)
        fb_count = conn.execute("SELECT COUNT(*) FROM feedbacks").fetchone()[0]
        el_count = conn.execute("SELECT COUNT(*) FROM elements").fetchone()[0]
        conn.close()
        assert fb_count == 0
        assert el_count == 0
