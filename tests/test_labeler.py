from triage_agent.labeler import normalise, resolve_labels
from triage_agent.models import Category, Priority, TriageResult


def _result(**kwargs):
    base = dict(
        number=1,
        category=Category.BUG,
        priority=Priority.HIGH,
        suggested_labels=[],
    )
    base.update(kwargs)
    return TriageResult(**base)


def test_normalise_collapses_whitespace_and_case():
    assert normalise("  Priority:   HIGH ") == "priority: high"


def test_resolve_adds_category_and_priority_labels():
    labels = resolve_labels(_result())
    assert "bug" in labels
    assert "priority: high" in labels


def test_resolve_deduplicates():
    labels = resolve_labels(_result(suggested_labels=["bug", "Bug", "backend"]))
    assert labels.count("bug") == 1
    assert "backend" in labels


def test_known_labels_filter_out_unknown():
    labels = resolve_labels(
        _result(suggested_labels=["backend", "made-up"]),
        known_labels=["bug", "priority: high", "backend"],
    )
    assert "backend" in labels
    assert "made-up" not in labels


def test_canonical_labels_survive_known_filter():
    # Even when the repo has no matching labels yet, the canonical category and
    # priority labels must still be applied.
    labels = resolve_labels(
        _result(suggested_labels=["made-up"]),
        known_labels=["something-else"],
    )
    assert "bug" in labels
    assert "priority: high" in labels
    assert "made-up" not in labels


def test_priority_can_be_excluded():
    labels = resolve_labels(_result(), include_priority=False)
    assert not any(label.startswith("priority") for label in labels)
