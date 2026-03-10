"""The triage engine ties the pieces together.

Given a configured GitHub client and LLM client it fetches issues, asks the
model for a triage, applies the priority heuristics, detects duplicates and
(unless running in dry-run mode) writes labels back to GitHub.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from . import dedup, priority
from .cache import TriageCache
from .github_client import GitHubClient
from .labeler import resolve_labels
from .llm_client import LLMClient
from .models import Issue, TriageResult

log = logging.getLogger(__name__)


@dataclass
class TriageOutcome:
    """Everything the engine produced for one issue."""

    result: TriageResult
    applied_labels: list[str]
    duplicates: list[int]


class TriageEngine:
    """Coordinate the triage of one or many issues."""

    def __init__(
        self,
        github: GitHubClient,
        llm: LLMClient,
        *,
        dry_run: bool = False,
        dedup_threshold: float = 0.6,
        cache: TriageCache | None = None,
        min_confidence: float = 0.0,
        include_priority: bool = True,
    ) -> None:
        self._github = github
        self._llm = llm
        self._dry_run = dry_run
        self._dedup_threshold = dedup_threshold
        self._cache = cache
        self._min_confidence = min_confidence
        self._include_priority = include_priority

    def triage_issue(
        self,
        issue: Issue,
        *,
        known_labels: list[str] | None = None,
        others: list[Issue] | None = None,
    ) -> TriageOutcome:
        """Triage a single issue and optionally apply the result."""
        result = self._cache.get(issue) if self._cache else None
        if result is None:
            result = self._llm.triage(issue, known_labels=known_labels)
            if self._cache:
                self._cache.set(issue, result)
        result.priority = priority.escalate(issue, result.priority, result.category)

        duplicates: list[int] = []
        if others:
            matches = dedup.find_duplicates(
                issue, others, threshold=self._dedup_threshold
            )
            duplicates = [m.number for m in matches]
            if matches:
                result.duplicate_of = matches[0].number

        labels = resolve_labels(
            result, known_labels, include_priority=self._include_priority
        )

        if self._dry_run:
            log.info("[dry-run] issue #%s -> %s", issue.number, labels)
        elif not result.is_confident(self._min_confidence):
            log.info(
                "issue #%s below confidence %.2f (%.2f), not applying labels",
                issue.number,
                self._min_confidence,
                result.confidence,
            )
        else:
            self._github.apply_labels(issue.number, labels)
            log.info("issue #%s labelled %s", issue.number, labels)

        return TriageOutcome(result=result, applied_labels=labels, duplicates=duplicates)

    def triage_open_issues(self, limit: int | None = None) -> list[TriageOutcome]:
        """Fetch and triage all open issues in the repository."""
        issues = list(self._github.open_issues(limit=limit))
        known_labels = _collect_labels(issues)
        outcomes = []
        for issue in issues:
            outcomes.append(
                self.triage_issue(issue, known_labels=known_labels, others=issues)
            )
        return outcomes


def _collect_labels(issues: list[Issue]) -> list[str]:
    seen: set[str] = set()
    for issue in issues:
        seen.update(issue.labels)
    return sorted(seen)
