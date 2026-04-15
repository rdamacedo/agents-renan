"""Tests for tools/jira/ — all 6 Jira Cloud tools."""

import json
import os
from unittest.mock import patch, MagicMock

import pytest
import requests

from tools.jira.jira_tools import (
    jira_get_issue,
    jira_search,
    jira_list_sprint_issues,
    jira_add_comment,
    jira_transition_issue,
    jira_create_issue,
    _jira_request,
    _format_issue,
    _extract_adf_text,
)


# ── Fixtures ───────────────────────────────────────────────


@pytest.fixture(autouse=True)
def jira_env(monkeypatch):
    """Set Jira env vars for all tests."""
    monkeypatch.setenv("JIRA_URL", "https://test.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "user@test.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "fake-token")


def _mock_response(json_data, status_code=200):
    resp = MagicMock(spec=requests.Response)
    resp.status_code = status_code
    resp.json.return_value = json_data
    resp.raise_for_status.return_value = None
    return resp


SAMPLE_ISSUE = {
    "key": "PROJ-42",
    "fields": {
        "summary": "Implement login page",
        "status": {"name": "To Do"},
        "issuetype": {"name": "Story"},
        "priority": {"name": "High"},
        "assignee": {"displayName": "Renan"},
        "labels": ["frontend", "auth"],
        "description": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [{"type": "text", "text": "Build the login form with OAuth support."}],
                }
            ],
        },
    },
}


# ── _extract_adf_text ─────────────────────────────────────


class TestExtractAdfText:
    def test_plain_string(self):
        assert _extract_adf_text("hello") == "hello"

    def test_text_node(self):
        assert _extract_adf_text({"type": "text", "text": "world"}) == "world"

    def test_paragraph(self):
        node = {
            "type": "paragraph",
            "content": [{"type": "text", "text": "Hello world"}],
        }
        assert "Hello world" in _extract_adf_text(node)

    def test_nested_doc(self):
        doc = SAMPLE_ISSUE["fields"]["description"]
        result = _extract_adf_text(doc)
        assert "OAuth" in result


# ── _format_issue ──────────────────────────────────────────


class TestFormatIssue:
    def test_formats_all_fields(self):
        result = _format_issue(SAMPLE_ISSUE)
        assert "PROJ-42" in result
        assert "Implement login page" in result
        assert "To Do" in result
        assert "Story" in result
        assert "Renan" in result
        assert "OAuth" in result


# ── jira_get_issue ─────────────────────────────────────────


class TestJiraGetIssue:
    @patch("tools.jira.jira_tools._jira_request")
    def test_reads_issue(self, mock_req):
        mock_req.return_value = _mock_response(SAMPLE_ISSUE)
        result = jira_get_issue.invoke({"issue_key": "PROJ-42"})
        assert "PROJ-42" in result
        assert "Implement login page" in result

    @patch("tools.jira.jira_tools._jira_request")
    def test_not_found(self, mock_req):
        http_err = requests.HTTPError(response=MagicMock(status_code=404))
        mock_req.side_effect = http_err
        result = jira_get_issue.invoke({"issue_key": "PROJ-999"})
        assert "not found" in result.lower() or "Error" in result

    def test_missing_env_vars(self, monkeypatch):
        monkeypatch.delenv("JIRA_API_TOKEN")
        result = jira_get_issue.invoke({"issue_key": "PROJ-1"})
        assert "Error" in result


# ── jira_search ────────────────────────────────────────────


class TestJiraSearch:
    @patch("tools.jira.jira_tools._jira_request")
    def test_search_returns_results(self, mock_req):
        mock_req.return_value = _mock_response(
            {"total": 2, "issues": [SAMPLE_ISSUE, SAMPLE_ISSUE]}
        )
        result = jira_search.invoke({"jql": 'project = PROJ AND status = "To Do"'})
        assert "2 issue(s)" in result
        assert "PROJ-42" in result

    @patch("tools.jira.jira_tools._jira_request")
    def test_search_no_results(self, mock_req):
        mock_req.return_value = _mock_response({"total": 0, "issues": []})
        result = jira_search.invoke({"jql": "project = EMPTY"})
        assert "No issues found" in result


