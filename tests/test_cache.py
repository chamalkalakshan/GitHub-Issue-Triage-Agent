from triage_agent.cache import TriageCache
from triage_agent.models import Category, Issue, Priority, TriageResult


def _result(number=1):
    return TriageResult(
        number=number,
        category=Category.BUG,
        priority=Priority.HIGH,
        suggested_labels=["backend"],
        confidence=0.8,
    )


def test_set_and_get_roundtrip(tmp_path):
    cache = TriageCache(tmp_path)
    issue = Issue(number=1, title="Bug", body="something broke")

    assert cache.get(issue) is None
    cache.set(issue, _result())
    loaded = cache.get(issue)

    assert loaded is not None
    assert loaded.category is Category.BUG
    assert loaded.suggested_labels == ["backend"]


def test_key_changes_with_content(tmp_path):
    cache = TriageCache(tmp_path)
    a = Issue(number=1, title="Bug", body="first")
    b = Issue(number=1, title="Bug", body="second")
    assert cache.key_for(a) != cache.key_for(b)


def test_clear_removes_entries(tmp_path):
    cache = TriageCache(tmp_path)
    issue = Issue(number=1, title="Bug", body="broke")
    cache.set(issue, _result())
    cache.clear()
    assert cache.get(issue) is None
