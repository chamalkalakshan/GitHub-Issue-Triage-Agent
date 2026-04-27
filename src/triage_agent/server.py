"""A small webhook server that triages issues as they are opened.

This is an alternative to the GitHub Action for people who would rather run a
long-lived service. It verifies the webhook signature, then triages the issue
described in the payload.

Run with::

    uvicorn triage_agent.server:create_app --factory
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os

from fastapi import FastAPI, Header, HTTPException, Request

from .config import Config
from .engine import TriageEngine
from .github_client import GitHubClient
from .llm_client import LLMClient
from .models import Issue

log = logging.getLogger(__name__)


def verify_signature(secret: str, body: bytes, signature: str | None) -> bool:
    """Verify a GitHub ``X-Hub-Signature-256`` header."""
    if not signature or not signature.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def create_app() -> FastAPI:
    app = FastAPI(title="GitHub Issue Triage Agent")
    config = Config.from_env()
    secret = os.getenv("GITHUB_WEBHOOK_SECRET", "")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/webhook")
    async def webhook(
        request: Request,
        x_hub_signature_256: str | None = Header(default=None),
        x_github_event: str | None = Header(default=None),
    ) -> dict[str, object]:
        body = await request.body()
        if secret and not verify_signature(secret, body, x_hub_signature_256):
            raise HTTPException(status_code=401, detail="invalid signature")

        if x_github_event != "issues":
            return {"skipped": True, "reason": f"event {x_github_event!r} ignored"}

        payload = await request.json()
        if payload.get("action") not in {"opened", "reopened"}:
            return {"skipped": True, "reason": f"action {payload.get('action')!r}"}

        repo = payload["repository"]["full_name"]
        raw = payload["issue"]
        issue = Issue(
            number=raw["number"],
            title=raw.get("title", ""),
            body=raw.get("body") or "",
            author=raw.get("user", {}).get("login", ""),
            labels=[label["name"] for label in raw.get("labels", [])],
        )

        github = GitHubClient(config.github_token, repo)
        llm = LLMClient(config.anthropic_api_key, config.model, config.max_tokens)
        engine = TriageEngine(github, llm, dry_run=config.dry_run)
        outcome = engine.triage_issue(issue)

        return {
            "number": issue.number,
            "category": outcome.result.category.value,
            "priority": outcome.result.priority.value,
            "labels": outcome.applied_labels,
        }

    return app
