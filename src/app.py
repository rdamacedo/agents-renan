"""Chainlit application — all UI handlers, settings, auth, and session management."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import asyncio
import logging
import uuid
import os

import chainlit as cl
from chainlit.context import context
from chainlit.user import User
from chainlit.input_widget import Select, TextInput
from langchain_core.tools import Tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import GraphRecursionError

from src.agent import create_agent, get_auto_model, MODELS
from src.db import init_data_layer
from src.commands import handle_rewind
from src.streaming import run_agent
from tools import discover_tools, filter_tools_for_message

logger = logging.getLogger(__name__)

# ── Boot-time initialization ──────────────────────────────────────────
init_data_layer()
base_tools = discover_tools()


# ── Session setup ─────────────────────────────────────────────────────


def setup_agent(persona: str, model_name: str):
    """Initializes session state: checkpointer, tools, sub-agent factories."""
    cl.user_session.set("persona", persona)
    cl.user_session.set("model", model_name)

    checkpointer = MemorySaver()
    cl.user_session.set("checkpointer", checkpointer)
    cl.user_session.set("thread_id", str(uuid.uuid4()))
    cl.user_session.set("exchange_count", 0)

    # ── Sub-agent factories (built on-demand with filtered tools) ─────
    async def call_subagent_func(task_description: str) -> str:
        """Call a specialized Software Architect subagent to help with a task."""
        filtered = filter_tools_for_message(task_description, base_tools)
        agent = create_agent("software_architect", model_name, filtered)
        response_state = await agent.ainvoke({"messages": [("user", task_description)]})
        return response_state["messages"][-1].content

    async def call_planner_func(task_description: str) -> str:
        """Call a Planner subagent to create or update implementation plans."""
        filtered = filter_tools_for_message(task_description, base_tools)
        agent = create_agent("planner", model_name, filtered)
        response_state = await agent.ainvoke({"messages": [("user", task_description)]})
        return response_state["messages"][-1].content

    async def call_personal_trainer_func(task_description: str) -> str:
        """Call a Personal Trainer subagent powered by the M.A.F. program to help with workouts and training."""
        filtered = filter_tools_for_message(
            task_description + " treino training workout exercise", base_tools
        )
        agent = create_agent("personal_trainer", model_name, filtered)
        response_state = await agent.ainvoke({"messages": [("user", task_description)]})
        return response_state["messages"][-1].content

    subagent_tool = Tool(
        name="Ask_Software_Architect",
        coroutine=call_subagent_func,
        description="Useful for when you need to delegate a complex system design task to an expert subagent.",
        func=lambda _: "Use async version",
    )

    planner_tool = Tool(
        name="Ask_Planner",
        coroutine=call_planner_func,
        description="Useful for creating, updating, or reviewing implementation plans. The planner grounds plans in team guidelines from the knowledge base.",
        func=lambda _: "Use async version",
    )

    personal_trainer_tool = Tool(
        name="Ask_Personal_Trainer",
        coroutine=call_personal_trainer_func,
        description="Useful for getting workout plans, exercise guidance, and training advice based on the M.A.F. (Método Mulher Antifrágil) program by Diego Guerra. Delegate any fitness or training question to this subagent.",
        func=lambda _: "Use async version",
    )

    all_tools = base_tools + [subagent_tool, planner_tool, personal_trainer_tool]
    cl.user_session.set("all_tools", all_tools)


# ── Auth ──────────────────────────────────────────────────────────────


@cl.password_auth_callback
async def auth_callback(username: str, password: str):
    """Simple local auth — accepts any credentials to enable chat history."""
    return User(identifier=username or "local", metadata={"role": "user"})


# ── Chat resume ───────────────────────────────────────────────────────


@cl.on_chat_resume
async def on_chat_resume(thread):
    """Restore agent session state when the user reopens an old conversation."""
    persona = "default"
    model_name = get_auto_model(persona)
    setup_agent(persona, model_name)

    history = []
    for step in thread.get("steps", []):
        step_type = step.get("type")
        output = (step.get("output") or "").strip()
        if not output:
            continue
        if step_type == "user_message":
            history.append(("user", output))
        elif step_type == "assistant_message":
            history.append(("assistant", output))
    cl.user_session.set("resumed_history", history)
    cl.user_session.set("exchange_count", len([h for h in history if h[0] == "user"]))


# ── Chat start & settings ────────────────────────────────────────────


@cl.on_chat_start
async def on_chat_start():
    settings = await cl.ChatSettings(
        [
            Select(
                id="ModelStrategy",
                label="Model Strategy",
                values=["Auto (persona decides)", "Manual (pick model)"],
                initial_index=0,
            ),
            Select(
                id="Model",
                label="Ollama Model (Manual mode)",
                values=list(MODELS.values()),
                initial_index=0,
            ),
            Select(
                id="Persona",
                label="Agent Persona",
                values=[
                    "default",
                    "software_architect",
                    "secretary",
                    "planner",
                    "personal_trainer",
                ],
                initial_index=0,
            ),
            TextInput(
                id="CustomModel",
                label="Custom Model (overrides dropdown if typed)",
                initial="",
            ),
        ]
    ).send()

    persona = settings["Persona"]
    strategy = settings["ModelStrategy"]

    if settings.get("CustomModel"):
        model_name = settings["CustomModel"]
    elif strategy.startswith("Auto"):
        model_name = get_auto_model(persona)
    else:
        model_name = settings["Model"]

    setup_agent(persona, model_name)

    tier = "auto" if strategy.startswith("Auto") else "manual"
    await cl.Message(
        content=f"**Ikigai Agent** — running **{persona}** on `{model_name}` ({tier})\n\n"
        f"Tools: shell, explore codebase, knowledge base, URL scraping, planner & architect sub-agents.\n\n"
        f"💡 **Commands:** `/rewind N` — roll back to the Nth message\n\n"
        f"Change model or persona anytime via the **⚙️ Settings** icon."
    ).send()


@cl.on_settings_update
async def setup_agent_settings(settings):
    persona = settings["Persona"]
    strategy = settings["ModelStrategy"]

    if settings.get("CustomModel"):
        model_name = settings["CustomModel"]
    elif strategy.startswith("Auto"):
        model_name = get_auto_model(persona)
    else:
        model_name = settings["Model"]

    os.environ["AGENT_MODEL"] = model_name
    os.environ["AGENT_PERSONA"] = persona

    setup_agent(persona, model_name)
    tier = "auto" if strategy.startswith("Auto") else "manual"
    await cl.Message(
        content=f"⚙️ **Settings updated!** Restarted agent as **{persona}** on **{model_name}** ({tier})."
    ).send()


# ── File extraction helper ────────────────────────────────────────────

BINARY_MIME_PREFIXES = (
    "image/",
    "audio/",
    "video/",
    "application/zip",
    "application/gzip",
    "application/x-tar",
    "application/octet-stream",
)

BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".ico",
    ".webp",
    ".svg",
    ".mp3",
    ".wav",
    ".ogg",
    ".flac",
    ".mp4",
    ".avi",
    ".mkv",
    ".mov",
    ".zip",
    ".tar",
    ".gz",
    ".bz2",
    ".7z",
    ".rar",
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".bin",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
}

# File types we can extract structured text from (even though they're binary)
EXTRACTABLE_EXTENSIONS = {".pdf"}
EXTRACTABLE_MIMES = {"application/pdf"}


def _extract_pdf_text(file_path: str) -> str | None:
    """Extract text from a PDF using pymupdf."""
    try:
        import pymupdf

        pages = []
        with pymupdf.open(file_path) as doc:
            for i, page in enumerate(doc, 1):
                text = page.get_text().strip()
                if text:
                    pages.append(f"[Page {i}]\n{text}")
        if pages:
            return "\n\n".join(pages)
        logger.warning("PDF has no extractable text: %s", file_path)
        return "[PDF file contains no extractable text (scanned/image-only PDF)]"
    except Exception as e:
        logger.warning("Failed to extract PDF text from %s: %s", file_path, e)
        return None


def _is_extractable_file(name: str, mime: str | None) -> bool:
    """Check if this is a binary file we can still extract text from (e.g. PDF)."""
    ext = Path(name).suffix.lower()
    if ext in EXTRACTABLE_EXTENSIONS:
        return True
    if mime and mime in EXTRACTABLE_MIMES:
        return True
    return False


def _is_binary_file(name: str, mime: str | None) -> bool:
    """Heuristic: is this file definitely binary (not readable as text)?"""
    ext = Path(name).suffix.lower()
    if ext in BINARY_EXTENSIONS:
        return True
    if mime and any(mime.startswith(p) for p in BINARY_MIME_PREFIXES):
        return True
    return False


def _read_file_content(element) -> str | None:
    """Read the text content of an uploaded element, returning a label for binary files."""
    name = element.name or "unknown"
    mime = getattr(element, "mime", None) or ""

    # Handle extractable binary formats (PDF, etc.) first
    if _is_extractable_file(name, mime):
        # Try element.path
        if element.path and Path(element.path).exists():
            result = _extract_pdf_text(element.path)
            if result:
                return result
        # Try url path (LocalStorageClient)
        if hasattr(element, "url") and element.url and Path(element.url).exists():
            result = _extract_pdf_text(element.url)
            if result:
                return result
        return f"[Could not extract text from {name}]"

    if _is_binary_file(name, mime):
        return f"[Binary file: {name} ({mime or 'unknown type'}) — cannot extract text]"

    # Try element.path first (Chainlit stores uploaded files on disk)
    if element.path:
        file_path = Path(element.path)
        if file_path.exists():
            try:
                return file_path.read_text(errors="replace")
            except Exception as e:
                logger.warning(
                    "Failed to read file %s at %s: %s", name, element.path, e
                )
        else:
            logger.warning("File path does not exist: %s", element.path)

    # Fallback to in-memory content
    if hasattr(element, "content") and element.content:
        if isinstance(element.content, str):
            return element.content
        try:
            return element.content.decode("utf-8", errors="replace")
        except Exception as e:
            logger.warning("Failed to decode content for %s: %s", name, e)

    # Fallback: try URL-based path (our LocalStorageClient stores here)
    if hasattr(element, "url") and element.url:
        url_path = Path(element.url)
        if url_path.exists():
            try:
                return url_path.read_text(errors="replace")
            except Exception as e:
                logger.warning(
                    "Failed to read file %s from url path %s: %s", name, element.url, e
                )

    logger.warning("Could not read file %s from any source", name)
    return None


# ── Message handler ───────────────────────────────────────────────────


@cl.on_message
async def on_message(message: cl.Message):
    text = message.content.strip()
    if text.lower().startswith("/rewind"):
        await handle_rewind(text)
        return

    # ── Extract uploaded file contents ────────────────────────────────
    file_parts = []

    # Primary: read from message.elements (set by Chainlit emitter)
    if message.elements:
        logger.info("Message has %d element(s)", len(message.elements))
        for element in message.elements:
            name = getattr(element, "name", "unknown")
            logger.info(
                "  Element: name=%s type=%s mime=%s path=%s url=%s has_content=%s",
                name,
                getattr(element, "type", None),
                getattr(element, "mime", None),
                getattr(element, "path", None),
                getattr(element, "url", None),
                element.content is not None if hasattr(element, "content") else "N/A",
            )
            content = _read_file_content(element)
            if content is None:
                file_parts.append(
                    f"--- File: {name} ---\n(Could not read file content)\n--- End of {name} ---"
                )
                continue

            max_chars = 50_000
            if len(content) > max_chars:
                content = (
                    content[:max_chars]
                    + f"\n\n... (truncated, {len(content)} chars total)"
                )
            file_parts.append(f"--- File: {name} ---\n{content}\n--- End of {name} ---")

    # Fallback: read directly from session files (authoritative source)
    if not file_parts:
        try:
            session = context.session
            if hasattr(session, "files") and session.files:
                logger.info("Fallback: session has %d file(s)", len(session.files))
                for file_id, file_info in session.files.items():
                    name = file_info.get("name", "unknown")
                    file_path = file_info.get("path")
                    mime = file_info.get("type", "")
                    logger.info(
                        "  Session file: name=%s path=%s mime=%s", name, file_path, mime
                    )

                    if not file_path or not Path(file_path).exists():
                        continue

                    # Handle extractable binary formats (PDF)
                    if _is_extractable_file(name, mime):
                        content = _extract_pdf_text(str(file_path))
                        if content:
                            max_chars = 50_000
                            if len(content) > max_chars:
                                content = (
                                    content[:max_chars]
                                    + f"\n\n... (truncated, {len(content)} chars total)"
                                )
                            file_parts.append(
                                f"--- File: {name} ---\n{content}\n--- End of {name} ---"
                            )
                        else:
                            file_parts.append(
                                f"--- File: {name} ---\n[Could not extract text from {name}]\n--- End of {name} ---"
                            )
                        continue

                    if _is_binary_file(name, mime):
                        file_parts.append(
                            f"--- File: {name} ---\n[Binary file: {name} ({mime or 'unknown type'})]\n--- End of {name} ---"
                        )
                        continue

                    try:
                        content = Path(file_path).read_text(errors="replace")
                        max_chars = 50_000
                        if len(content) > max_chars:
                            content = (
                                content[:max_chars]
                                + f"\n\n... (truncated, {len(content)} chars total)"
                            )
                        file_parts.append(
                            f"--- File: {name} ---\n{content}\n--- End of {name} ---"
                        )
                    except Exception as e:
                        logger.warning("Failed to read session file %s: %s", name, e)
        except Exception as e:
            logger.warning("Could not access session files: %s", e)

    file_context = ""
    if file_parts:
        file_context = (
            "The user has uploaded the following file(s). Read and use their contents to answer:\n\n"
            + "\n\n".join(file_parts)
            + "\n\n"
        )
        logger.info(
            "Injected %d file(s) into prompt (%d chars)",
            len(file_parts),
            len(file_context),
        )
    else:
        logger.info("No file content to inject")

    user_message = file_context + text if file_context else text

    all_tools = cl.user_session.get("all_tools")
    filtered = filter_tools_for_message(message.content, all_tools)

    persona = cl.user_session.get("persona")
    model_name = cl.user_session.get("model")
    checkpointer = cl.user_session.get("checkpointer")

    agent = create_agent(persona, model_name, filtered, checkpointer=checkpointer)

    thread_id = cl.user_session.get("thread_id")
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 12}

    thinking_msg = cl.Message(content="⏳ *Thinking…*")
    await thinking_msg.send()

    try:
        task = asyncio.create_task(run_agent(agent, config, user_message, thinking_msg))
        cl.user_session.set("running_task", task)
        await task

        # Track exchange count and show a rewind button (from 2nd exchange on)
        count = (cl.user_session.get("exchange_count") or 0) + 1
        cl.user_session.set("exchange_count", count)
        if count > 1:
            rewind_action = cl.Action(
                name="rewind",
                payload={"keep": count - 1},
                label=f"⏪ Rewind to message {count - 1}",
                tooltip=f"Roll back — keep first {count - 1} exchange(s), discard this one",
            )
            thinking_msg.actions = [rewind_action]
            await thinking_msg.update()
    except asyncio.CancelledError:
        thinking_msg.content += "\n\n⏹️ *Stopped by user.*"
        await thinking_msg.update()
    except GraphRecursionError:
        thinking_msg.content += (
            "\n\n⚠️ *Agent hit the loop limit (12 steps). Try rephrasing your request.*"
        )
        await thinking_msg.update()
    except Exception as e:
        await cl.Message(content=f"⚠️ Error: {str(e)}").send()
    finally:
        cl.user_session.set("running_task", None)


# ── Rewind action callback ────────────────────────────────────────────


@cl.action_callback("rewind")
async def on_rewind_action(action: cl.Action):
    """Handle click on the ⏪ Rewind button attached to assistant messages."""
    keep = action.payload.get("keep", 1)
    await handle_rewind(f"/rewind {keep}")


# ── Stop handler ──────────────────────────────────────────────────────


@cl.on_stop
async def on_stop():
    """Cancel the running agent task when the user clicks the stop button."""
    task = cl.user_session.get("running_task")
    if task and not task.done():
        task.cancel()
