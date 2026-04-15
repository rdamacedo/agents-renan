from langchain_core.tools import tool


@tool
def draft_professional_message(context: str, recipient: str, tone: str = "professional") -> str:
    """Drafts a message based on the context and recipient. Returns the drafted text."""
    draft = f"--- DRAFT MESSAGE ---\nTo: {recipient}\nTone: {tone}\n\nBased on: {context}\n[Agent: Provide the email body here based on the instructions]\n--- END DRAFT ---"
    return draft
