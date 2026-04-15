import os
import re


def _kb_dir():
    """Return the absolute path to the kb/ directory (sibling of tools/)."""
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kb")


def _rebuild_kb_index():
    """Scan kb/*.md and regenerate KB_INDEX.md with the 3-layer format."""
    kb = _kb_dir()
    os.makedirs(kb, exist_ok=True)

    entries = {}  # topic_key -> filename
    for fname in sorted(os.listdir(kb)):
        if fname == "KB_INDEX.md" or not fname.endswith(".md"):
            continue
        fpath = os.path.join(kb, fname)
        # Derive topic key from first heading or filename
        topic_key = fname.replace(".md", "").replace("_", "-")
        with open(fpath, "r", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line.startswith("# "):
                    # Use heading words as key (lowercase, hyphenated)
                    topic_key = line.lstrip("# ").strip().lower()
                    topic_key = re.sub(r"[^a-z0-9]+", "-", topic_key).strip("-")
                    break
        entries[topic_key] = fname

    # Build index content
    lines = [
        "# Knowledge Base Index",
        "",
        "> **Always read the relevant KB file before answering.** Do NOT rely on general knowledge alone.",
        "> Use `search_knowledge_base` tool to retrieve topic files.",
        "",
        "## KB Index",
        "",
        f"Root: `./kb`",
        "",
        "```",
    ]
    for key, fname in entries.items():
        lines.append(f"[{key}]:{{{fname}}}")
    lines.append("```")

    # Extract critical rules from existing index if present
    index_path = os.path.join(kb, "KB_INDEX.md")
    existing_rules = ""
    if os.path.isfile(index_path):
        with open(index_path, "r") as f:
            content = f.read()
        # Preserve everything after "## Critical Rules"
        marker = "## Critical Rules"
        if marker in content:
            existing_rules = "\n" + content[content.index(marker):]

    if existing_rules:
        lines.append(existing_rules)

    with open(index_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    return entries
