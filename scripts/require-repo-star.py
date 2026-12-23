#!/usr/bin/env python3
"""Publish the repository-star merge gate on open pull request head commits.

The workflow using this script employs ``pull_request_target`` and checks out only
the default branch.  The script reads pull-request metadata and public star state
through the GitHub API; it never checks out or executes pull-request code.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
from urllib.parse import quote, urlencode

try:
    from github_rest import (
        GitHubApiError,
        github_api,
        list_open_pull_requests,
        paginate_list,
        parse_pull_request,
        repository_path,
        require_repository,
        valid_login,
    )
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from github_rest import (
        GitHubApiError,
        github_api,
        list_open_pull_requests,
        paginate_list,
        parse_pull_request,
        repository_path,
        require_repository,
        valid_login,
    )

STATUS_CONTEXT = "Repository Star Requirement"
MAX_STAR_PAGES = 100


def star_check_result(starred: bool, *, bot_exempt: bool = False) -> tuple[str, str]:
    if bot_exempt:
        return "success", "Automation account exempt from repository star requirement"
    if starred:
        return "success", "Pull request author stars this repository"
    return "failure", "Author star is not visible to GitHub's API"


def repository_stargazers(repository: str, token: str) -> frozenset[str]:
    """Return visible repository stargazer logins, bounded to 10,000 entries."""

    stargazers: set[str] = set()
    for item in paginate_list(repository_path(repository, "/stargazers"), token, max_pages=MAX_STAR_PAGES):
        user = item.get("user") if isinstance(item, dict) and isinstance(item.get("user"), dict) else item
        login = user.get("login") if isinstance(user, dict) else None
        if isinstance(login, str) and valid_login(login):
            stargazers.add(login.lower())
    return frozenset(stargazers)


def user_starred_repository(repository: str, author_login: str, token: str) -> bool:
    """Check the author's public starred-repository list as a fallback."""

    target = repository.lower()
    path = f"/users/{quote(author_login, safe='')}/starred?{urlencode({'sort': 'created', 'direction': 'desc'})}"
    for item in paginate_list(path, token, max_pages=MAX_STAR_PAGES):
        full_name = item.get("full_name") if isinstance(item, dict) else None
        if isinstance(full_name, str) and full_name.lower() == target:
            return True
    return False


class StarResolver:
    """Resolve author star state lazily once per run."""

    def __init__(self, repository: str, token: str):
        self.repository = repository
        self.token = token
        self._stargazers: frozenset[str] | None = None
        self._repository_listing_failed = False
        self._user_cache: dict[str, bool] = {}

    def author_starred(self, author_login: str) -> bool:
        normalized = author_login.lower()
        if not self._repository_listing_failed:
            try:
                if self._stargazers is None:
                    self._stargazers = repository_stargazers(self.repository, self.token)
                    print(f"Loaded {len(self._stargazers)} visible repository stargazer entries")
                return normalized in self._stargazers
            except GitHubApiError as error:
                print(f"Repository stargazer list unavailable; trying public per-user starred lists: {error}")
                self._repository_listing_failed = True

        if normalized not in self._user_cache:
            self._user_cache[normalized] = user_starred_repository(self.repository, author_login, self.token)
        return self._user_cache[normalized]


def current_status(repository: str, head_sha: str, token: str) -> str | None:
    query = urlencode({"per_page": 100})
    payload = github_api(repository_path(repository, f"/commits/{quote(head_sha, safe='')}/statuses?{query}"), token)
    if not isinstance(payload, list):
        raise RuntimeError("GitHub returned invalid commit statuses")
    for item in payload:
        if isinstance(item, dict) and item.get("context") == STATUS_CONTEXT:
            state = item.get("state")
            if isinstance(state, str):
                return state
    return None


def pull_request_still_current(repository: str, number: int, head_sha: str, token: str) -> bool:
    current = parse_pull_request(github_api(repository_path(repository, f"/pulls/{number}"), token))
    if current is None:
        print(f"Skipped PR #{number}: closed before the star gate was published")
        return False
    if current.head_sha != head_sha:
        print(f"Skipped PR #{number}: head changed before the star gate was published")
        return False
    return True


def publish_star_check(repository: str, pull, starred: bool, run_url: str, token: str, *, dry_run: bool = False) -> str:
    bot_exempt = pull.is_automation_author()
    state, description = star_check_result(starred, bot_exempt=bot_exempt)
    if current_status(repository, pull.head_sha, token) == state:
        print(f"Unchanged {STATUS_CONTEXT} for PR #{pull.number}: {state}")
        return state
    if dry_run:
        print(f"Dry run: would publish {STATUS_CONTEXT} for PR #{pull.number}: {state}")
        return state
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Use --dry-run locally or dispatch the trusted workflow to publish")
    if not pull_request_still_current(repository, pull.number, pull.head_sha, token):
        return state
    github_api(
        repository_path(repository, f"/statuses/{quote(pull.head_sha, safe='')}"),
        token,
        method="POST",
        payload={
            "state": state,
            "target_url": run_url,
            "description": description,
            "context": STATUS_CONTEXT,
        },
    )
    print(f"Published {STATUS_CONTEXT} for PR #{pull.number}: {state}")
    return state


def positive_int(value: str) -> int:
    try:
        number = int(value, 10)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def login_argument(value: str) -> str:
    if not valid_login(value):
        raise argparse.ArgumentTypeError("must be a valid GitHub login")
    return value


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--pr-number", type=positive_int)
    parser.add_argument("--author", type=login_argument)
    parser.add_argument("--run-url", default=os.environ.get("STAR_GATE_RUN_URL", ""))
    parser.add_argument("--dry-run", action="store_true", help="evaluate without writing statuses")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        repository = require_repository(args.repository.strip())
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    token = os.environ.get("GITHUB_TOKEN", "").strip() or os.environ.get("GH_TOKEN", "").strip()
    if not token:
        print("ERROR: GITHUB_TOKEN or GH_TOKEN is required", file=sys.stderr)
        return 1
    if not args.run_url.startswith("https://github.com/") or "/actions/runs/" not in args.run_url:
        print("ERROR: --run-url or STAR_GATE_RUN_URL must be a github.com workflow-run URL", file=sys.stderr)
        return 1

    try:
        pulls = list_open_pull_requests(repository, token, args.pr_number)
        if args.author:
            wanted = args.author.lower()
            pulls = [pull for pull in pulls if pull.author_login.lower() == wanted]
        if not pulls:
            print("No matching open pull requests found.")
            return 0
    except (GitHubApiError, RuntimeError) as error:
        print(f"ERROR: could not resolve pull requests: {error}", file=sys.stderr)
        return 1

    resolver = StarResolver(repository, token)
    errors = 0
    for pull in pulls:
        try:
            starred = pull.is_automation_author() or resolver.author_starred(pull.author_login)
            publish_star_check(repository, pull, starred, args.run_url, token, dry_run=args.dry_run)
        except (GitHubApiError, RuntimeError) as error:
            errors += 1
            print(f"ERROR: could not update PR #{pull.number}: {error}", file=sys.stderr)
    if errors:
        print(f"ERROR: repository star gate failed for {errors} pull request(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
