"""Optional per-repository triage settings.

A repository can drop a ``.triage.json`` file at its root to tune the agent
without changing code, for example::

    {
      "dedup_threshold": 0.7,
      "min_confidence": 0.4,
      "include_priority": true
    }

All fields are optional and fall back to sensible defaults.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

PROJECT_CONFIG_NAME = ".triage.json"


@dataclass(frozen=True)
class ProjectConfig:
    """Repository-level knobs for a triage run."""

    dedup_threshold: float = 0.6
    min_confidence: float = 0.0
    include_priority: bool = True

    @classmethod
    def load(cls, root: str | Path = ".") -> "ProjectConfig":
        """Load ``.triage.json`` from ``root`` if present, else return defaults."""
        path = Path(root) / PROJECT_CONFIG_NAME
        if not path.exists():
            return cls()
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            dedup_threshold=float(data.get("dedup_threshold", cls.dedup_threshold)),
            min_confidence=float(data.get("min_confidence", cls.min_confidence)),
            include_priority=bool(data.get("include_priority", cls.include_priority)),
        )
