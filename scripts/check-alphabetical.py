#!/usr/bin/env python3
"""Verify that Awesome Blood catalog entries are alphabetically sorted."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from catalog_lib import CATALOG_SECTIONS, entries_sorted_alphabetically, section_entries
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import CATALOG_SECTIONS, entries_sorted_alphabetically, section_entries


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    readme = Path(args[0]) if args else Path("README.md")
    if not readme.exists():
        print(f"ERROR: {readme} not found", file=sys.stderr)
        return 1

    sections = section_entries(readme.read_text(encoding="utf-8"))
    failures = 0
    for section in CATALOG_SECTIONS:
        entries = sections[section]
        if not entries:
            print(f"SKIP: '{section}' has no parsed entries")
            continue
        if entries_sorted_alphabetically(entries):
            print(f"OK:   '{section}' ({len(entries)} items)")
            continue
        current = ", ".join(entry.name for entry in entries)
        expected = ", ".join(entry.name for entry in sorted(entries, key=lambda item: (item.name.casefold(), item.name)))
        print(f"FAIL: Section '{section}' is not alphabetically sorted.")
        print(f"  Current order: {current}")
        print(f"  Expected order: {expected}")
        failures += 1

    if failures:
        print(f"\n{failures} section(s) failed alphabetical check.")
        return 1
    print("\nAll populated catalog sections are alphabetically sorted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
