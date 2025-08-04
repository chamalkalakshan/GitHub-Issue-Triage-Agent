"""Thin wrapper around PyGithub.

The rest of the codebase talks to GitHub exclusively through this module so
that it is easy to stub out in tests and swap the underlying library later.
"""

from __future__ import annotations

from collections.abc import Iterator

from github import Github
from github.GithubException import GithubException

from .models import Issue


class GitHubClientError(RuntimeError):
    """Raised when a GitHub API call fails."""


class GitHubClient:
    """Fetch issues from and apply labels to a single repository."""

    def __init__(self, token: str, repo: str) -> None:
        if "/" not in repo:
            raise ValueError(f"repo must be in 'owner/name' form, got {repo!r}")
        self._gh = Github(token)
        self._repo_name = repo
        self._repo = None

    @property
    def repo(self):
        if self._repo is None:
            try:
                self._repo = self._gh.get_repo(self._repo_name)
            except GithubException as exc:  # pragma: no cover - network path
                raise GitHubClientError(
                    f"could not open repository {self._repo_name!r}: {exc}"
                ) from exc
        return self._repo

    def open_issues(self, limit: int | None = None) -> Iterator[Issue]:
        """Yield open issues, most recently updated first.

        Pull requests are skipped since GitHub models them as issues too.
        """
        count = 0
        for raw in self.repo.get_issues(state="open", sort="updated"):
            if raw.pull_request is not None:
                continue
            yield _to_issue(raw)
            count += 1
            if limit is not None and count >= limit:
                return

    def get_issue(self, number: int) -> Issue:
        try:
            return _to_issue(self.repo.get_issue(number))
        except GithubException as exc:  # pragma: no cover - network path
            raise GitHubClientError(f"could not fetch issue #{number}: {exc}") from exc

    def apply_labels(self, number: int, labels: list[str]) -> None:
        if not labels:
            return
        try:
            self.repo.get_issue(number).add_to_labels(*labels)
        except GithubException as exc:  # pragma: no cover - network path
            raise GitHubClientError(
                f"could not label issue #{number}: {exc}"
            ) from exc

    def comment(self, number: int, body: str) -> None:
        try:
            self.repo.get_issue(number).create_comment(body)
        except GithubException as exc:  # pragma: no cover - network path
            raise GitHubClientError(
                f"could not comment on issue #{number}: {exc}"
            ) from exc


def _to_issue(raw) -> Issue:
    return Issue(
        number=raw.number,
        title=raw.title or "",
        body=raw.body or "",
        author=getattr(raw.user, "login", "") or "",
        labels=[label.name for label in raw.labels],
    )
