"""A tiny on-disk cache for triage results.

Re-running the agent over a backlog should not pay for the same model call
twice when an issue has not changed. Results are keyed by a hash of the issue's
title and body and stored as JSON on disk.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .models import Issue, TriageResult

DEFAULT_CACHE_DIR = ".triage_cache"


class TriageCache:
    """Persist :class:`TriageResult` objects keyed by issue content."""

    def __init__(self, directory: str | Path = DEFAULT_CACHE_DIR) -> None:
        self._dir = Path(directory)

    @staticmethod
    def key_for(issue: Issue) -> str:
        digest = hashlib.sha256()
        digest.update(issue.title.encode("utf-8"))
        digest.update(b"\x00")
        digest.update(issue.body.encode("utf-8"))
        return digest.hexdigest()

    def _path(self, key: str) -> Path:
        return self._dir / f"{key}.json"

    def get(self, issue: Issue) -> TriageResult | None:
        path = self._path(self.key_for(issue))
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return TriageResult.model_validate(data)
        except (json.JSONDecodeError, ValueError, OSError):
            return None

    def set(self, issue: Issue, result: TriageResult) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        path = self._path(self.key_for(issue))
        path.write_text(result.model_dump_json(indent=2), encoding="utf-8")

    def clear(self) -> None:
        if not self._dir.exists():
            return
        for path in self._dir.glob("*.json"):
            path.unlink()
