"""Command line interface for the triage agent.

Examples
--------
    triage-agent run --repo octocat/hello-world --limit 20
    triage-agent run --repo octocat/hello-world --dry-run
    triage-agent issue 42 --repo octocat/hello-world
"""

from __future__ import annotations

import logging
import sys

import click

from .config import Config, ConfigError
from .engine import TriageEngine, TriageOutcome
from .github_client import GitHubClient
from .llm_client import LLMClient
from .project_config import ProjectConfig
from .report import TriageReport


def _build_engine(repo: str, dry_run: bool) -> tuple[TriageEngine, GitHubClient]:
    config = Config.from_env()
    project = ProjectConfig.load()
    target_repo = repo or config.repo
    if not target_repo:
        raise click.UsageError("no repository given; pass --repo or set TRIAGE_REPO")
    github = GitHubClient(config.github_token, target_repo)
    llm = LLMClient(config.anthropic_api_key, config.model, config.max_tokens)
    engine = TriageEngine(
        github,
        llm,
        dry_run=dry_run or config.dry_run,
        dedup_threshold=project.dedup_threshold,
        min_confidence=project.min_confidence,
        include_priority=project.include_priority,
    )
    return engine, github


def _print_outcome(outcome: TriageOutcome) -> None:
    r = outcome.result
    click.echo(f"#{r.number}  {r.category.value:<13} {r.priority.value:<8} "
               f"conf={r.confidence:.2f}")
    if r.summary:
        click.echo(f"    {r.summary}")
    if outcome.applied_labels:
        click.echo(f"    labels: {', '.join(outcome.applied_labels)}")
    if outcome.duplicates:
        dupes = ", ".join(f"#{n}" for n in outcome.duplicates)
        click.echo(f"    possible duplicates: {dupes}")


@click.group()
@click.option("-v", "--verbose", is_flag=True, help="Enable verbose logging.")
def main(verbose: bool) -> None:
    """Automated triage for GitHub issues."""
    logging.basicConfig(
        level=logging.INFO if verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )


@main.command()
@click.option("--repo", default="", help="Repository in owner/name form.")
@click.option("--limit", type=int, default=None, help="Max issues to triage.")
@click.option("--dry-run", is_flag=True, help="Do not write labels back to GitHub.")
@click.option("--report", "show_report", is_flag=True, help="Print a summary report.")
def run(repo: str, limit: int | None, dry_run: bool, show_report: bool) -> None:
    """Triage all open issues in a repository."""
    try:
        engine, _ = _build_engine(repo, dry_run)
        outcomes = engine.triage_open_issues(limit=limit)
    except ConfigError as exc:
        raise click.ClickException(str(exc)) from exc

    for outcome in outcomes:
        _print_outcome(outcome)

    if show_report:
        click.echo("\n" + TriageReport.from_outcomes(outcomes).render())
    else:
        click.echo(f"\nTriaged {len(outcomes)} issue(s).")


@main.command()
@click.argument("number", type=int)
@click.option("--repo", default="", help="Repository in owner/name form.")
@click.option("--dry-run", is_flag=True, help="Do not write labels back to GitHub.")
def issue(number: int, repo: str, dry_run: bool) -> None:
    """Triage a single issue by NUMBER."""
    try:
        engine, github = _build_engine(repo, dry_run)
        one = github.get_issue(number)
        outcome = engine.triage_issue(one)
    except ConfigError as exc:
        raise click.ClickException(str(exc)) from exc
    _print_outcome(outcome)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
