import os
import difflib
from langchain_core.tools import tool
from tools._helpers import _kb_dir


@tool
def search_knowledge_base(topic: str) -> str:
    """Searches the local knowledge base for docs on a topic. Returns the full content of the matching KB file.
    Use 'list training programs' to see all available M.A.F. training programs."""
    kb_dir = _kb_dir()
    index_path = os.path.join(kb_dir, "KB_INDEX.md")

    if not os.path.isfile(index_path):
        return "**Error**: Knowledge base not found. Expected `kb/KB_INDEX.md`."

    # Build a topic→file map from the index
    topic_map = {}
    with open(index_path, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith("[") and "]:{" in line:
                key = line.split("]")[0][1:]
                filename = line.split(":{")[1].rstrip("}")
                topic_map[key] = filename

    if not topic_map:
        return "**Error**: KB_INDEX.md has no topic entries."

    # Special command: list all training programs
    if topic.lower().strip() in (
        "list training programs",
        "list treinos",
        "listar treinos",
        "list maf",
    ):
        training_keys = [
            k for k in topic_map if "treino" in k or "m-a-f" in k or "substituic" in k
        ]
        if not training_keys:
            return "No training programs found in the knowledge base."
        lines = ["**Available M.A.F. Training Programs:**\n"]
        for k in sorted(training_keys):
            lines.append(f"- `{k}` → {topic_map[k]}")
        return "\n".join(lines)

    # Fuzzy-match the user's topic to the best key
    keys = list(topic_map.keys())
    matches = difflib.get_close_matches(topic.lower(), keys, n=1, cutoff=0.3)

    if not matches:
        for key in keys:
            if topic.lower() in key or key in topic.lower():
                matches = [key]
                break

    if not matches:
        available = ", ".join(keys)
        return f"No matching KB topic for **{topic}**. Available topics: {available}"

    matched_key = matches[0]
    filepath = os.path.join(kb_dir, topic_map[matched_key])

    if not os.path.isfile(filepath):
        return f"**Error**: KB file `{topic_map[matched_key]}` not found on disk."

    with open(filepath, "r") as f:
        content = f.read()

    return f"**KB: {matched_key}** (`{topic_map[matched_key]}`)\n\n{content}"
