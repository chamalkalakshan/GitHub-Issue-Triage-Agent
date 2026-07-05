# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project follows
[Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-07-05

### Added
- On-disk triage cache so unchanged issues are not re-sent to the model.
- `.triage.json` project configuration (dedup threshold, confidence gate,
  priority toggle).
- Triage summary report and `--report` CLI flag.
- Dockerfile and `.dockerignore` for containerised runs.
- FastAPI webhook server with GitHub signature verification.
- `mypy` type checking, a `py.typed` marker and a CI type-check step.

### Changed
- LLM client now retries transient rate-limit and 5xx errors with backoff.
- GitHub payload parsing consolidated into `Issue.from_github_payload`.
- Expanded README with features, architecture diagram and badges.

### Fixed
- Canonical category/priority labels are no longer dropped on repositories that
  do not already define them.

## [0.1.0] - 2025-10-19

### Added
- Initial release: environment configuration, GitHub client, Anthropic-backed
  LLM client, triage engine, priority heuristics, label resolution, duplicate
  detection and a Click command line interface.
