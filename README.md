# GitHub Issue Triage Agent

[![CI](https://github.com/chamalkalakshan/GitHub-Issue-Triage-Agent/actions/workflows/ci.yml/badge.svg)](https://github.com/chamalkalakshan/GitHub-Issue-Triage-Agent/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An automated triage agent that reads incoming GitHub issues and helps maintainers
keep their backlog under control. For every new issue it proposes a **category**,
estimates a **priority**, suggests **labels**, and flags likely **duplicates**,
so issues land in the right place with minimal manual work.

## Features

- **Categorisation**: bug / feature / question / documentation / other.
- **Priority estimation**: combines the model's judgement with deterministic
  keyword heuristics so security and breakage issues are never under-ranked.
- **Label resolution**: canonical category/priority labels plus model
  suggestions, filtered against the labels your repo actually uses.
- **Duplicate detection**: cheap token-overlap similarity flags candidate
  duplicates before any labels are written (it never closes issues for you).
- **Result caching**: unchanged issues are not re-sent to the model.
- **Two ways to run**: a GitHub Action, or a long-lived FastAPI webhook server.

## How it works

```
        ┌─────────────┐     ┌──────────────┐     ┌───────────────┐
issue → │ LLM triage  │ ──▶ │ priority     │ ──▶ │ label         │ ──▶ GitHub
        │ (category,  │     │ escalation   │     │ resolution    │
        │  summary…)  │     │ (heuristics) │     │ + dedup check │
        └─────────────┘     └──────────────┘     └───────────────┘
```

Each stage lives in its own module (`llm_client`, `priority`, `labeler`,
`dedup`, `engine`) and is unit tested in isolation with in-memory fakes.

## Quick start

```bash
pip install -e .
cp .env.example .env          # then fill in GITHUB_TOKEN and ANTHROPIC_API_KEY

# Preview triage for a repo without writing anything back
triage-agent run --repo octocat/hello-world --dry-run --report
```

See [docs/usage.md](docs/usage.md) for the full command and configuration
reference, including the optional `.triage.json` project settings file.

## Development

```bash
pip install -e ".[dev]"
ruff check src tests
mypy src
pytest -q
```

## License

MIT. See [LICENSE](LICENSE).
