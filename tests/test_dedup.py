from triage_agent import dedup
from triage_agent.models import Issue


def test_identical_issues_are_highly_similar():
    a = Issue(number=1, title="Export to CSV fails", body="clicking export throws an error")
    b = Issue(number=2, title="Export to CSV fails", body="clicking export throws an error")
    assert dedup.similarity(a, b) > 0.9


def test_unrelated_issues_are_dissimilar():
    a = Issue(number=1, title="Export to CSV fails", body="export button broken")
    b = Issue(number=2, title="Add dark mode", body="please support a dark theme")
    assert dedup.similarity(a, b) < 0.2


def test_find_duplicates_returns_matches_above_threshold():
    issue = Issue(number=1, title="Cannot upload avatar", body="avatar upload returns 500")
    others = [
        Issue(number=2, title="Avatar upload broken", body="uploading avatar returns 500 error"),
        Issue(number=3, title="Dark mode request", body="add a dark theme please"),
    ]
    matches = dedup.find_duplicates(issue, others, threshold=0.2)
    assert matches
    assert matches[0].number == 2


def test_find_duplicates_skips_self():
    issue = Issue(number=1, title="same", body="same body text here")
    matches = dedup.find_duplicates(issue, [issue], threshold=0.1)
    assert matches == []
