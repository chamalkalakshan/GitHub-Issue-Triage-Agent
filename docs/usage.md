# Usage

## Installation

```bash
pip install -e .
```

## Configuration

Copy `.env.example` to `.env` and fill in:

| Variable            | Required | Description                                        |
| ------------------- | -------- | -------------------------------------------------- |
| `GITHUB_TOKEN`      | yes      | Token with `repo` scope for reading/labelling.     |
| `ANTHROPIC_API_KEY` | yes      | Key for the language model calls.                  |
| `TRIAGE_MODEL`      | no       | Model id (default `claude-haiku-4-5-20251001`).    |
| `TRIAGE_REPO`       | no       | Default `owner/name` repository.                   |
| `TRIAGE_DRY_RUN`    | no       | Set to `true` to never write labels.               |

## Command line

Triage every open issue in a repository:

```bash
triage-agent run --repo octocat/hello-world
```

Preview without writing labels back:

```bash
triage-agent run --repo octocat/hello-world --dry-run
```

Triage a single issue:

```bash
triage-agent issue 42 --repo octocat/hello-world
```

## What it does

For each issue the agent:

1. Asks the model for a category, priority, summary and label suggestions.
2. Escalates the priority if the text mentions security or breakage keywords.
3. Compares the issue against other open issues to flag likely duplicates.
4. Applies the resolved labels (unless `--dry-run` is set).

## Running as a GitHub Action

The included `.github/workflows/triage.yml` triages every newly opened issue.
Add an `ANTHROPIC_API_KEY` repository secret and the built-in `GITHUB_TOKEN`
takes care of the rest.
