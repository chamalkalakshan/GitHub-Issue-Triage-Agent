"""Prompt templates used when asking the language model to triage an issue.

The prompts are intentionally strict about the output format so the response
can be parsed as JSON without post-processing surprises.
"""

from __future__ import annotations

from .models import Category, Issue, Priority

SYSTEM_PROMPT = """\
You are a meticulous open-source maintainer triaging incoming GitHub issues.
For each issue you decide:
  - category: one of {categories}
  - priority: one of {priorities}
  - suggested_labels: a short list of lowercase labels
  - summary: a one sentence summary of the issue
  - confidence: a number between 0 and 1 for how sure you are

Rules:
  - Prefer "question" over "bug" when the reporter is asking how to do something.
  - Reserve "critical" for data loss, security issues or a fully broken product.
  - Never invent details that are not present in the issue text.
  - Respond with a single JSON object and nothing else.
""".format(
    categories=", ".join(c.value for c in Category),
    priorities=", ".join(p.value for p in Priority),
)


def build_user_prompt(issue: Issue, known_labels: list[str] | None = None) -> str:
    """Assemble the per-issue user message."""
    parts = [issue.as_prompt_text()]
    if known_labels:
        parts.append(
            "\nLabels already used in this repository (prefer these when they fit):\n"
            + ", ".join(sorted(known_labels))
        )
    parts.append(
        "\nReturn JSON with keys: category, priority, suggested_labels, "
        "summary, confidence."
    )
    return "\n".join(parts)
