import hashlib
import hmac

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from triage_agent.server import create_app, verify_signature  # noqa: E402


def _sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def test_verify_signature_accepts_valid():
    body = b'{"hello": "world"}'
    assert verify_signature("s3cr3t", body, _sign("s3cr3t", body))


def test_verify_signature_rejects_tampered():
    body = b'{"hello": "world"}'
    assert not verify_signature("s3cr3t", body, _sign("wrong", body))


def test_verify_signature_rejects_missing():
    assert not verify_signature("s3cr3t", b"{}", None)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "gh")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk")
    monkeypatch.delenv("GITHUB_WEBHOOK_SECRET", raising=False)
    return TestClient(create_app())


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_non_issue_events_are_skipped(client):
    response = client.post(
        "/webhook",
        content=b"{}",
        headers={"X-GitHub-Event": "push"},
    )
    assert response.status_code == 200
    assert response.json()["skipped"] is True
