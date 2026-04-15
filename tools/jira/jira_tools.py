import os
import requests
from langchain_core.tools import tool


def _jira_request(method: str, endpoint: str, **kwargs) -> requests.Response:
    """Make an authenticated request to the Jira Cloud REST API."""
    base_url = os.environ.get("JIRA_URL", "").rstrip("/")
    email = os.environ.get("JIRA_EMAIL", "")
    token = os.environ.get("JIRA_API_TOKEN", "")

    if not all([base_url, email, token]):
        raise ValueError(
            "Missing Jira credentials. Set JIRA_URL, JIRA_EMAIL, and JIRA_API_TOKEN environment variables."
        )

    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    resp = requests.request(
        method,
        f"{base_url}{endpoint}",
        headers=headers,
        auth=(email, token),
        timeout=30,
        **kwargs,
    )
    resp.raise_for_status()
    return resp


def _format_issue(issue: dict) -> str:
    """Format a Jira issue into a readable string."""
    fields = issue.get("fields", {})
    key = issue.get("key", "?")
    summary = fields.get("summary", "No summary")
    status = fields.get("status", {}).get("name", "Unknown")
    issue_type = fields.get("issuetype", {}).get("name", "Unknown")
    priority = fields.get("priority", {}).get("name", "None") if fields.get("priority") else "None"
    assignee = fields.get("assignee", {}).get("displayName", "Unassigned") if fields.get("assignee") else "Unassigned"

    description = fields.get("description")
    desc_text = _extract_adf_text(description) if description else "(no description)"

    labels = ", ".join(fields.get("labels", [])) or "None"
    story_points = fields.get("story_points") or fields.get("customfield_10016") or "—"

    lines = [
        f"## {key}: {summary}",
        f"**Type**: {issue_type} | **Status**: {status} | **Priority**: {priority}",
        f"**Assignee**: {assignee} | **Labels**: {labels} | **Story Points**: {story_points}",
        "",
        "### Description",
        desc_text,
    ]

    # Include acceptance criteria if present in description
    acceptance = fields.get("customfield_10035")  # common Jira field for acceptance criteria
    if acceptance:
        lines.extend(["", "### Acceptance Criteria", _extract_adf_text(acceptance) if isinstance(acceptance, dict) else str(acceptance)])

    return "\n".join(lines)


def _extract_adf_text(node) -> str:
    """Recursively extract plain text from Jira's Atlassian Document Format (ADF)."""
    if isinstance(node, str):
        return node
    if not isinstance(node, dict):
        return str(node)

    text_parts = []
    if node.get("type") == "text":
        return node.get("text", "")

    for child in node.get("content", []):
        text_parts.append(_extract_adf_text(child))

    # Handle list items with bullet points
    if node.get("type") == "listItem":
        return "- " + " ".join(text_parts)
    if node.get("type") in ("bulletList", "orderedList"):
        return "\n".join(text_parts)
    if node.get("type") == "paragraph":
        return " ".join(text_parts) + "\n"
    if node.get("type") == "heading":
        level = node.get("attrs", {}).get("level", 3)
        return "#" * level + " " + " ".join(text_parts) + "\n"

    return " ".join(text_parts)


# ── Read ──────────────────────────────────────────────────────────────


@tool
def jira_get_issue(issue_key: str) -> str:
    """Read a Jira issue by key (e.g. 'PROJ-123'). Returns summary, status, description, acceptance criteria, and metadata."""
    try:
        resp = _jira_request("GET", f"/rest/api/3/issue/{issue_key}")
        return _format_issue(resp.json())
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            return f"**Error**: Issue `{issue_key}` not found."
        return f"**Error**: {e}"
    except Exception as e:
        return f"**Error**: {e}"


# ── Search ────────────────────────────────────────────────────────────


@tool
def jira_search(jql: str, max_results: int = 20) -> str:
    """Search Jira using JQL (Jira Query Language). Examples: 'project = PROJ AND status = "To Do"', 'assignee = currentUser() AND sprint in openSprints()'."""
    try:
        resp = _jira_request(
            "POST",
            "/rest/api/3/search",
            json={
                "jql": jql,
                "maxResults": min(max_results, 50),
                "fields": ["summary", "status", "issuetype", "priority", "assignee", "labels"],
            },
        )
        data = resp.json()
        total = data.get("total", 0)
        issues = data.get("issues", [])

        if not issues:
            return f"No issues found for: `{jql}`"

        lines = [f"**{total} issue(s) found** (showing {len(issues)}):\n"]
        for iss in issues:
            f = iss["fields"]
            status = f.get("status", {}).get("name", "?")
            itype = f.get("issuetype", {}).get("name", "?")
            assignee = f.get("assignee", {}).get("displayName", "Unassigned") if f.get("assignee") else "Unassigned"
            lines.append(f"- **{iss['key']}** [{itype}] {f.get('summary', '')} — *{status}* ({assignee})")

        return "\n".join(lines)
    except Exception as e:
        return f"**Error**: {e}"


