"""Language-model client used to triage issues.

Wraps the Anthropic SDK and returns parsed :class:`TriageResult` objects. The
JSON parsing is defensive because models occasionally wrap output in prose or
Markdown fences despite instructions.
"""

from __future__ import annotations

import json
import logging
import re
import time

from anthropic import Anthropic, APIStatusError, RateLimitError

from .models import Category, Issue, Priority, TriageResult
from .prompts import SYSTEM_PROMPT, build_user_prompt

log = logging.getLogger(__name__)

_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


class LLMError(RuntimeError):
    """Raised when the model response cannot be turned into a TriageResult."""


class LLMClient:
    """Call the model and parse its response into a structured result."""

    def __init__(
        self,
        api_key: str,
        model: str,
        max_tokens: int = 1024,
        *,
        max_retries: int = 3,
        backoff: float = 1.0,
    ) -> None:
        self._client = Anthropic(api_key=api_key)
        self._model = model
        self._max_tokens = max_tokens
        self._max_retries = max_retries
        self._backoff = backoff

    def triage(self, issue: Issue, known_labels: list[str] | None = None) -> TriageResult:
        message = self._create_with_retry(build_user_prompt(issue, known_labels))
        text = "".join(block.text for block in message.content if block.type == "text")
        return self._parse(issue.number, text)

    def _create_with_retry(self, user_prompt: str):
        """Call the API, retrying transient rate-limit and 5xx errors."""
        last_exc: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                return self._client.messages.create(
                    model=self._model,
                    max_tokens=self._max_tokens,
                    system=SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": user_prompt}],
                )
            except (RateLimitError, APIStatusError) as exc:
                if isinstance(exc, APIStatusError) and exc.status_code < 500 and not isinstance(
                    exc, RateLimitError
                ):
                    raise LLMError(f"model request failed: {exc}") from exc
                last_exc = exc
                if attempt == self._max_retries:
                    break
                delay = self._backoff * (2 ** (attempt - 1))
                log.warning(
                    "transient model error (attempt %s/%s), retrying in %.1fs: %s",
                    attempt,
                    self._max_retries,
                    delay,
                    exc,
                )
                time.sleep(delay)
        raise LLMError(
            f"model request failed after {self._max_retries} attempts: {last_exc}"
        ) from last_exc

    @staticmethod
    def _parse(number: int, text: str) -> TriageResult:
        payload = _extract_json(text)
        try:
            data = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise LLMError(f"model did not return valid JSON: {exc}") from exc

        return TriageResult(
            number=number,
            category=_coerce_category(data.get("category")),
            priority=_coerce_priority(data.get("priority")),
            suggested_labels=[str(x) for x in data.get("suggested_labels", [])],
            summary=str(data.get("summary", "")).strip(),
            confidence=_clamp(data.get("confidence", 0.0)),
        )


def _extract_json(text: str) -> str:
    text = text.strip()
    match = _FENCE_RE.search(text)
    if match:
        return match.group(1).strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


def _coerce_category(value: object) -> Category:
    try:
        return Category(str(value).lower())
    except ValueError:
        return Category.OTHER


def _coerce_priority(value: object) -> Priority:
    try:
        return Priority(str(value).lower())
    except ValueError:
        return Priority.MEDIUM


def _clamp(value: object) -> float:
    try:
        return max(0.0, min(1.0, float(value)))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0.0
