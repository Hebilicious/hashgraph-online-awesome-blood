#!/usr/bin/env python3
"""Validate Blood resource manifest files without network access."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    import jsonschema
except ModuleNotFoundError:  # pragma: no cover - exercised only in an unprepared environment
    jsonschema = None  # type: ignore[assignment]

try:
    from catalog_lib import MAX_DESCRIPTION_LENGTH, MAX_NAME_LENGTH, MIN_DESCRIPTION_LENGTH, normalize_url, validate_url
except ModuleNotFoundError:  # pragma: no cover - direct execution from outside repo root
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog_lib import MAX_DESCRIPTION_LENGTH, MAX_NAME_LENGTH, MIN_DESCRIPTION_LENGTH, normalize_url, validate_url

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_VERSIONS = {
    "1.0.0": REPO_ROOT / "schema" / "blood-resource-v1.0.0.schema.json",
    "1.1.0": REPO_ROOT / "schema" / "blood-resource-v1.1.0.schema.json",
}
DEFAULT_SPEC_VERSION = "1.1.0"
DEFAULT_SCHEMA = SCHEMA_VERSIONS[DEFAULT_SPEC_VERSION]
CANONICAL_SCHEMA_URL = "https://raw.githubusercontent.com/hashgraph-online/awesome-blood/main/schema/blood-resource-v1.1.0.schema.json"
ICON_EXTENSIONS = (".svg", ".png", ".webp")
SCREENSHOT_EXTENSIONS = (".png", ".webp", ".jpg", ".jpeg", ".gif", ".svg")
MAX_MANIFEST_BYTES = 256 * 1024
GITHUB_LOGIN_RE = re.compile(r"^(?=[A-Za-z0-9-]{1,39}(?:\[bot\])?$)[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9]))*(?:\[bot\])?$")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)


def json_path(error: Any) -> str:
    parts = list(error.absolute_path)
    if not parts:
        return "$"
    rendered = "$"
    for part in parts:
        if isinstance(part, int):
            rendered += f"[{part}]"
        else:
            rendered += f".{part}"
    return rendered


def schema_errors(document: object, schema: dict[str, object]) -> list[str]:
    if jsonschema is None:
        return ["jsonschema is not installed; run python3 -m pip install -r requirements-dev.txt"]
    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    errors = sorted(validator.iter_errors(document), key=lambda error: (list(error.absolute_path), error.message))
    return [f"{json_path(error)}: {error.message}" for error in errors]


def valid_semver(value: object) -> bool:
    return isinstance(value, str) and bool(SEMVER_RE.fullmatch(value))


def semver_order(value: str) -> tuple[tuple[int, int, int], tuple[object, ...]]:
    without_build = value.split("+", 1)[0]
    core, separator, prerelease = without_build.partition("-")
    major, minor, patch = (int(part) for part in core.split("."))
    if not separator:
        return (major, minor, patch), ((2, ""),)
    identifiers: list[object] = []
    for identifier in prerelease.split("."):
        if identifier.isdigit():
            identifiers.append((0, int(identifier)))
        else:
            identifiers.append((1, identifier))
    return (major, minor, patch), tuple(identifiers)


def add_url_issues(prefix: str, value: object, issues: list[str]) -> None:
    if not isinstance(value, str):
        return
    for error in validate_url(value):
        issues.append(f"{prefix}: {error}")


def property_path(parent: str, key: str) -> str:
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
        return f"{parent}.{key}"
    return f"{parent}[{key!r}]"


def validate_surrounding_whitespace(value: object, path: str, issues: list[str]) -> None:
    if isinstance(value, str):
        if value != value.strip():
            issues.append(f"{path}: must not have surrounding whitespace")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            validate_surrounding_whitespace(item, f"{path}[{index}]", issues)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            validate_surrounding_whitespace(item, property_path(path, key), issues)


def validate_text_constraints(document: dict[str, object], issues: list[str]) -> None:
    validate_surrounding_whitespace(document, "$", issues)
    name = document.get("name")
    if isinstance(name, str) and not 2 <= len(name) <= MAX_NAME_LENGTH:
        issues.append(f"$.name: must be 2-{MAX_NAME_LENGTH} characters")

    summary = document.get("summary")
    if isinstance(summary, str):
        if not MIN_DESCRIPTION_LENGTH <= len(summary) <= MAX_DESCRIPTION_LENGTH:
            issues.append(f"$.summary: must be {MIN_DESCRIPTION_LENGTH}-{MAX_DESCRIPTION_LENGTH} characters")
        if not summary.endswith("."):
            issues.append("$.summary: must end with a period")
        if re.search(r"[.!?]\s", summary):
            issues.append("$.summary: must be a single sentence")


def validate_urls(document: dict[str, object], issues: list[str]) -> None:
    for field in ("url", "homepage", "documentation"):
        if field in document:
            add_url_issues(f"$.{field}", document.get(field), issues)

    repository = document.get("repository")
    if isinstance(repository, dict):
        add_url_issues("$.repository.url", repository.get("url"), issues)

    links = document.get("links")
    if isinstance(links, list):
        seen: dict[str, int] = {}
        for index, link in enumerate(links):
            if not isinstance(link, dict):
                continue
            add_url_issues(f"$.links[{index}].url", link.get("url"), issues)
            url = link.get("url")
            if isinstance(url, str):
                key = normalize_url(url)
                if key in seen:
                    issues.append(f"$.links[{index}].url: duplicates $.links[{seen[key]}].url")
                else:
                    seen[key] = index


def validate_blood_versions(document: dict[str, object], issues: list[str]) -> None:
    blood = document.get("blood")
    if not isinstance(blood, dict):
        return
    minimum = blood.get("minVersion")
    maximum = blood.get("maxVersion")
    if valid_semver(minimum) and valid_semver(maximum):
        if semver_order(minimum) > semver_order(maximum):
            issues.append("$.blood.minVersion: must not be greater than $.blood.maxVersion")


def validate_maintainers(document: dict[str, object], issues: list[str]) -> None:
    maintainers = document.get("maintainers")
    if not isinstance(maintainers, list):
        return
    seen: dict[str, int] = {}
    for index, maintainer in enumerate(maintainers):
        if not isinstance(maintainer, dict):
            continue
        login = maintainer.get("github")
        if not isinstance(login, str):
            continue
        if not GITHUB_LOGIN_RE.fullmatch(login):
            issues.append(f"$.maintainers[{index}].github: must be a valid GitHub login")
            continue
        key = login.lower()
        if key in seen:
            issues.append(f"$.maintainers[{index}].github: duplicates $.maintainers[{seen[key]}].github")
        else:
            seen[key] = index


def validate_usage(document: dict[str, object], issues: list[str]) -> None:
    usage = document.get("usage")
    if not isinstance(usage, dict):
        return
    commands = usage.get("commands")
    if not isinstance(commands, list):
        return
    for index, item in enumerate(commands):
        if not isinstance(item, dict):
            continue
        command = item.get("command")
        if isinstance(command, str) and command.startswith(("$ ", "> ")):
            issues.append(f"$.usage.commands[{index}].command: omit the shell prompt from copyable commands")


def add_media_url_issues(prefix: str, value: object, issues: list[str]) -> None:
    """Media assets use the base URL shape rules but not the resource-link host
    policy: raw.githubusercontent.com and similar raw hosts are the standard
    stable way to serve repository images to catalogs."""
    if not isinstance(value, str):
        return
    for error in validate_url(value):
        if "GitHub mirror, gist, raw, or download host" in error:
            continue
        issues.append(f"{prefix}: {error}")


def media_extension_issues(prefix: str, url: object, allowed: tuple[str, ...], kind: str, issues: list[str]) -> None:
    if not isinstance(url, str):
        return
    path = url.split("?", 1)[0].split("#", 1)[0].lower()
    if not path.endswith(allowed):
        issues.append(f"{prefix}: {kind} URL should end with one of {', '.join(allowed)} so consumers can render it directly")


def validate_media(document: dict[str, object], issues: list[str]) -> None:
    icon = document.get("icon")
    if icon is not None:
        add_media_url_issues("$.icon", icon, issues)
        media_extension_issues("$.icon", icon, ICON_EXTENSIONS, "icon", issues)
    screenshots = document.get("screenshots")
    if isinstance(screenshots, list):
        seen: dict[str, int] = {}
        for index, shot in enumerate(screenshots):
            if not isinstance(shot, dict):
                continue
            url = shot.get("url")
            add_media_url_issues(f"$.screenshots[{index}].url", url, issues)
            media_extension_issues(f"$.screenshots[{index}].url", url, SCREENSHOT_EXTENSIONS, "screenshot", issues)
            if isinstance(url, str):
                key = normalize_url(url)
                if key in seen:
                    issues.append(f"$.screenshots[{index}].url: duplicates $.screenshots[{seen[key]}].url")
                else:
                    seen[key] = index


def validate_manifest(document: object, schema: dict[str, object]) -> list[str]:
    issues = schema_errors(document, schema)
    if not isinstance(document, dict):
        return issues
    schema_url = document.get("$schema")
    canonical_schema_url = schema.get("$id") if isinstance(schema.get("$id"), str) else CANONICAL_SCHEMA_URL
    if isinstance(schema_url, str) and schema_url != canonical_schema_url:
        issues.append("$['$schema']: must be the canonical schema URL for the manifest version when present")
    validate_text_constraints(document, issues)
    validate_urls(document, issues)
    validate_blood_versions(document, issues)
    validate_maintainers(document, issues)
    validate_usage(document, issues)
    validate_media(document, issues)
    return issues


def load_json_file(path: Path) -> tuple[object | None, str | None]:
    try:
        raw = path.read_bytes()
    except OSError as error:
        return None, f"could not read file: {error}"
    if len(raw) > MAX_MANIFEST_BYTES:
        return None, f"manifest exceeds {MAX_MANIFEST_BYTES} bytes"
    if raw.startswith(b"\xef\xbb\xbf"):
        return None, "manifest must be UTF-8 without a byte-order mark"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "manifest must be UTF-8"
    try:
        return json.loads(text), None
    except json.JSONDecodeError as error:
        return None, f"invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}"


def load_schema(path: Path) -> dict[str, object]:
    document, error = load_json_file(path)
    if error is not None:
        raise ValueError(f"schema {path}: {error}")
    if not isinstance(document, dict):
        raise ValueError(f"schema {path}: top-level value must be an object")
    if jsonschema is not None:
        jsonschema.Draft202012Validator.check_schema(document)
    return document


def parse_args(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifests", nargs="+", type=Path, help="blood-resource.json file(s) to validate")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA, help="local JSON Schema file")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    explicit_schema = args.schema != DEFAULT_SCHEMA
    schemas: dict[str, dict[str, object]] = {}
    try:
        if explicit_schema:
            schemas["__explicit__"] = load_schema(args.schema)
        else:
            for version, schema_path in SCHEMA_VERSIONS.items():
                schemas[version] = load_schema(schema_path)
    except Exception as error:  # CLI boundary: report schema loading/validation setup errors uniformly
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    failures = 0
    for path in args.manifests:
        document, error = load_json_file(path)
        if error is not None:
            print(f"{path}:", file=sys.stderr)
            print(f"  - {error}", file=sys.stderr)
            failures += 1
            continue
        schema = schemas.get("__explicit__")
        if schema is None:
            version = document.get("specVersion") if isinstance(document, dict) else None
            schema = schemas.get(version if isinstance(version, str) else "", schemas[DEFAULT_SPEC_VERSION])
        issues = validate_manifest(document, schema)
        if issues:
            print(f"{path}:", file=sys.stderr)
            for issue in issues:
                print(f"  - {issue}", file=sys.stderr)
            failures += 1
        else:
            print(f"OK: {path} is a valid Blood resource manifest")
    if failures:
        print(f"ERROR: resource manifest validation failed for {failures} file(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