# ── Sprint ────────────────────────────────────────────────────────────


@tool
def jira_list_sprint_issues(board_id: str, sprint_state: str = "active") -> str:
    """List issues in a sprint. Provide the board ID (find it in your Jira board URL). sprint_state can be 'active', 'future', or 'closed'."""
    try:
        # First get sprints for the board
        resp = _jira_request("GET", f"/rest/agile/1.0/board/{board_id}/sprint?state={sprint_state}")
        sprints = resp.json().get("values", [])

        if not sprints:
            return f"No {sprint_state} sprints found for board {board_id}."

        all_lines = []
        for sprint in sprints[:3]:  # limit to 3 sprints
            sprint_id = sprint["id"]
            sprint_name = sprint.get("name", f"Sprint {sprint_id}")

            resp2 = _jira_request(
                "GET",
                f"/rest/agile/1.0/sprint/{sprint_id}/issue?maxResults=50&fields=summary,status,assignee,issuetype",
            )
            issues = resp2.json().get("issues", [])

            all_lines.append(f"### {sprint_name} ({len(issues)} issues)")
            for iss in issues:
                f = iss["fields"]
                status = f.get("status", {}).get("name", "?")
                assignee = f.get("assignee", {}).get("displayName", "Unassigned") if f.get("assignee") else "Unassigned"
                all_lines.append(f"- **{iss['key']}** {f.get('summary', '')} — *{status}* ({assignee})")
            all_lines.append("")

        return "\n".join(all_lines)
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            return f"**Error**: Board `{board_id}` not found. Check your board URL for the correct ID."
        return f"**Error**: {e}"
    except Exception as e:
        return f"**Error**: {e}"


# ── Comment ───────────────────────────────────────────────────────────


@tool
def jira_add_comment(issue_key: str, comment: str) -> str:
    """Add a comment to a Jira issue. The comment is posted as the authenticated user."""
    try:
        body = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": comment}],
                    }
                ],
            }
        }
        _jira_request("POST", f"/rest/api/3/issue/{issue_key}/comment", json=body)
        return f"Comment added to **{issue_key}**."
    except Exception as e:
        return f"**Error**: {e}"


# ── Transition (update status) ────────────────────────────────────────


@tool
def jira_transition_issue(issue_key: str, target_status: str) -> str:
    """Move a Jira issue to a new status (e.g. 'In Progress', 'Done', 'Code Review'). Finds the right transition automatically."""
    try:
        # Get available transitions
        resp = _jira_request("GET", f"/rest/api/3/issue/{issue_key}/transitions")
        transitions = resp.json().get("transitions", [])

        # Find matching transition (case-insensitive)
        match = None
        target_lower = target_status.lower()
        for t in transitions:
            if t["name"].lower() == target_lower or t["to"]["name"].lower() == target_lower:
                match = t
                break

        if not match:
            available = ", ".join(f'"{t["to"]["name"]}"' for t in transitions)
            return f"**Error**: Cannot transition `{issue_key}` to \"{target_status}\". Available targets: {available}"

        _jira_request(
            "POST",
            f"/rest/api/3/issue/{issue_key}/transitions",
            json={"transition": {"id": match["id"]}},
        )
        return f"**{issue_key}** moved to **{match['to']['name']}**."
    except Exception as e:
        return f"**Error**: {e}"


# ── Create ────────────────────────────────────────────────────────────


@tool
def jira_create_issue(
    project_key: str,
    summary: str,
    issue_type: str = "Task",
    description: str = "",
    labels: str = "",
) -> str:
    """Create a new Jira issue. project_key: e.g. 'PROJ'. issue_type: 'Task', 'Story', 'Bug', 'Epic'. labels: comma-separated."""
    try:
        fields: dict = {
            "project": {"key": project_key},
            "summary": summary,
            "issuetype": {"name": issue_type},
        }

        if description:
            fields["description"] = {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            }

        if labels:
            fields["labels"] = [l.strip() for l in labels.split(",") if l.strip()]

        resp = _jira_request("POST", "/rest/api/3/issue", json={"fields": fields})
        data = resp.json()
        key = data.get("key", "?")
        base_url = os.environ.get("JIRA_URL", "").rstrip("/")
        return f"Created **{key}**: {summary}\nLink: {base_url}/browse/{key}"
    except Exception as e:
        return f"**Error**: {e}"
