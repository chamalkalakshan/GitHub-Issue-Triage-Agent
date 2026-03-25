"""Summarise a batch of triage outcomes into a short report.

Useful for logging at the end of a run or for posting a digest comment.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

from .engine import TriageOutcome
from .models import Category, Priority


@dataclass
class TriageReport:
    """Aggregate statistics for a triage run."""

    total: int = 0
    by_category: Counter[str] = field(default_factory=Counter)
    by_priority: Counter[str] = field(default_factory=Counter)
    duplicates_found: int = 0
    labels_applied: int = 0

    @classmethod
    def from_outcomes(cls, outcomes: Iterable[TriageOutcome]) -> "TriageReport":
        report = cls()
        for outcome in outcomes:
            report.total += 1
            report.by_category[outcome.result.category.value] += 1
            report.by_priority[outcome.result.priority.value] += 1
            if outcome.duplicates:
                report.duplicates_found += 1
            report.labels_applied += len(outcome.applied_labels)
        return report

    def render(self) -> str:
        """Render the report as a compact Markdown summary."""
        lines = [f"### Triage summary ({self.total} issue(s))", ""]

        lines.append("**By category**")
        for category in Category:
            count = self.by_category.get(category.value, 0)
            if count:
                lines.append(f"- {category.value}: {count}")

        lines.append("")
        lines.append("**By priority**")
        for prio in Priority:
            count = self.by_priority.get(prio.value, 0)
            if count:
                lines.append(f"- {prio.value}: {count}")

        lines.append("")
        lines.append(f"Possible duplicates flagged: {self.duplicates_found}")
        lines.append(f"Labels applied: {self.labels_applied}")
        return "\n".join(lines)
