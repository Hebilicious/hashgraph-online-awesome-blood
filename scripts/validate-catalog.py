#!/usr/bin/env python3
"""Validate the complete Awesome Blood README catalog without network access."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from catalog_lib import format_issues, validate_catalog_text
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import format_issues, validate_catalog_text


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme", nargs="?", type=Path, default=Path("README.md"))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.readme.exists():
        print(f"ERROR: {args.readme} not found", file=sys.stderr)
        return 1
    entries, issues = validate_catalog_text(args.readme.read_text(encoding="utf-8"))
    if issues:
        print(format_issues(issues), file=sys.stderr)
        print(f"ERROR: catalog validation failed with {len(issues)} issue(s)", file=sys.stderr)
        return 1
    print(f"Catalog validation passed for {len(entries)} entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
