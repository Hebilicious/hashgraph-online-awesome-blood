from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import catalog_lib  # noqa: E402


def entry(name: str, url: str | None = None, description: str | None = None) -> str:
    slug = name.lower().replace(" ", "-")
    return (
        f"- [{name}]({url or f'https://github.com/example/{slug}'}) - "
        f"{description or f'A useful verified description of {name}.'}"
    )


def readme_with(entries_by_section: dict[str, list[str]]) -> str:
    lines = ["# Fixture", ""]
    for section in catalog_lib.CATALOG_SECTIONS:
        lines.extend([f"## {section}", ""])
        entries = entries_by_section.get(section, [])
        if entries:
            lines.extend(entries)
        else:
            lines.append("_No entries yet; this category is emerging._")
        lines.append("")
    lines.extend(["## Contributing", "", "See the guide."])
    return "\n".join(lines) + "\n"


def minimal_readme() -> str:
    return readme_with(
        {
            section: [entry(f"{section} Resource", f"https://github.com/example/{index}")]
            for index, section in enumerate(catalog_lib.CATALOG_SECTIONS, start=1)
        }
    )


class CatalogValidationTests(unittest.TestCase):
    def test_repository_readme_is_valid_and_seed_size_is_intentional(self) -> None:
        entries, issues = catalog_lib.validate_catalog_text((ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(issues, [])
        # A floor lets listing pull requests add entries without editing this test.
        self.assertGreaterEqual(len(entries), 35)

    def test_valid_fixture_passes(self) -> None:
        entries, issues = catalog_lib.validate_catalog_text(minimal_readme())
        self.assertEqual(len(entries), len(catalog_lib.CATALOG_SECTIONS))
        self.assertEqual(issues, [])

    def test_malformed_catalog_line_is_rejected(self) -> None:
        data = minimal_readme().replace(
            "- [Official Resource](https://github.com/example/1)",
            "- [Official Resource](https://github.com/example/1)",
            1,
        )
        data = data.replace(" - A useful verified description of Official Resource.", "", 1)
        _entries, issues = catalog_lib.validate_catalog_text(data)
        self.assertTrue(any("one line" in issue.message for issue in issues))

    def test_duplicate_names_and_canonical_urls_are_rejected(self) -> None:
        first = entry("Duplicate", "https://github.com/example/project")
        second = entry("duplicate", "https://github.com/example/project/")
        data = readme_with({"Official": [first, second]})
        _entries, issues = catalog_lib.validate_catalog_text(data)
        messages = [issue.message for issue in issues]
        self.assertTrue(any("duplicate entry name" in message for message in messages))
        self.assertTrue(any("duplicate canonical URL" in message for message in messages))

    def test_url_policy_rejects_tracking_credentials_shorteners_and_ip_literals(self) -> None:
        cases = (
            ("https://user:secret@example.com/project", "credentials"),
            ("https://bit.ly/project", "shorteners"),
            ("https://127.0.0.1/project", "IP address"),
            ("https://example.com/project?utm_source=x", "tracking"),
        )
        for url, expected in cases:
            with self.subTest(url=url):
                self.assertTrue(any(expected in error for error in catalog_lib.validate_url(url)))

    def test_http_url_is_rejected_by_url_policy(self) -> None:
        self.assertIn("URL must use HTTPS", catalog_lib.validate_url("http://example.com/project"))

    def test_unrelated_jkindrix_blood_is_rejected(self) -> None:
        errors = catalog_lib.validate_url("https://github.com/jkindrix/blood")
        self.assertTrue(any("unrelated project" in error for error in errors))

    def test_stale_main_deep_link_is_rejected_for_canonical_blood(self) -> None:
        errors = catalog_lib.validate_url("https://github.com/anomalyco/blood/blob/main/docs/guide/README.md")
        self.assertTrue(any("canonical `dev` branch" in error for error in errors))

    def test_github_mirror_hosts_do_not_bypass_repository_policy(self) -> None:
        errors = catalog_lib.validate_url("https://www.github.com/jkindrix/blood")
        self.assertTrue(any("canonical github.com" in error for error in errors))
        self.assertTrue(any("unrelated project" in error for error in errors))
        errors = catalog_lib.validate_url("https://raw.githubusercontent.com/anomalyco/blood/main/docs/guide/README.md")
        self.assertTrue(any("canonical github.com" in error for error in errors))

    def test_sections_must_be_in_required_order(self) -> None:
        data = minimal_readme()
        official = "## Official\n\n- [Official Resource](https://github.com/example/1) - A useful verified description of Official Resource.\n"
        documentation = "## Documentation\n\n- [Documentation Resource](https://github.com/example/2) - A useful verified description of Documentation Resource.\n"
        self.assertIn(official, data)
        self.assertIn(documentation, data)
        reordered = data.replace(official + "\n" + documentation, documentation + "\n" + official, 1)
        _entries, issues = catalog_lib.validate_catalog_text(reordered)
        self.assertTrue(any("out of order" in issue.message for issue in issues))

    def test_duplicate_catalog_heading_is_rejected(self) -> None:
        data = minimal_readme() + "\n## Official\n\n- [Extra](https://github.com/example/extra) - A useful verified description of Extra.\n"
        _entries, issues = catalog_lib.validate_catalog_text(data)
        self.assertTrue(any("duplicated" in issue.message for issue in issues))

    def test_entry_description_must_be_one_sentence_with_final_period(self) -> None:
        row = entry("Bad Description", description="First sentence. Second sentence")
        data = readme_with({"Official": [row]})
        _entries, issues = catalog_lib.validate_catalog_text(data)
        messages = [issue.message for issue in issues]
        self.assertTrue(any("single sentence" in message for message in messages))
        self.assertTrue(any("end with a period" in message for message in messages))

    def test_c1_control_characters_are_rejected_in_entry_text(self) -> None:
        catalog_entry = catalog_lib.CatalogEntry(
            section="Official",
            line_number=1,
            name="Control Description",
            url="https://github.com/example/control",
            description="A useful verified description with a \u0085 control.",
        )
        issues = catalog_lib.validate_entry(catalog_entry)
        self.assertTrue(any("control characters" in issue.message for issue in issues))

    def test_alphabetical_order_detection(self) -> None:
        rows = [entry("Alpha"), entry("beta"), entry("Gamma")]
        entries, issues = catalog_lib.validate_catalog_text(readme_with({"Official": rows}))
        self.assertEqual(issues, [])
        official = [item for item in entries if item.section == "Official"]
        self.assertTrue(catalog_lib.entries_sorted_alphabetically(official))
        reversed_entries = list(reversed(official))
        self.assertFalse(catalog_lib.entries_sorted_alphabetically(reversed_entries))

        reversed_rows = list(reversed(rows))
        _entries, reverse_issues = catalog_lib.validate_catalog_text(readme_with({"Official": reversed_rows}))
        self.assertTrue(any("not alphabetically sorted" in issue.message for issue in reverse_issues))

    def test_changed_entries_detects_addition_modification_and_move(self) -> None:
        base = minimal_readme()
        added = entry("Added Resource")
        head = base.replace("## Documentation\n\n", f"## Documentation\n\n{added}\n", 1)
        changed = catalog_lib.changed_entries(base, head)
        self.assertEqual([item.name for item in changed], ["Added Resource"])

        modified = head.replace("A useful verified description of Added Resource.", "A revised verified description of Added Resource.")
        changed = catalog_lib.changed_entries(head, modified)
        self.assertEqual([item.name for item in changed], ["Added Resource"])

        moved = modified.replace(f"{added}\n", "", 1).replace("## Community\n\n", f"## Community\n\n{added}\n", 1)
        changed = catalog_lib.changed_entries(modified, moved)
        self.assertEqual([item.name for item in changed], ["Added Resource"])
        self.assertEqual(changed[0].section, "Community")


if __name__ == "__main__":
    unittest.main()
