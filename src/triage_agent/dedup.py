"""Lightweight duplicate detection.

Before spending a model call we compare a new issue against existing open issues
using a cheap token-overlap (Jaccard) similarity on the title and body. Anything
above a threshold is surfaced as a candidate duplicate for a maintainer to
confirm — we never close issues automatically.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .models import Issue

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    """
    a an the is are was were be been being to of in on for and or but if then
    when with without this that these those it its as at by from i you we they
    error issue bug when trying tried get got not no do does did
    """.split()
)


@dataclass(frozen=True)
class DuplicateMatch:
    """A candidate duplicate and how similar it looks."""

    number: int
    score: float


def _tokens(text: str) -> set[str]:
    return {t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOPWORDS and len(t) > 2}


def similarity(a: Issue, b: Issue) -> float:
    """Jaccard similarity between two issues' title+body token sets."""
    ta = _tokens(f"{a.title} {a.body}")
    tb = _tokens(f"{b.title} {b.body}")
    if not ta or not tb:
        return 0.0
    intersection = len(ta & tb)
    union = len(ta | tb)
    return intersection / union if union else 0.0


def find_duplicates(
    issue: Issue,
    others: list[Issue],
    *,
    threshold: float = 0.6,
    limit: int = 3,
) -> list[DuplicateMatch]:
    """Return the most similar existing issues above ``threshold``."""
    matches = [
        DuplicateMatch(number=other.number, score=round(score, 3))
        for other in others
        if other.number != issue.number
        and (score := similarity(issue, other)) >= threshold
    ]
    matches.sort(key=lambda m: m.score, reverse=True)
    return matches[:limit]
