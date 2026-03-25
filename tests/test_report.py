from triage_agent.engine import TriageOutcome
from triage_agent.models import Category, Priority, TriageResult
from triage_agent.report import TriageReport


def _outcome(category, priority, labels, duplicates=None):
    result = TriageResult(number=1, category=category, priority=priority)
    return TriageOutcome(result=result, applied_labels=labels, duplicates=duplicates or [])


def test_report_counts_categories_and_priorities():
    outcomes = [
        _outcome(Category.BUG, Priority.HIGH, ["bug", "priority: high"]),
        _outcome(Category.BUG, Priority.LOW, ["bug", "priority: low"]),
        _outcome(Category.FEATURE, Priority.MEDIUM, ["enhancement"], duplicates=[2]),
    ]
    report = TriageReport.from_outcomes(outcomes)

    assert report.total == 3
    assert report.by_category["bug"] == 2
    assert report.by_priority["high"] == 1
    assert report.duplicates_found == 1
    assert report.labels_applied == 5


def test_render_includes_headings():
    report = TriageReport.from_outcomes(
        [_outcome(Category.BUG, Priority.HIGH, ["bug"])]
    )
    text = report.render()
    assert "Triage summary" in text
    assert "bug: 1" in text
