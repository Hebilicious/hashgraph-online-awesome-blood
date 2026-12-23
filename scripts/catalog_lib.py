"""Shared offline parser and validator for the Awesome Blood README catalog.

The README is the source of truth.  Validation in this module is deliberately
offline: it checks structure, ordering inputs, duplicates, canonical URL shape,
and Blood-specific disambiguation without contacting the network.
"""

from __future__ import annotations

from dataclasses import dataclass
import ipaddress
import re
from urllib.parse import parse_qsl, urlsplit

CATALOG_SECTIONS: tuple[str, ...] = (
    "Official",
    "Documentation",
    "Compiler & Toolchain",
    "Standard Library & Packages",
    "Editor & IDE",
    "Command-Line Tools",
    "Examples & Demos",
    "Benchmarks & Verification",
    "Community",
    "Articles & Media",
)

ENTRY_RE = re.compile(r"^- \[([^\]\n]+)\]\((https://[^\s()]+)\) - ([^\n]+)$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u0080-\u009f]")
TRACKING_QUERY_PREFIXES = ("utm_",)
TRACKING_QUERY_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref_src"}
URL_SHORTENERS = {
    "bit.ly",
    "buff.ly",
    "cutt.ly",
    "goo.gl",
    "is.gd",
    "ow.ly",
    "rebrand.ly",
    "t.co",
    "tiny.cc",
    "tinyurl.com",
}
MAX_NAME_LENGTH = 100
MIN_DESCRIPTION_LENGTH = 20
MAX_DESCRIPTION_LENGTH = 280


@dataclass(frozen=True)
class CatalogEntry:
    section: str
    line_number: int
    name: str
    url: str
    description: str

    @property
    def signature(self) -> tuple[str, str, str, str]:
        return (self.section, self.name.casefold(), normalize_url(self.url), self.description)


@dataclass(frozen=True)
class CatalogIssue:
    line_number: int
    section: str
    message: str

    def format(self) -> str:
        where = f"{self.section}:" if self.section else ""
        return f"line {self.line_number}: {where}{self.message}"


def normalize_url(url: str) -> str:
    """Normalize a URL enough for duplicate detection without network access."""

    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower().rstrip(".")
    path = parts.path.rstrip("/") or "/"
    if host == "github.com" and path.endswith(".git"):
        path = path[:-4]
    query = "&".join(sorted(f"{key}={value}" for key, value in parse_qsl(parts.query, keep_blank_values=True)))
    normalized = f"{scheme}://{host}{path}"
    if query:
        normalized += f"?{query}"
    return normalized


def section_entries(readme_text: str) -> dict[str, list[CatalogEntry]]:
    """Return valid-looking entries grouped by catalog section."""

    grouped: dict[str, list[CatalogEntry]] = {section: [] for section in CATALOG_SECTIONS}
    current_section = ""
    for line_number, line in enumerate(readme_text.splitlines(), start=1):
        heading = H2_RE.match(line)
        if heading:
            current_section = heading.group(1).strip()
            continue
        if current_section not in CATALOG_SECTIONS:
            continue
        match = ENTRY_RE.match(line)
        if match:
            grouped[current_section].append(
                CatalogEntry(
                    section=current_section,
                    line_number=line_number,
                    name=match.group(1).strip(),
                    url=match.group(2).strip(),
                    description=match.group(3).strip(),
                )
            )
    return grouped


