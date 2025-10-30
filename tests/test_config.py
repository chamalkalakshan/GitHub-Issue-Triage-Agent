import pytest

from triage_agent.config import Config, ConfigError, DEFAULT_MODEL


def test_from_env_reads_required_values(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "gh-token")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-key")
    monkeypatch.delenv("TRIAGE_MODEL", raising=False)
    monkeypatch.delenv("TRIAGE_REPO", raising=False)

    config = Config.from_env(load_dotenv_file=False)

    assert config.github_token == "gh-token"
    assert config.anthropic_api_key == "sk-key"
    assert config.model == DEFAULT_MODEL
    assert config.repo is None


def test_from_env_uses_overrides(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "gh")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk")
    monkeypatch.setenv("TRIAGE_MODEL", "claude-sonnet-5")
    monkeypatch.setenv("TRIAGE_REPO", "octocat/hello-world")
    monkeypatch.setenv("TRIAGE_DRY_RUN", "true")

    config = Config.from_env(load_dotenv_file=False)

    assert config.model == "claude-sonnet-5"
    assert config.repo == "octocat/hello-world"
    assert config.dry_run is True


def test_missing_values_raise(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    with pytest.raises(ConfigError) as exc:
        Config.from_env(load_dotenv_file=False)

    assert "GITHUB_TOKEN" in str(exc.value)
    assert "ANTHROPIC_API_KEY" in str(exc.value)
