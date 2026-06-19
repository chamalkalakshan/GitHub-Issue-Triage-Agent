"""Data models shared across the triage agent.

These are deliberately independent of the GitHub client so that the triage
logic can be unit tested with plain in-memory objects.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Category(str, Enum):
    """High level bucket an issue falls into."""

    BUG = "bug"
    FEATURE = "feature"
    QUESTION = "question"
    DOCS = "documentation"
    OTHER = "other"


class Priority(str, Enum):
    """Relative urgency of an issue."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Issue(BaseModel):
    """A minimal representation of a GitHub issue."""

    number: int
    title: str
    body: str = ""
    author: str = ""
    labels: list[str] = Field(default_factory=list)

    def as_prompt_text(self) -> str:
        """Render the issue into a compact block for the language model."""
        body = self.body.strip() or "(no description provided)"
        return f"Issue #{self.number}: {self.title}\n\n{body}"

    @classmethod
    def from_github_payload(cls, raw: dict) -> "Issue":
        """Build an issue from a GitHub webhook/API ``issue`` object."""
        return cls(
            number=raw["number"],
            title=raw.get("title") or "",
            body=raw.get("body") or "",
            author=(raw.get("user") or {}).get("login", ""),
            labels=[label["name"] for label in raw.get("labels", [])],
        )


class TriageResult(BaseModel):
    """The agent's proposed triage for a single issue."""

    number: int
    category: Category
    priority: Priority
    suggested_labels: list[str] = Field(default_factory=list)
    duplicate_of: int | None = None
    summary: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)

    def is_confident(self, threshold: float = 0.5) -> bool:
        return self.confidence >= threshold
