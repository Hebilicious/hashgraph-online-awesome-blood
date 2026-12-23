#!/usr/bin/env python3
"""Audit reachability of catalog entry links and write JSON/Markdown reports.

This is the network-using audit intended for scheduled maintainer automation.  It
is deliberately separate from offline pull-request validation.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    from catalog_lib import format_issues, normalize_url, validate_catalog_text
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import format_issues, normalize_url, validate_catalog_text

USER_AGENT = "awesome-blood-link-audit/1.0"
TIMEOUT_SECONDS = 20
MAX_RESPONSE_BYTES = 2048


@dataclass(frozen=True)
class LinkResult:
    name: str
    section: str
    line: int
    url: str
    status: str
    http_status: int | None = None
    final_url: str = ""
    error: str = ""


def request_status(url: str, method: str) -> tuple[int, str]:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    }
    if method == "GET":
        headers["Range"] = "bytes=0-0"
    request = Request(url, method=method, headers=headers)
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        if method == "GET":
            response.read(MAX_RESPONSE_BYTES)
        return int(response.status), response.geturl()


def probe_url(url: str) -> tuple[str, int | None, str, str]:
    """Return (status, HTTP code, final URL, error) for one catalog URL."""

    for method in ("HEAD", "GET"):
        try:
            code, final_url = request_status(url, method)
            if 200 <= code < 400:
                return "ok", code, final_url, ""
            if code in {401, 403, 429}:
                return "warning", code, final_url, f"HTTP {code}; may be bot protection or rate limiting"
            return "failure", code, final_url, f"HTTP {code}"
        except HTTPError as error:
            code = int(error.code)
            if method == "HEAD" and code in {400, 403, 405, 501}:
                continue
            if code in {401, 403, 429}:
                return "warning", code, url, f"HTTP {code}; may be bot protection or rate limiting"
            return "failure", code, url, f"HTTP {code}"
        except (URLError, TimeoutError, OSError, ValueError) as error:
            if method == "HEAD":
                continue
            return "failure", None, url, " ".join(str(error).split())[:300]
    return "failure", None, url, "probe exhausted without a response"


def audit_entry(entry) -> LinkResult:
    status, code, final_url, error = probe_url(entry.url)
    return LinkResult(
        name=entry.name,
        section=entry.section,
        line=entry.line_number,
        url=entry.url,
        status=status,
        http_status=code,
        final_url=final_url,
        error=error,
    )


def markdown_report(results: list[LinkResult]) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1
    lines = [
        "# Awesome Blood link audit",
        "",
        f"Links audited: {len(results)}",
        "",
        "## Summary",
        "",
        *(f"- {status}: {count}" for status, count in sorted(counts.items())),
    ]
    attention = [result for result in results if result.status != "ok"]
    if attention:
        lines.extend(["", "## Links requiring attention", "", "| Entry | Section | Line | Status | Detail |", "| --- | --- | ---: | --- | --- |"])
        for result in attention:
            detail = result.error or "manual review required"
            lines.append(
                f"| {result.name.replace('|', '/')} | {result.section} | {result.line} | {result.status} | {detail.replace('|', '/')} |"
            )
    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme", nargs="?", type=Path, default=Path("README.md"))
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-markdown", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.workers < 1:
        print("ERROR: --workers must be positive", file=sys.stderr)
        return 1
    entries, issues = validate_catalog_text(args.readme.read_text(encoding="utf-8"))
    if issues:
        print(format_issues(issues), file=sys.stderr)
        print("ERROR: catalog validation failed; link audit not started", file=sys.stderr)
        return 1

    # Audit each canonical URL once while retaining the first catalog location.
    unique = []
    seen = set()
    for entry in entries:
        key = normalize_url(entry.url)
        if key in seen:
            continue
        seen.add(key)
        unique.append(entry)
    if args.limit is not None:
        unique = unique[: args.limit]

    results: list[LinkResult] = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(audit_entry, entry): entry for entry in unique}
        for future in as_completed(futures):
            results.append(future.result())
            if len(results) == len(unique) or len(results) % 10 == 0:
                print(f"Audited {len(results)}/{len(unique)}", file=sys.stderr)
    results.sort(key=lambda result: result.line)

    payload = {
        "schema_version": "awesome-blood-link-audit.v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "results": [asdict(result) for result in results],
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_markdown.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    args.output_markdown.write_text(markdown_report(results), encoding="utf-8")

    counts: dict[str, int] = {}
    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1
    print(f"Audited {len(results)} unique links: {counts}")
    return 1 if any(result.status == "failure" for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
