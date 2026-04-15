import trafilatura
from langchain_core.tools import tool


@tool
def fetch_url(url: str) -> str:
    """Fetches a URL and returns clean readable text. Does NOT save to KB — use ingest_to_kb for that."""
    if not url.startswith("http://") and not url.startswith("https://"):
        return f"**Error**: `{url}` is not a valid URL."
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return f"**Error**: Could not download `{url}`."
        content = trafilatura.extract(
            downloaded,
            include_links=False,
            include_comments=False,
            include_tables=True,
            output_format="markdown",
        )
        if not content or not content.strip():
            return f"**Error**: No readable content extracted from `{url}`."
        # Cap at a reasonable size for the model
        if len(content) > 6000:
            content = content[:6000] + "\n\n*(article truncated for length)*"
        return content
    except Exception as e:
        return f"**Error** fetching URL: {e}"
