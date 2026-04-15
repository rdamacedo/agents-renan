"""Database initialization and Chainlit data layer setup."""

import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, Union

from chainlit.data.storage_clients.base import BaseStorageClient

DB_PATH = "local_chat_history.db"
DB_CONNINFO = f"sqlite+aiosqlite:///{DB_PATH}"
FILES_DIR = Path(".files")


class LocalStorageClient(BaseStorageClient):
    """Store uploaded file blobs on the local filesystem under .files/."""

    def __init__(self, base_dir: Path = FILES_DIR):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    async def upload_file(
        self,
        object_key: str,
        data: Union[bytes, str],
        mime: str = "application/octet-stream",
        overwrite: bool = True,
        content_disposition: str | None = None,
    ) -> Dict[str, Any]:
        dest = self.base_dir / object_key
        dest.parent.mkdir(parents=True, exist_ok=True)
        mode = "wb" if isinstance(data, bytes) else "w"
        with open(dest, mode) as f:
            f.write(data)
        return {"object_key": object_key, "url": dest.as_posix()}

    async def delete_file(self, object_key: str) -> bool:
        dest = self.base_dir / object_key
        if dest.exists():
            dest.unlink()
            return True
        return False

    async def get_read_url(self, object_key: str) -> str:
        return (self.base_dir / object_key).as_posix()

    async def close(self) -> None:
        pass


def init_db(db_path: str | None = None):
    """Create SQLite schema if tables are missing + migrate columns for Chainlit 2.11."""
    db_path = db_path or DB_PATH
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            "id"         TEXT PRIMARY KEY,
            "identifier" TEXT NOT NULL UNIQUE,
            "createdAt"  TEXT,
            "metadata"   TEXT DEFAULT '{}'
        );
        CREATE TABLE IF NOT EXISTS threads (
            "id"             TEXT PRIMARY KEY,
            "createdAt"      TEXT,
            "name"           TEXT,
            "userId"         TEXT,
            "userIdentifier" TEXT,
            "tags"           TEXT,
            "metadata"       TEXT DEFAULT '{}'
        );
        CREATE TABLE IF NOT EXISTS steps (
            "id"            TEXT PRIMARY KEY,
            "name"          TEXT,
            "type"          TEXT,
            "threadId"      TEXT,
            "parentId"      TEXT,
            "streaming"     INTEGER DEFAULT 0,
            "waitForAnswer" INTEGER DEFAULT 0,
            "input"         TEXT,
            "isError"       INTEGER DEFAULT 0,
            "output"        TEXT,
            "createdAt"     TEXT,
            "start"         TEXT,
            "end"           TEXT,
            "defaultOpen"   INTEGER DEFAULT 0,
            "autoCollapse"  INTEGER DEFAULT 0,
            "showInput"     TEXT,
            "metadata"      TEXT DEFAULT '{}',
            "generation"    TEXT DEFAULT 'null',
            "tags"          TEXT,
            "language"      TEXT
        );
        CREATE TABLE IF NOT EXISTS elements (
            "id"        TEXT PRIMARY KEY,
            "threadId"  TEXT,
            "type"      TEXT,
            "name"      TEXT,
            "url"       TEXT,
            "chainlitKey" TEXT,
            "display"   TEXT,
            "objectKey" TEXT,
            "size"      TEXT,
            "page"      TEXT,
            "language"  TEXT,
            "forId"     TEXT,
            "mime"      TEXT,
            "props"     TEXT
        );
        CREATE TABLE IF NOT EXISTS feedbacks (
            "id"       TEXT PRIMARY KEY,
            "forId"    TEXT,
            "threadId" TEXT,
            "value"    REAL,
            "strategy" TEXT,
            "comment"  TEXT
        );
    """)
    # Migrate existing tables — add columns that Chainlit 2.11 expects
    for col, default in [("tags", "NULL"), ("language", "NULL")]:
        try:
            conn.execute(f'ALTER TABLE steps ADD COLUMN "{col}" TEXT DEFAULT {default}')
        except sqlite3.OperationalError:
            pass  # column already exists
    try:
        conn.execute('ALTER TABLE elements ADD COLUMN "props" TEXT')
    except sqlite3.OperationalError:
        pass  # column already exists
    conn.commit()
    conn.close()


def init_data_layer():
    """Initialize DB schema and set Chainlit's data layer."""
    import chainlit.data as cl_data
    from chainlit.data.sql_alchemy import SQLAlchemyDataLayer

    init_db()
    storage_client = LocalStorageClient()
    cl_data._data_layer = SQLAlchemyDataLayer(
        conninfo=DB_CONNINFO,
        storage_provider=storage_client,
    )
