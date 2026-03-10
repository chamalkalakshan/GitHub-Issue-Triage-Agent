import json

from triage_agent.project_config import ProjectConfig


def test_defaults_when_missing(tmp_path):
    config = ProjectConfig.load(tmp_path)
    assert config.dedup_threshold == 0.6
    assert config.min_confidence == 0.0
    assert config.include_priority is True


def test_loads_overrides(tmp_path):
    (tmp_path / ".triage.json").write_text(
        json.dumps({"dedup_threshold": 0.8, "min_confidence": 0.5, "include_priority": False}),
        encoding="utf-8",
    )
    config = ProjectConfig.load(tmp_path)
    assert config.dedup_threshold == 0.8
    assert config.min_confidence == 0.5
    assert config.include_priority is False
