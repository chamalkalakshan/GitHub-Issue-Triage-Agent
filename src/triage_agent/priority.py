"""Heuristic priority scoring.

The language model proposes a priority, but a few deterministic signals are
worth respecting on top of it (for example, an issue that mentions a security
vulnerability should never be filed as "low"). This module nudges the model's
suggestion using cheap keyword heuristics.
"""

from __future__ import annotations

from .models import Category, Issue, Priority

_ORDER = {
    Priority.LOW: 0,
    Priority.MEDIUM: 1,
    Priority.HIGH: 2,
    Priority.CRITICAL: 3,
}
_BY_RANK = {rank: priority for priority, rank in _ORDER.items()}

_CRITICAL_KEYWORDS = (
    "security",
    "vulnerabilit",
    "data loss",
    "cve",
    "exploit",
    "crash on startup",
    "cannot log in",
)
_HIGH_KEYWORDS = (
    "regression",
    "crash",
    "broken",
    "does not work",
    "500 error",
    "production",
)


def escalate(issue: Issue, proposed: Priority, category: Category) -> Priority:
    """Return the higher of the model's priority and the keyword heuristic."""
    heuristic = _keyword_priority(f"{issue.title}\n{issue.body}".lower())

    # Questions are rarely urgent; cap them at "high" so a curious phrasing
    # does not accidentally page anyone.
    ranked = max(_ORDER[proposed], _ORDER[heuristic])
    if category is Category.QUESTION:
        ranked = min(ranked, _ORDER[Priority.HIGH])
    return _BY_RANK[ranked]


def _keyword_priority(text: str) -> Priority:
    if any(word in text for word in _CRITICAL_KEYWORDS):
        return Priority.CRITICAL
    if any(word in text for word in _HIGH_KEYWORDS):
        return Priority.HIGH
    return Priority.LOW
