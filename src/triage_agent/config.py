"""Runtime configuration for the triage agent.

Configuration is read from environment variables (optionally loaded from a
``.env`` file). Keeping it in one place makes the rest of the code easy to test.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

DEFAULT_MODEL = "claude-haiku-4-5-20251001"


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or invalid."""


@dataclass(frozen=True)
class Config:
    """Resolved configuration for a triage run."""

    github_token: str
    anthropic_api_key: str
    model: str = DEFAULT_MODEL
    repo: str | None = None
    dry_run: bool = False
    max_tokens: int = 1024
    labels: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_env(cls, *, load_dotenv_file: bool = True) -> "Config":
        """Build a :class:`Config` from the process environment."""
        if load_dotenv_file:
            load_dotenv()

        github_token = os.getenv("GITHUB_TOKEN", "").strip()
        anthropic_api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()

        missing = [
            name
            for name, value in (
                ("GITHUB_TOKEN", github_token),
                ("ANTHROPIC_API_KEY", anthropic_api_key),
            )
            if not value
        ]
        if missing:
            raise ConfigError(
                "Missing required environment variables: " + ", ".join(missing)
            )

        return cls(
            github_token=github_token,
            anthropic_api_key=anthropic_api_key,
            model=os.getenv("TRIAGE_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL,
            repo=(os.getenv("TRIAGE_REPO", "").strip() or None),
            dry_run=_as_bool(os.getenv("TRIAGE_DRY_RUN")),
        )


def _as_bool(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "on"}
