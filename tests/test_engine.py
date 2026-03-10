from triage_agent.engine import TriageEngine
from triage_agent.models import Category, Issue, Priority, TriageResult


class FakeLLM:
    def __init__(self, result):
        self._result = result
        self.calls = []

    def triage(self, issue, known_labels=None):
        self.calls.append(issue.number)
        return self._result.model_copy(update={"number": issue.number})


class FakeGitHub:
    def __init__(self, issues=None):
        self._issues = issues or []
        self.applied = {}

    def open_issues(self, limit=None):
        return iter(self._issues[:limit] if limit else self._issues)

    def get_issue(self, number):
        return next(i for i in self._issues if i.number == number)

    def apply_labels(self, number, labels):
        self.applied[number] = labels


def _result(**kwargs):
    base = dict(number=0, category=Category.BUG, priority=Priority.LOW, confidence=0.9)
    base.update(kwargs)
    return TriageResult(**base)


def test_triage_issue_applies_labels():
    github = FakeGitHub()
    llm = FakeLLM(_result(suggested_labels=["backend"]))
    engine = TriageEngine(github, llm)

    issue = Issue(number=5, title="App crash on save", body="it crashes")
    outcome = engine.triage_issue(issue)

    # "crash" should escalate priority from low to high.
    assert outcome.result.priority is Priority.HIGH
    assert "bug" in outcome.applied_labels
    assert github.applied[5] == outcome.applied_labels


def test_dry_run_does_not_write():
    github = FakeGitHub()
    llm = FakeLLM(_result())
    engine = TriageEngine(github, llm, dry_run=True)

    engine.triage_issue(Issue(number=1, title="typo", body="small typo"))

    assert github.applied == {}


def test_low_confidence_skips_labelling():
    github = FakeGitHub()
    llm = FakeLLM(_result(confidence=0.2))
    engine = TriageEngine(github, llm, min_confidence=0.5)

    engine.triage_issue(Issue(number=9, title="unclear", body="hmm"))

    assert github.applied == {}


def test_triage_open_issues_flags_duplicates():
    issues = [
        Issue(number=1, title="Avatar upload broken", body="uploading avatar returns 500 error"),
        Issue(number=2, title="Cannot upload avatar", body="avatar upload returns a 500 error"),
    ]
    github = FakeGitHub(issues)
    engine = TriageEngine(github, FakeLLM(_result()), dedup_threshold=0.3)

    outcomes = engine.triage_open_issues()

    assert len(outcomes) == 2
    assert any(o.duplicates for o in outcomes)
