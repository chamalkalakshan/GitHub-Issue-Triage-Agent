from triage_agent import priority
from triage_agent.models import Category, Issue, Priority


def _issue(title="", body=""):
    return Issue(number=1, title=title, body=body)


def test_security_keyword_forces_critical():
    result = priority.escalate(
        _issue("Possible security vulnerability in auth"),
        Priority.LOW,
        Category.BUG,
    )
    assert result is Priority.CRITICAL


def test_crash_keyword_escalates_to_high():
    result = priority.escalate(
        _issue("App crash when saving"), Priority.LOW, Category.BUG
    )
    assert result is Priority.HIGH


def test_model_priority_is_respected_when_higher():
    result = priority.escalate(
        _issue("Minor typo"), Priority.CRITICAL, Category.BUG
    )
    assert result is Priority.CRITICAL


def test_questions_are_capped_at_high():
    result = priority.escalate(
        _issue("How do I handle a security token?"),
        Priority.LOW,
        Category.QUESTION,
    )
    assert result is Priority.HIGH
