#!/usr/bin/env python3
"""Publish trusted pull-request statuses and idempotent contribution comments.

The input report is produced by the trusted validation job in the same
``pull_request_target`` workflow.  This script still validates that report as
untrusted data, bounds every rendered string, and never uses contributor-controlled
text as HTML, a URL target, shell input, or executable code.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import quote, urlencode

try:
    from catalog_lib import CATALOG_SECTIONS
    from github_rest import (
        GitHubApiError,
        SHA_RE,
        github_api,
        parse_pull_request,
        repository_path,
        require_repository,
        valid_login,
    )
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import CATALOG_SECTIONS
    from github_rest import (
        GitHubApiError,
        SHA_RE,
        github_api,
        parse_pull_request,
        repository_path,
        require_repository,
        valid_login,
    )

STATUS_CONTEXT = "Blood Contribution Gate"
COMMENT_MARKER = "<!-- awesome-blood-contribution-gate -->"
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
MAX_REASONS = 12
MAX_COMMENT_CHARS = 6000


def clean_text(value: object, *, limit: int = 300) -> str:
    """Render untrusted report text as bounded plain text."""

    if not isinstance(value, str):
        return ""
    text = CONTROL_RE.sub(" ", value)
    text = text.replace("<", "‹").replace(">", "›").replace("`", "'")
    return " ".join(text.split())[:limit]


def valid_result(item: object) -> dict[str, object]:
    """Validate one report item before using it in API paths or Markdown."""

    if not isinstance(item, dict):
        raise RuntimeError("report result is not an object")
    number = item.get("pr_number")
    author = item.get("author")
    head_sha = item.get("head_sha")
    head_repository = item.get("head_repository")
    state = item.get("state")
    reasons = item.get("failure_reasons")
    entries = item.get("changed_entries")
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        raise RuntimeError("report contains an invalid pull request number")
    if not isinstance(author, str) or not valid_login(author):
        raise RuntimeError(f"report for PR #{number} contains an invalid author")
    if not isinstance(head_sha, str) or not SHA_RE.fullmatch(head_sha):
        raise RuntimeError(f"report for PR #{number} contains an invalid head SHA")
    if not isinstance(head_repository, str):
        raise RuntimeError(f"report for PR #{number} contains an invalid head repository")
    try:
        require_repository(head_repository)
    except ValueError as error:
        raise RuntimeError(f"report for PR #{number} contains an invalid head repository") from error
    if state not in {"success", "failure"}:
        raise RuntimeError(f"report for PR #{number} contains an invalid state")
    if not isinstance(reasons, list) or len(reasons) > 40 or any(not isinstance(reason, str) for reason in reasons):
        raise RuntimeError(f"report for PR #{number} contains invalid failure reasons")
    if not isinstance(entries, list) or len(entries) > 50:
        raise RuntimeError(f"report for PR #{number} contains invalid changed entries")
    for entry in entries:
        if not isinstance(entry, dict):
            raise RuntimeError(f"report for PR #{number} contains a malformed changed entry")
        section = entry.get("section")
        name = entry.get("name")
        url = entry.get("url")
        if section not in CATALOG_SECTIONS or not isinstance(name, str) or not isinstance(url, str):
            raise RuntimeError(f"report for PR #{number} contains a malformed changed entry")
        if len(name) > 200 or len(url) > 1000 or CONTROL_RE.search(name) or CONTROL_RE.search(url):
            raise RuntimeError(f"report for PR #{number} contains unsafe changed-entry text")
    return {
        "pr_number": number,
        "author": author,
        "head_sha": head_sha.lower(),
        "state": state,
        "failure_reasons": reasons,
        "changed_entries": entries,
    }


def load_results(path: Path) -> list[dict[str, object]]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RuntimeError(f"could not read validation report: {error}") from error
    if not isinstance(payload, dict) or payload.get("schema_version") != "blood-open-pr-validation.v1":
        raise RuntimeError("validation report has an unsupported schema")
    results = payload.get("results")
    if not isinstance(results, list):
        raise RuntimeError("validation report results are not a list")
    return [valid_result(item) for item in results]


def fallback_results_from_event() -> list[dict[str, object]] | None:
    """Build a fail-closed single-PR report from trusted GitHub event metadata.

    This path is only for a missing or unreadable validation artifact. It uses no
    contributor-controlled text beyond strictly validated GitHub identifiers.
    """

    raw_number = os.environ.get("FALLBACK_PR_NUMBER", "").strip()
    head_sha = os.environ.get("FALLBACK_HEAD_SHA", "").strip()
    author = os.environ.get("FALLBACK_AUTHOR", "").strip()
    head_repository = os.environ.get("FALLBACK_HEAD_REPOSITORY", "").strip()
    if not raw_number or not head_sha or not author or not head_repository:
        return None
    try:
        number = int(raw_number, 10)
        if number < 1:
            return None
        return [
            valid_result(
                {
                    "pr_number": number,
                    "author": author,
                    "head_sha": head_sha,
                    "head_repository": head_repository,
                    "state": "failure",
                    "failure_reasons": ["trusted automation could not produce a validation report; inspect the workflow log before retrying"],
                    "changed_entries": [],
                }
            )
        ]
    except (RuntimeError, ValueError):
        return None


def load_results_or_event_fallback(path: Path) -> list[dict[str, object]]:
    try:
        return load_results(path)
    except RuntimeError as error:
        fallback = fallback_results_from_event()
        if fallback is not None:
            print(f"Validation report unavailable; publishing fail-closed event fallback: {error}", file=sys.stderr)
            return fallback
        raise


def status_details(result: dict[str, object]) -> tuple[str, str]:
    if result["state"] == "success":
        return "success", "Catalog contribution requirements passed"
    return "failure", "Catalog contribution requirements failed"


def comment_body(result: dict[str, object], repository: str, run_url: str) -> str:
    state = result["state"]
    entries = result["changed_entries"]
    reasons = result["failure_reasons"]
    entry_count = len(entries) if isinstance(entries, list) else 0
    noun = "entry" if entry_count == 1 else "entries"
    lines = [
        COMMENT_MARKER,
        f"### Blood contribution gate: {'passed' if state == 'success' else 'failed'}",
        "",
        f"Trusted catalog validation inspected this pull request's README as data only and found {entry_count} added or materially changed {noun}.",
        "",
    ]
    if state == "success":
        lines.append("Catalog structure, entry format, duplicate detection, section placement, URL policy, and alphabetical inputs passed offline validation.")
    else:
        lines.append("Please correct the catalog findings below; the status remains failing until a trusted rerun passes.")
        lines.append("")
        if isinstance(reasons, list) and reasons:
            for reason in reasons[:MAX_REASONS]:
                lines.append(f"- {clean_text(reason, limit=420)}")
            if len(reasons) > MAX_REASONS:
                lines.append(f"- plus {len(reasons) - MAX_REASONS} additional finding(s)")
        else:
            lines.append("- The validation report did not include a specific finding; inspect the workflow log.")
    lines.extend(
        [
            "",
            "This automation never checks out or executes pull-request code. It validates markdown structure and policy offline; reachability is covered separately by the scheduled link audit.",
            f"See [CONTRIBUTING.md](https://github.com/{repository}/blob/HEAD/CONTRIBUTING.md) and the [workflow run]({run_url}).",
        ]
    )
    body = "\n".join(lines)
    return body[:MAX_COMMENT_CHARS]


def find_existing_comment(repository: str, number: int, token: str) -> tuple[int, str] | None:
    for page in range(1, 11):
        query = urlencode({"per_page": 100, "page": page})
        payload = github_api(repository_path(repository, f"/issues/{number}/comments?{query}"), token)
        if not isinstance(payload, list):
            raise RuntimeError(f"GitHub returned invalid comments for PR #{number}")
        for item in payload:
            if not isinstance(item, dict):
                continue
            body = item.get("body")
            comment_id = item.get("id")
            user = item.get("user")
            author = user.get("login") if isinstance(user, dict) else None
            if author != "github-actions[bot]":
                continue
            if isinstance(body, str) and COMMENT_MARKER in body and isinstance(comment_id, int):
                return comment_id, body
        if len(payload) < 100:
            return None
    raise RuntimeError(f"comment pagination for PR #{number} exceeded 10 pages")


def upsert_comment(repository: str, number: int, body: str, token: str, *, dry_run: bool, quiet_success: bool = False) -> None:
    existing = find_existing_comment(repository, number, token)
    if quiet_success and existing is None:
        print(f"Skipped contribution comment for PR #{number}: passing non-catalog pull request")
        return
    if existing and existing[1] == body:
        print(f"Unchanged contribution comment for PR #{number}")
        return
    if dry_run:
        print(f"Dry run: would upsert contribution comment for PR #{number}")
        return
    if existing:
        github_api(repository_path(repository, f"/issues/comments/{existing[0]}"), token, method="PATCH", payload={"body": body})
        print(f"Updated contribution comment for PR #{number}")
    else:
        github_api(repository_path(repository, f"/issues/{number}/comments"), token, method="POST", payload={"body": body})
        print(f"Created contribution comment for PR #{number}")


def current_status(repository: str, head_sha: str, token: str) -> str | None:
    query = urlencode({"per_page": 100})
    payload = github_api(repository_path(repository, f"/commits/{quote(head_sha, safe='')}/statuses?{query}"), token)
    if not isinstance(payload, list):
        raise RuntimeError("GitHub returned invalid commit statuses")
    for item in payload:
        if isinstance(item, dict) and item.get("context") == STATUS_CONTEXT:
            state = item.get("state")
            return state if isinstance(state, str) else None
    return None


def pull_request_current(repository: str, number: int, token: str):
    payload = github_api(repository_path(repository, f"/pulls/{number}"), token)
    return parse_pull_request(payload)


def publish_one(repository: str, result: dict[str, object], run_url: str, token: str, *, dry_run: bool) -> None:
    number = result["pr_number"]
    head_sha = result["head_sha"]
    current = pull_request_current(repository, number, token)
    if current is None:
        print(f"Skipped PR #{number}: closed before publication")
        return
    if current.head_sha != head_sha:
        print(f"Skipped PR #{number}: head changed before publication")
        return

    state, description = status_details(result)
    existing_state = current_status(repository, head_sha, token)
    if existing_state == state:
        print(f"Unchanged {STATUS_CONTEXT} for PR #{number}: {state}")
    elif dry_run:
        print(f"Dry run: would publish {STATUS_CONTEXT} for PR #{number}: {state}")
    else:
        github_api(
            repository_path(repository, f"/statuses/{quote(head_sha, safe='')}"),
            token,
            method="POST",
            payload={
                "state": state,
                "target_url": run_url,
                "description": description,
                "context": STATUS_CONTEXT,
            },
        )
        print(f"Published {STATUS_CONTEXT} for PR #{number}: {state}")
    entries = result.get("changed_entries")
    quiet_success = result["state"] == "success" and isinstance(entries, list) and not entries
    upsert_comment(repository, number, comment_body(result, repository, run_url), token, dry_run=dry_run, quiet_success=quiet_success)


def valid_run_url(value: str) -> bool:
    return bool(re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/actions/runs/[0-9]+", value))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--run-url", default=os.environ.get("SWEEP_RUN_URL", ""))
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        repository = require_repository(args.repository.strip())
        results = load_results_or_event_fallback(args.report)
    except (RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("ERROR: GITHUB_TOKEN is required", file=sys.stderr)
        return 1
    if not valid_run_url(args.run_url):
        print("ERROR: --run-url or SWEEP_RUN_URL must be the github.com workflow-run URL", file=sys.stderr)
        return 1
    if not args.dry_run and os.environ.get("GITHUB_ACTIONS") != "true":
        print("ERROR: use --dry-run locally; publication is limited to GitHub Actions", file=sys.stderr)
        return 1

    failures = 0
    for result in results:
        try:
            publish_one(repository, result, args.run_url, token, dry_run=args.dry_run)
        except (RuntimeError, GitHubApiError, ValueError) as error:
            failures += 1
            print(f"ERROR: could not publish PR #{result['pr_number']}: {error}", file=sys.stderr)
    if failures:
        print(f"ERROR: publication failed for {failures} pull request(s)", file=sys.stderr)
        return 1
    print(f"Publication complete for {len(results)} pull request(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
