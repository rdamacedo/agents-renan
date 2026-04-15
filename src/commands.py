"""Slash commands — /rewind and future commands."""

import sqlite3
import uuid

import chainlit as cl
from langgraph.checkpoint.memory import MemorySaver

from src.db import DB_PATH


def rewind_thread_db(db_path: str, thread_id: str, keep: int | None = None) -> dict:
    """Pure DB function: rewind a thread to keep only the first *keep* user messages.

    Returns a dict describing the outcome:
      {"action": "info",    "total": int}
      {"action": "noop",    "total": int}
      {"action": "rewound", "kept": int, "deleted": int, "history": list}
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        'SELECT "id", "type", "createdAt" FROM steps '
        'WHERE "threadId" = ? ORDER BY "createdAt" ASC',
        (thread_id,),
    ).fetchall()

    user_steps = [r for r in rows if r["type"] == "user_message"]
    total = len(user_steps)

    if keep is None:
        conn.close()
        return {"action": "info", "total": total}

    if keep < 0 or keep >= total:
        conn.close()
        return {"action": "noop", "total": total}

    # Everything at or after the keep-th user message gets deleted
    cutoff_time = user_steps[keep]["createdAt"]
    steps_to_delete = [r["id"] for r in rows if r["createdAt"] >= cutoff_time]

    if steps_to_delete:
        placeholders = ",".join("?" * len(steps_to_delete))
        conn.execute(f'DELETE FROM feedbacks WHERE "forId" IN ({placeholders})', steps_to_delete)
        conn.execute(f'DELETE FROM elements WHERE "forId" IN ({placeholders})', steps_to_delete)
        conn.execute(f'DELETE FROM steps WHERE "id" IN ({placeholders})', steps_to_delete)
        conn.commit()

    # Rebuild conversation history from remaining steps
    remaining = conn.execute(
        'SELECT "type", "output" FROM steps '
        'WHERE "threadId" = ? ORDER BY "createdAt" ASC',
        (thread_id,),
    ).fetchall()
    conn.close()

    history = []
    for r in remaining:
        output = (r["output"] or "").strip()
        if not output:
            continue
        if r["type"] == "user_message":
            history.append(("user", output))
        elif r["type"] == "assistant_message":
            history.append(("assistant", output))

    return {
        "action": "rewound",
        "kept": keep,
        "deleted": total - keep,
        "history": history,
        "deleted_ids": steps_to_delete,
    }


async def handle_rewind(text: str):
    """Chainlit handler for the /rewind command.

    Usage:  /rewind 2   → keeps messages 1-2, discards everything after.
            /rewind      → shows current message count.
    """
    ctx_thread_id = cl.context.session.thread_id

    parts = text.split()
    keep = None
    if len(parts) >= 2:
        try:
            keep = int(parts[1])
        except ValueError:
            await cl.Message(content="Usage: `/rewind <number>` — e.g. `/rewind 2`").send()
            return

    result = rewind_thread_db(DB_PATH, ctx_thread_id, keep)

    if result["action"] == "info":
        await cl.Message(
            content=f"This conversation has **{result['total']}** user messages.\n\n"
                    f"Usage: `/rewind 2` — keeps the first 2 exchanges, discards the rest."
        ).send()
    elif result["action"] == "noop":
        await cl.Message(
            content=f"Nothing to rewind. You have **{result['total']}** user messages; "
                    f"`/rewind` target must be between 0 and {result['total'] - 1}."
        ).send()
    elif result["action"] == "rewound":
        # Remove deleted steps from the UI
        emitter = cl.context.emitter
        for step_id in result.get("deleted_ids", []):
            await emitter.delete_step({"id": step_id})

        checkpointer = MemorySaver()
        cl.user_session.set("checkpointer", checkpointer)
        cl.user_session.set("thread_id", str(uuid.uuid4()))
        cl.user_session.set("resumed_history", result["history"])
        cl.user_session.set("exchange_count", result["kept"])