def parse_catalog(readme_text: str) -> tuple[list[CatalogEntry], list[CatalogIssue]]:
    """Parse catalog entries and collect structural issues."""

    entries: list[CatalogEntry] = []
    issues: list[CatalogIssue] = []
    current_section = ""
    section_positions: dict[str, int] = {}
    section_item_counts: dict[str, int] = {section: 0 for section in CATALOG_SECTIONS}
    section_emerging: dict[str, bool] = {section: False for section in CATALOG_SECTIONS}

    for line_number, line in enumerate(readme_text.splitlines(), start=1):
        heading = H2_RE.match(line)
        if heading:
            current_section = heading.group(1).strip()
            if current_section in CATALOG_SECTIONS:
                if current_section in section_positions:
                    issues.append(CatalogIssue(line_number, current_section, "catalog section heading is duplicated"))
                else:
                    section_positions[current_section] = line_number
            continue
        if current_section not in CATALOG_SECTIONS:
            continue

        stripped = line.strip()
        if stripped.startswith("_") and stripped.endswith("_") and ("emerging" in stripped.lower() or "no entries" in stripped.lower()):
            section_emerging[current_section] = True
        if stripped.startswith("- "):
            section_item_counts[current_section] += 1
            match = ENTRY_RE.match(line)
            if not match:
                issues.append(
                    CatalogIssue(
                        line_number,
                        current_section,
                        "catalog entries must be one line in the form `- [Name](https://example.test/resource) - Description.`",
                    )
                )
                continue
            entry = CatalogEntry(
                section=current_section,
                line_number=line_number,
                name=match.group(1).strip(),
                url=match.group(2).strip(),
                description=match.group(3).strip(),
            )
            entries.append(entry)

    missing = [section for section in CATALOG_SECTIONS if section not in section_positions]
    for section in missing:
        issues.append(CatalogIssue(1, section, "required catalog section is missing"))

    actual_order = sorted(section_positions, key=lambda section: section_positions[section])
    if not missing and actual_order != list(CATALOG_SECTIONS):
        issues.append(
            CatalogIssue(
                1,
                "",
                "catalog sections are out of order; expected: " + ", ".join(CATALOG_SECTIONS),
            )
        )

    counts = {section: 0 for section in CATALOG_SECTIONS}
    for entry in entries:
        counts[entry.section] += 1
    for section in CATALOG_SECTIONS:
        if counts[section] == 0 and not section_emerging[section]:
            line = section_positions.get(section, 1)
            issues.append(
                CatalogIssue(
                    line,
                    section,
                    "section has no entries; add entries or an italic emerging-category note",
                )
            )
        if section_item_counts[section] != counts[section]:
            # The exact malformed lines are already reported above.  This guard
            # makes the invariant explicit for future parser changes.
            continue

    return entries, issues


def validate_url(url: str) -> list[str]:
    """Validate canonical URL shape and repository-specific link policy."""

    errors: list[str] = []
    if CONTROL_RE.search(url):
        errors.append("URL contains control characters")
        return errors
    try:
        parts = urlsplit(url)
    except ValueError as error:
        return [f"URL cannot be parsed: {error}"]

    if parts.scheme != "https":
        errors.append("URL must use HTTPS")
    if parts.username or parts.password:
        errors.append("URL must not contain credentials")
    host = (parts.hostname or "").lower().rstrip(".")
    if not host:
        errors.append("URL must include a host")
    else:
        try:
            ipaddress.ip_address(host)
        except ValueError:
            pass
        else:
            errors.append("URL must use a domain name, not an IP address")
        if host in URL_SHORTENERS:
            errors.append("URL shorteners are not allowed; use the canonical destination")

    for key, _value in parse_qsl(parts.query, keep_blank_values=True):
        lowered = key.lower()
        if lowered in TRACKING_QUERY_KEYS or lowered.startswith(TRACKING_QUERY_PREFIXES):
            errors.append(f"tracking query parameter `{key}` is not allowed")

    path = parts.path.rstrip("/")
    lowered_path = path.lower()
    github_rule_host = "github.com" if host in {"github.com", "www.github.com"} else host
    if host in {"www.github.com", "gist.github.com", "raw.githubusercontent.com", "codeload.github.com", "objects.githubusercontent.com"}:
        errors.append("use the canonical github.com resource page rather than a GitHub mirror, gist, raw, or download host")
    if github_rule_host == "github.com":
        components = [component for component in lowered_path.split("/") if component]
        if len(components) >= 2 and components[:2] == ["jkindrix", "blood"]:
            errors.append("jkindrix/blood is an unrelated project and is outside this catalog's scope")
        if len(components) >= 4 and components[:2] == ["anomalyco", "blood"] and components[2] in {"blob", "tree"}:
            if components[3] == "main":
                errors.append("deep links into anomalyco/blood must use the canonical `dev` branch, not stale `main` content")
    return errors