# ── jira_list_sprint_issues ────────────────────────────────


class TestJiraListSprintIssues:
    @patch("tools.jira.jira_tools._jira_request")
    def test_lists_active_sprint(self, mock_req):
        sprint_resp = _mock_response({"values": [{"id": 10, "name": "Sprint 5"}]})
        issues_resp = _mock_response(
            {
                "issues": [
                    {
                        "key": "PROJ-42",
                        "fields": {
                            "summary": "Login page",
                            "status": {"name": "In Progress"},
                            "assignee": {"displayName": "Renan"},
                            "issuetype": {"name": "Story"},
                        },
                    }
                ]
            }
        )
        mock_req.side_effect = [sprint_resp, issues_resp]
        result = jira_list_sprint_issues.invoke({"board_id": "1"})
        assert "Sprint 5" in result
        assert "PROJ-42" in result

    @patch("tools.jira.jira_tools._jira_request")
    def test_no_active_sprints(self, mock_req):
        mock_req.return_value = _mock_response({"values": []})
        result = jira_list_sprint_issues.invoke({"board_id": "1"})
        assert "No active sprints" in result


# ── jira_add_comment ───────────────────────────────────────


class TestJiraAddComment:
    @patch("tools.jira.jira_tools._jira_request")
    def test_adds_comment(self, mock_req):
        mock_req.return_value = _mock_response({})
        result = jira_add_comment.invoke(
            {"issue_key": "PROJ-42", "comment": "Started working on this."}
        )
        assert "Comment added" in result
        assert "PROJ-42" in result


# ── jira_transition_issue ──────────────────────────────────


class TestJiraTransitionIssue:
    @patch("tools.jira.jira_tools._jira_request")
    def test_transitions_issue(self, mock_req):
        transitions_resp = _mock_response(
            {
                "transitions": [
                    {"id": "21", "name": "Start Progress", "to": {"name": "In Progress"}},
                    {"id": "31", "name": "Done", "to": {"name": "Done"}},
                ]
            }
        )
        post_resp = _mock_response({})
        mock_req.side_effect = [transitions_resp, post_resp]

        result = jira_transition_issue.invoke(
            {"issue_key": "PROJ-42", "target_status": "In Progress"}
        )
        assert "In Progress" in result
        assert "PROJ-42" in result

    @patch("tools.jira.jira_tools._jira_request")
    def test_invalid_transition(self, mock_req):
        mock_req.return_value = _mock_response(
            {
                "transitions": [
                    {"id": "21", "name": "Done", "to": {"name": "Done"}},
                ]
            }
        )
        result = jira_transition_issue.invoke(
            {"issue_key": "PROJ-42", "target_status": "Rejected"}
        )
        assert "Error" in result
        assert "Done" in result  # should show available targets


# ── jira_create_issue ──────────────────────────────────────


class TestJiraCreateIssue:
    @patch("tools.jira.jira_tools._jira_request")
    def test_creates_issue(self, mock_req):
        mock_req.return_value = _mock_response({"key": "PROJ-100"})
        result = jira_create_issue.invoke(
            {
                "project_key": "PROJ",
                "summary": "New feature request",
                "issue_type": "Story",
                "description": "Build it",
                "labels": "frontend, urgent",
            }
        )
        assert "PROJ-100" in result
        assert "New feature request" in result

    @patch("tools.jira.jira_tools._jira_request")
    def test_creates_minimal_issue(self, mock_req):
        mock_req.return_value = _mock_response({"key": "PROJ-101"})
        result = jira_create_issue.invoke(
            {"project_key": "PROJ", "summary": "Quick task"}
        )
        assert "PROJ-101" in result
