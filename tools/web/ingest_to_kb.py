import os
import re
import trafilatura
from bs4 import BeautifulSoup
from langchain_core.tools import tool
from tools._helpers import _kb_dir, _rebuild_kb_index


@tool
def ingest_to_kb(source: str, topic: str) -> str:
    """Saves a URL or local file to the knowledge base as kb/{topic}.md. Auto-updates the KB index."""
    kb = _kb_dir()
    os.makedirs(kb, exist_ok=True)

    # Sanitize topic to a safe filename
    safe_topic = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    if not safe_topic:
        return "**Error**: Topic name is empty after sanitization."
    target_path = os.path.join(kb, f"{safe_topic}.md")

    # --- Fetch content ---
    if source.startswith("http://") or source.startswith("https://"):
        try:
            downloaded = trafilatura.fetch_url(source)
            if not downloaded:
                return f"**Error**: Could not download `{source}`."
            raw_content = trafilatura.extract(
                downloaded,
                include_links=False,
                include_comments=False,
                include_tables=True,
                output_format="markdown",
            )
            if not raw_content or not raw_content.strip():
                soup = BeautifulSoup(downloaded, "html.parser")
                for tag in soup(["script", "style", "nav", "footer", "header"]):
                    tag.decompose()
                raw_content = soup.get_text(separator="\n", strip=True)
            source_label = source
        except Exception as e:
            return f"**Error** fetching URL: {e}"
    else:
        expanded = os.path.expanduser(source)
        if not os.path.isfile(expanded):
            return f"**Error**: `{source}` is not a file or does not exist."
        try:
            with open(expanded, "r", errors="ignore") as f:
                raw_content = f.read()
            source_label = expanded
        except Exception as e:
            return f"**Error** reading file: {e}"

    if not raw_content.strip():
        return "**Error**: Source returned empty content."

    # --- Truncate if too long (keep under ~500 lines) ---
    content_lines = raw_content.split("\n")
    if len(content_lines) > 500:
        raw_content = "\n".join(content_lines[:500]) + f"\n\n*(truncated — {len(content_lines) - 500} lines omitted)*"

    # --- Write to KB ---
    header = f"# {topic}\n\n> Source: {source_label}\n\n"
    with open(target_path, "w") as f:
        f.write(header + raw_content)

    # --- Auto-update index ---
    entries = _rebuild_kb_index()

    # Return a preview so the LLM can summarize without extra tool calls
    preview = raw_content[:3000]
    if len(raw_content) > 3000:
        preview += "\n\n*(content continues…)*"

    return (
        f"**Saved** `kb/{safe_topic}.md` ({len(raw_content.split(chr(10)))} lines). "
        f"KB index updated ({len(entries)} topics).\n\n"
        f"---\n### Content Preview\n\n{preview}"
    )
