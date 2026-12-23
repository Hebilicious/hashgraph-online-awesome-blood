#!/usr/bin/env python3
"""Generate the deterministic machine-readable Awesome Blood index."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

try:
    from catalog_lib import format_issues, validate_catalog_text
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import format_issues, validate_catalog_text

REPO_ROOT = Path(__file__).resolve().parent.parent
README_PATH = REPO_ROOT / "README.md"
DEFAULT_OUTPUT = REPO_ROOT / "blood.json"
FEED_VERSION = "1.0.0"
SOURCE_URL = "https://github.com/hashgraph-online/awesome-blood"
SCHEMA_URL = "https://raw.githubusercontent.com/hashgraph-online/awesome-blood/main/schema/blood-resource-feed.schema.json"
CATEGORY_IDS = {
    "Official": "official",
    "Documentation": "documentation",
    "Compiler & Toolchain": "toolchain",
    "Standard Library & Packages": "packages",
    "Editor & IDE": "editors",
    "Command-Line Tools": "cli-tools",
    "Examples & Demos": "examples",
    "Benchmarks & Verification": "benchmarks",
    "Community": "community",
    "Articles & Media": "media",
}


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "resource"


def github_parts(url: str) -> tuple[str, str] | None:
    parts = urlsplit(url)
    if (parts.hostname or "").lower() not in {"github.com", "www.github.com"}:
        return None
    components = [component for component in parts.path.split("/") if component]
    if len(components) < 2:
        return None
    return components[0], components[1].removesuffix(".git")


def origin_for(url: str) -> str:
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if host == "blood-lang.org":
        return "official"
    if host in {"github.com", "www.github.com"}:
        github = github_parts(url)
        if github and github[0].lower() == "anomalyco":
            return "official"
    if host == "discord.gg" and parts.path.strip("/").lower() == "blood-lang":
        return "official"
    return "community"


def resource_record(entry) -> dict[str, object]:
    host = (urlsplit(entry.url).hostname or "").lower()
    record: dict[str, object] = {
        "name": entry.name,
        "slug": slugify(entry.name),
        "url": entry.url,
        "description": entry.description,
        "category": CATEGORY_IDS[entry.section],
        "section": entry.section,
        "origin": origin_for(entry.url),
        "host": host,
    }
    github = github_parts(entry.url)
    if github:
        record["github"] = {"owner": github[0], "repo": github[1]}
    return record


def build_index(markdown: str) -> dict[str, object]:
    entries, issues = validate_catalog_text(markdown)
    if issues:
        raise ValueError("catalog validation failed:\n" + format_issues(issues))
    resources = [resource_record(entry) for entry in entries]
    slugs: set[str] = set()
    duplicate_slugs = []
    for resource in resources:
        slug = str(resource["slug"])
        if slug in slugs:
            duplicate_slugs.append(slug)
        slugs.add(slug)
    if duplicate_slugs:
        raise ValueError("duplicate generated slug(s): " + ", ".join(sorted(set(duplicate_slugs))))
    categories = []
    for section, category in CATEGORY_IDS.items():
        count = sum(1 for entry in entries if entry.section == section)
        if count:
            categories.append({"id": category, "title": section, "count": count})
    return {
        "$schema": SCHEMA_URL,
        "version": FEED_VERSION,
        "name": "awesome-blood",
        "source": SOURCE_URL,
        "total": len(resources),
        "categories": categories,
        "resources": resources,
    }


def render_index(index: dict[str, object]) -> str:
    return json.dumps(index, indent=2, ensure_ascii=False) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=README_PATH)
    parser.add_argument("--output-dir", type=Path, help="write blood.json under this directory instead of the repository root")
    parser.add_argument("--check", action="store_true", help="compare the generated index without writing")
    parser.add_argument("--offline", action="store_true", help="accepted for interface compatibility; generation is always offline")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.readme.exists():
        print(f"ERROR: {args.readme} not found", file=sys.stderr)
        return 1
    try:
        rendered = render_index(build_index(args.readme.read_text(encoding="utf-8")))
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    output = args.output_dir / "blood.json" if args.output_dir else DEFAULT_OUTPUT
    if args.check:
        if not output.exists():
            print(f"ERROR: {output} is missing", file=sys.stderr)
            return 1
        if output.read_text(encoding="utf-8") != rendered:
            print(f"ERROR: {output} is out of date; run python3 scripts/generate_blood_json.py", file=sys.stderr)
            return 1
        print(f"OK: {output} matches README.md")
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
