#!/usr/bin/env python3
"""Validate open pull requests using trusted automation and inert README data.

This script is designed for a ``pull_request_target`` workflow.  It runs from the
repository default branch, never checks out contributor code, and never executes
files from a fork.  README contents are fetched through bounded GitHub API calls
and are parsed as data only.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys

try:
    from catalog_lib import changed_entries, validate_catalog_text
    from generate_blood_json import build_index, render_index
    from github_rest import GitHubApiError, content_file, list_open_pull_requests, require_repository
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import changed_entries, validate_catalog_text
    from generate_blood_json import build_index, render_index
    from github_rest import GitHubApiError, content_file, list_open_pull_requests, require_repository

MAX_FAILURES_PER_PR = 30
MAX_FAILURE_LENGTH = 500
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


def bounded_failure(text: str) -> str:
    text = CONTROL_RE.sub(" ", text)
    text = text.replace("<", "‹").replace(">", "›").replace("`", "'")
    return " ".join(text.split())[:MAX_FAILURE_LENGTH]


def validate_one_pull(repository: str, pull, token: str) -> dict[str, object]:
    """Validate one PR head README without trusting or executing that head."""

    result: dict[str, object] = {
        "pr_number": pull.number,
        "author": pull.author_login,
        "head_sha": pull.head_sha,
        "head_repository": pull.head_repository,
        "state": "failure",
        "failure_reasons": [],
        "changed_entries": [],
    }
    try:
        base_readme = content_file(repository, "README.md", pull.base_sha, token)
        head_readme = content_file(pull.head_repository, "README.md", pull.head_sha, token)
        _entries, issues = validate_catalog_text(head_readme)
        changed = changed_entries(base_readme, head_readme)
        result["changed_entries"] = [
            {
                "section": entry.section,
                "name": entry.name,
                "url": entry.url,
                "line": entry.line_number,
            }
            for entry in changed[:50]
        ]
        failure_reasons = [bounded_failure(issue.format()) for issue in issues[:MAX_FAILURES_PER_PR]]
        if len(issues) > MAX_FAILURES_PER_PR:
            failure_reasons.append(f"plus {len(issues) - MAX_FAILURES_PER_PR} additional validation issue(s)")
        if not issues:
            try:
                head_feed = content_file(pull.head_repository, "blood.json", pull.head_sha, token)
                expected_feed = render_index(build_index(head_readme))
                if head_feed != expected_feed:
                    failure_reasons.append("blood.json is not the deterministic index generated from the head README.md")
            except GitHubApiError as error:
                failure_reasons.append(bounded_failure(f"blood.json could not be inspected at the pull request head: {error}"))
        result["failure_reasons"] = failure_reasons
        if not failure_reasons:
            result["state"] = "success"
    except (GitHubApiError, ValueError) as error:
        result["failure_reasons"] = [bounded_failure(f"automation could not inspect this pull request: {error}")]
    return result


def positive_int(value: str) -> int:
    try:
        number = int(value, 10)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--pr-number", type=positive_int)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-markdown", type=Path)
    return parser.parse_args(argv)


def markdown_report(results: list[dict[str, object]]) -> str:
    lines = ["# Blood contribution validation", ""]
    if not results:
        lines.append("No matching open pull requests were found.")
    for result in results:
        state = result.get("state")
        number = result.get("pr_number")
        changed = result.get("changed_entries")
        changed_count = len(changed) if isinstance(changed, list) else 0
        lines.append(f"- PR #{number}: **{state}** ({changed_count} added or materially changed entries)")
        reasons = result.get("failure_reasons")
        if isinstance(reasons, list):
            for reason in reasons[:5]:
                lines.append(f"  - {reason}")
    return "\n".join(lines) + "\n"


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

    try:
        pulls = list_open_pull_requests(repository, token, args.pr_number)
    except GitHubApiError as error:
        print(f"ERROR: could not list pull requests: {error}", file=sys.stderr)
        return 1

    results = [validate_one_pull(repository, pull, token) for pull in pulls]
    payload = {
        "schema_version": "blood-open-pr-validation.v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "repository": repository,
        "results": results,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if args.output_markdown:
        args.output_markdown.parent.mkdir(parents=True, exist_ok=True)
        args.output_markdown.write_text(markdown_report(results), encoding="utf-8")
    successes = sum(1 for result in results if result["state"] == "success")
    print(f"Validated {len(results)} open pull request(s): {successes} passing, {len(results) - successes} failing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
