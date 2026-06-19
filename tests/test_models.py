from triage_agent.models import Category, Issue, Priority, TriageResult


def test_issue_prompt_text_includes_number_and_title():
    issue = Issue(number=7, title="Login fails", body="Steps: ...")
    text = issue.as_prompt_text()
    assert "Issue #7: Login fails" in text
    assert "Steps: ..." in text


def test_issue_prompt_text_handles_empty_body():
    issue = Issue(number=1, title="No body")
    assert "(no description provided)" in issue.as_prompt_text()


def test_from_github_payload_parses_fields():
    issue = Issue.from_github_payload(
        {
            "number": 12,
            "title": "Broken build",
            "body": "it fails",
            "user": {"login": "octocat"},
            "labels": [{"name": "bug"}, {"name": "ci"}],
        }
    )
    assert issue.number == 12
    assert issue.author == "octocat"
    assert issue.labels == ["bug", "ci"]


def test_from_github_payload_handles_missing_fields():
    issue = Issue.from_github_payload({"number": 3, "title": "t", "body": None})
    assert issue.body == ""
    assert issue.author == ""
    assert issue.labels == []


def test_triage_result_confidence_threshold():
    result = TriageResult(
        number=1,
        category=Category.BUG,
        priority=Priority.HIGH,
        confidence=0.7,
    )
    assert result.is_confident()
    assert not result.is_confident(threshold=0.8)
