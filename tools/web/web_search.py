from ddgs import DDGS
from langchain_core.tools import tool


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Searches the web using DuckDuckGo (no API key needed). Returns top results with title, URL, and snippet. Use this to find documentation, answers, or current information."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return f"No results found for `{query}`."

        parts = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "")
            url = r.get("href", "")
            snippet = r.get("body", "")
            parts.append(f"**{i}. [{title}]({url})**\n{snippet}")

        return "\n\n".join(parts)
    except Exception as e:
        return f"**Error** searching the web: {e}"
