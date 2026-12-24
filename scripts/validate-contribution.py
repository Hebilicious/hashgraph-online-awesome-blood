#!/usr/bin/env python3
"""Validate README catalog changes in the local working tree without network access.

This command is for ordinary pull-request CI.  It treats the base and head README
as data, validates the complete head catalog offline, and reports entries whose
section, name, canonical URL, or description changed relative to the base.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from catalog_lib import changed_entries, format_issues, validate_catalog_text
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import changed_entries, format_issues, validate_catalog_text

REF_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,199}")
REPO_ROOT = Path(__file__).resolve().parent.parent


def valid_git_ref(value: str) -> bool:
    return bool(REF_RE.fullmatch(value)) and ".." not in value and not value.endswith("/")


def git_show_file(ref: str, path: str) -> str:
    """Read one file at a revision with no shell interpretation."""

    if not valid_git_ref(ref):
        raise RuntimeError(f"unsafe or invalid git ref: {ref!r}")
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "show", f"{ref}:{path}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = " ".join(result.stderr.split())[:300]
        raise RuntimeError(f"could not read {path} at {ref}: {detail or 'git show failed'}")
    return result.stdout


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-ref", help="git ref containing the base README.md")
    parser.add_argument("--readme", type=Path, default=REPO_ROOT / "README.md")
    parser.add_argument("--output-json", type=Path, help="optional machine-readable validation result")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.readme.exists():
        print(f"ERROR: {args.readme} not found", file=sys.stderr)
        return 1

    head_readme = args.readme.read_text(encoding="utf-8")
    entries, issues = validate_catalog_text(head_readme)
    changed = []
    if args.base_ref:
        try:
            base_readme = git_show_file(args.base_ref, "README.md")
            changed = changed_entries(base_readme, head_readme)
        except RuntimeError as error:
            print(f"ERROR: {error}", file=sys.stderr)
            return 1

    scan_matrix = []
    seen_repos = set()
    for entry in changed:
        # Scan only GitHub-hosted contributions; documentation or guide links
        # are not scannable source trees. Everything the scan needs is derived
        # from the README line itself, treated strictly as data.
        parts = entry.url.removeprefix("https://").split("/")
        if len(parts) >= 3 and parts[0] == "github.com":
            owner_repo = (parts[1], parts[2])
            if owner_repo not in seen_repos and all(
                part and all(ch.isalnum() or ch in "-_." for ch in part) for part in owner_repo
            ):
                seen_repos.add(owner_repo)
                scan_matrix.append({"owner": owner_repo[0], "repo": owner_repo[1], "name": entry.name})

    result = {
        "schema_version": "blood-local-contribution-validation.v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "base_ref": args.base_ref or "",
        "valid": not issues,
        "issue_count": len(issues),
        "catalog_entry_count": len(entries),
        "changed_entry_count": len(changed),
        "changed_entries": [
            {
                "section": entry.section,
                "name": entry.name,
                "url": entry.url,
                "line": entry.line_number,
            }
            for entry in changed
        ],
        "issues": [issue.format() for issue in issues],
        "scan_matrix": scan_matrix,
    }
    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if issues:
        print(format_issues(issues), file=sys.stderr)
        print(f"ERROR: catalog validation failed with {len(issues)} issue(s)", file=sys.stderr)
        return 1
    print(
        f"Contribution validation passed: {len(entries)} catalog entries, "
        f"{len(changed)} added or materially changed entr{'y' if len(changed) == 1 else 'ies'}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