def validate_entry(entry: CatalogEntry) -> list[CatalogIssue]:
    issues: list[CatalogIssue] = []

    def add(message: str) -> None:
        issues.append(CatalogIssue(entry.line_number, entry.section, message))

    if not 2 <= len(entry.name) <= MAX_NAME_LENGTH:
        add(f"entry name must be 2-{MAX_NAME_LENGTH} characters")
    if CONTROL_RE.search(entry.name) or "<" in entry.name or ">" in entry.name:
        add("entry name must be plain text without HTML or control characters")
    if CONTROL_RE.search(entry.description) or "<" in entry.description or ">" in entry.description:
        add("description must be plain text without HTML or control characters")
    if not MIN_DESCRIPTION_LENGTH <= len(entry.description) <= MAX_DESCRIPTION_LENGTH:
        add(f"description must be {MIN_DESCRIPTION_LENGTH}-{MAX_DESCRIPTION_LENGTH} characters")
    if not entry.description.endswith("."):
        add("description must end with a period")
    if re.search(r"[.!?]\s", entry.description):
        add("description must be a single sentence")
    if entry.description != entry.description.strip():
        add("description must not have surrounding whitespace")
    for error in validate_url(entry.url):
        add(error)
    return issues


def validate_catalog_text(readme_text: str) -> tuple[list[CatalogEntry], list[CatalogIssue]]:
    """Validate the complete README catalog offline."""

    entries, issues = parse_catalog(readme_text)
    for entry in entries:
        issues.extend(validate_entry(entry))

    for section in CATALOG_SECTIONS:
        section_entries_list = [entry for entry in entries if entry.section == section]
        if section_entries_list and not entries_sorted_alphabetically(section_entries_list):
            current = ", ".join(entry.name for entry in section_entries_list)
            expected = ", ".join(
                entry.name
                for entry in sorted(section_entries_list, key=lambda item: (item.name.casefold(), item.name))
            )
            issues.append(
                CatalogIssue(
                    section_entries_list[0].line_number,
                    section,
                    f"entries are not alphabetically sorted; current order is {current}; expected order is {expected}",
                )
            )

    seen_names: dict[str, CatalogEntry] = {}
    seen_urls: dict[str, CatalogEntry] = {}
    for entry in entries:
        name_key = entry.name.casefold()
        url_key = normalize_url(entry.url)
        if name_key in seen_names:
            first = seen_names[name_key]
            issues.append(
                CatalogIssue(
                    entry.line_number,
                    entry.section,
                    f"duplicate entry name also appears at line {first.line_number}",
                )
            )
        else:
            seen_names[name_key] = entry
        if url_key in seen_urls:
            first = seen_urls[url_key]
            issues.append(
                CatalogIssue(
                    entry.line_number,
                    entry.section,
                    f"duplicate canonical URL also appears at line {first.line_number}",
                )
            )
        else:
            seen_urls[url_key] = entry
    return entries, issues


def entries_sorted_alphabetically(entries: list[CatalogEntry]) -> bool:
    """Return whether display names are sorted case-insensitively and deterministically."""

    keys = [(entry.name.casefold(), entry.name) for entry in entries]
    return keys == sorted(keys)


def changed_entries(base_readme: str, head_readme: str) -> list[CatalogEntry]:
    """Return entries added or materially changed in the head README.

    A signature includes section, display name, canonical URL, and description, so
    moving a row, changing its target, or editing its text makes it a changed
    contribution even when the repository is unchanged.
    """

    base_entries, _ = validate_catalog_text(base_readme)
    head_entries, _ = validate_catalog_text(head_readme)
    base_signatures = {entry.signature for entry in base_entries}
    return [entry for entry in head_entries if entry.signature not in base_signatures]


def format_issues(issues: list[CatalogIssue]) -> str:
    return "\n".join(issue.format() for issue in issues)
