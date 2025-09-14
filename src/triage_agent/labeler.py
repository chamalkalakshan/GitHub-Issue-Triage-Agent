"""Turn a triage result into a concrete, de-duplicated set of labels.

The model's suggested labels are normalised and merged with derived labels for
the category and priority. Only labels that already exist in the repository are
kept when a known-label set is supplied, so we never create noisy new labels.
"""

from __future__ import annotations

from .models import Category, Priority, TriageResult

_CATEGORY_LABELS = {
    Category.BUG: "bug",
    Category.FEATURE: "enhancement",
    Category.QUESTION: "question",
    Category.DOCS: "documentation",
    Category.OTHER: None,
}
_PRIORITY_LABELS = {
    Priority.CRITICAL: "priority: critical",
    Priority.HIGH: "priority: high",
    Priority.MEDIUM: "priority: medium",
    Priority.LOW: "priority: low",
}


def normalise(label: str) -> str:
    """Lowercase and collapse whitespace so labels compare cleanly."""
    return " ".join(label.strip().lower().split())


def resolve_labels(
    result: TriageResult,
    known_labels: list[str] | None = None,
    *,
    include_priority: bool = True,
) -> list[str]:
    """Produce the final ordered, de-duplicated list of labels to apply."""
    candidates: list[str] = []

    category_label = _CATEGORY_LABELS.get(result.category)
    if category_label:
        candidates.append(category_label)

    if include_priority:
        candidates.append(_PRIORITY_LABELS[result.priority])

    candidates.extend(result.suggested_labels)

    known = {normalise(x) for x in known_labels} if known_labels else None

    seen: set[str] = set()
    resolved: list[str] = []
    for raw in candidates:
        label = normalise(raw)
        if not label or label in seen:
            continue
        if known is not None and label not in known:
            continue
        seen.add(label)
        resolved.append(label)
    return resolved
