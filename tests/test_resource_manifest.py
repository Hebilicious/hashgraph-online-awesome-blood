from __future__ import annotations

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import catalog_lib  # noqa: E402

SPEC = importlib.util.spec_from_file_location("validate_resource_manifest", ROOT / "scripts" / "validate-resource-manifest.py")
validate_resource_manifest = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(validate_resource_manifest)

SCHEMA_PATH = ROOT / "schema" / "blood-resource-v1.0.0.schema.json"
SCHEMA_V11_PATH = ROOT / "schema" / "blood-resource-v1.1.0.schema.json"
EXAMPLE_PATH = ROOT / "examples" / "blood-resource.example.json"


def load_example() -> dict[str, object]:
    return json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))


def minimal_manifest() -> dict[str, object]:
    return {
        "specVersion": "1.0.0",
        "name": "Minimal Package",
        "kind": "package",
        "summary": "A concise factual description of the package.",
        "url": "https://github.com/example/minimal-package",
    }


class ResourceManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.schema_v11 = json.loads(SCHEMA_V11_PATH.read_text(encoding="utf-8"))

    def issues(self, document: object) -> list[str]:
        version = document.get("specVersion") if isinstance(document, dict) else None
        schema = self.schema_v11 if version == "1.1.0" else self.schema
        return validate_resource_manifest.validate_manifest(document, schema)

    def test_example_manifest_is_valid(self) -> None:
        self.assertEqual(self.issues(load_example()), [])

    def test_minimal_manifest_is_valid(self) -> None:
        self.assertEqual(self.issues(minimal_manifest()), [])

    def test_cli_accepts_repository_example(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(validate_resource_manifest.main([str(EXAMPLE_PATH)]), 0)

    def test_cli_rejects_invalid_json(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "blood-resource.json"
            path.write_text("{not json", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(validate_resource_manifest.main([str(path)]), 1)

    def test_cli_rejects_utf8_bom_with_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "blood-resource.json"
            path.write_bytes(b"\xef\xbb\xbf" + json.dumps(minimal_manifest()).encode("utf-8"))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                self.assertEqual(validate_resource_manifest.main([str(path)]), 1)
            self.assertIn("byte-order mark", stderr.getvalue())

    def test_documentation_json_snippets_stay_valid(self) -> None:
        text = (ROOT / "docs" / "resource-manifest.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```json\n(.*?)\n```", text, flags=re.DOTALL)
        self.assertGreaterEqual(len(blocks), 2)
        documented_minimal = json.loads(blocks[0])
        self.assertEqual(self.issues(documented_minimal), [])
        usage_wrapper = json.loads(blocks[1])
        candidate = minimal_manifest()
        candidate["usage"] = usage_wrapper["usage"]
        self.assertEqual(self.issues(candidate), [])

    def test_required_fields_and_closed_shape_are_enforced(self) -> None:
        missing = minimal_manifest()
        missing.pop("name")
        self.assertTrue(any("required property" in issue for issue in self.issues(missing)))

        extra = minimal_manifest()
        extra["trustScore"] = 99
        self.assertTrue(any("Additional properties" in issue for issue in self.issues(extra)))

    def test_schema_is_closed_and_has_no_trust_or_scan_verdict_fields(self) -> None:
        self.assertIs(self.schema.get("additionalProperties"), False)
        properties = set(self.schema.get("properties", {}))
        self.assertNotIn("trustScore", properties)
        self.assertNotIn("scanVerdict", properties)
        self.assertNotIn("ownerVerified", properties)
        self.assertNotIn("rank", properties)
        self.assertEqual(self.schema.get("$id"), "https://raw.githubusercontent.com/hashgraph-online/awesome-blood/main/schema/blood-resource-v1.0.0.schema.json")
        self.assertEqual(self.schema_v11.get("$id"), "https://raw.githubusercontent.com/hashgraph-online/awesome-blood/main/schema/blood-resource-v1.1.0.schema.json")
        self.assertIs(self.schema_v11.get("additionalProperties"), False)
        for field in ("trustScore", "scanVerdict", "ownerVerified", "rank"):
            self.assertNotIn(field, set(self.schema_v11.get("properties", {})))

    def test_schema_limits_match_catalog_text_limits(self) -> None:
        properties = self.schema["properties"]
        self.assertEqual(properties["name"]["maxLength"], catalog_lib.MAX_NAME_LENGTH)
        self.assertEqual(properties["summary"]["minLength"], catalog_lib.MIN_DESCRIPTION_LENGTH)
        self.assertEqual(properties["summary"]["maxLength"], catalog_lib.MAX_DESCRIPTION_LENGTH)

    def test_summary_must_be_one_sentence_with_final_period(self) -> None:
        candidate = minimal_manifest()
        candidate["summary"] = "First sentence. Second sentence."
        self.assertTrue(any("single sentence" in issue for issue in self.issues(candidate)))

        candidate = minimal_manifest()
        candidate["summary"] = "A concise factual description of the package"
        messages = self.issues(candidate)
        self.assertTrue(any("must end with a period" in issue for issue in messages))

    def test_url_policy_rejects_http_tracking_and_noncanonical_hosts(self) -> None:
        for url, expected in (
            ("http://github.com/example/project", "URL must use HTTPS"),
            ("https://github.com/example/project?utm_source=x", "tracking"),
            ("https://raw.githubusercontent.com/example/project/main/file.md", "canonical github.com"),
            ("https://github.com/anomalyco/blood/blob/main/docs/guide/README.md", "canonical `dev` branch"),
        ):
            with self.subTest(url=url):
                candidate = minimal_manifest()
                candidate["url"] = url
                self.assertTrue(any(expected in issue for issue in self.issues(candidate)))

    def test_nested_urls_are_checked_with_catalog_policy(self) -> None:
        candidate = minimal_manifest()
        candidate["repository"] = {"type": "git", "url": "https://bit.ly/project"}
        candidate["links"] = [{"label": "Source", "url": "https://127.0.0.1/project", "kind": "source"}]
        messages = self.issues(candidate)
        self.assertTrue(any("$.repository.url" in issue and "shorteners" in issue for issue in messages))
        self.assertTrue(any("$.links[0].url" in issue and "IP address" in issue for issue in messages))

    def test_duplicate_link_urls_are_rejected(self) -> None:
        candidate = minimal_manifest()
        candidate["links"] = [
            {"label": "Source", "url": "https://github.com/example/project", "kind": "source"},
            {"label": "Mirror", "url": "https://github.com/example/project/", "kind": "other"},
        ]
        self.assertTrue(any("duplicates" in issue for issue in self.issues(candidate)))

    def test_blood_version_range_must_be_ordered(self) -> None:
        candidate = minimal_manifest()
        candidate["blood"] = {"minVersion": "0.1.0", "maxVersion": "0.0.20"}
        self.assertTrue(any("must not be greater" in issue for issue in self.issues(candidate)))

    def test_versions_use_semver_shape(self) -> None:
        candidate = minimal_manifest()
        candidate["version"] = "0.1"
        self.assertTrue(any("version" in issue for issue in self.issues(candidate)))

        candidate = minimal_manifest()
        candidate["version"] = "0.1.0-rc.1+build.7"
        self.assertEqual(self.issues(candidate), [])

    def test_duplicate_maintainers_are_rejected_case_insensitively(self) -> None:
        candidate = minimal_manifest()
        candidate["maintainers"] = [{"github": "Example"}, {"github": "example"}]
        self.assertTrue(any("duplicates" in issue for issue in self.issues(candidate)))

    def test_github_logins_reject_edge_and_consecutive_hyphens(self) -> None:
        for login in ("bad-login-", "-bad-login", "bad--login", "x" * 40):
            with self.subTest(login=login):
                candidate = minimal_manifest()
                candidate["maintainers"] = [{"github": login}]
                self.assertTrue(any("github" in issue for issue in self.issues(candidate)))
        candidate = minimal_manifest()
        candidate["maintainers"] = [{"github": "dependabot[bot]"}, {"github": "good-login"}]
        self.assertEqual(self.issues(candidate), [])

    def test_c1_control_characters_are_rejected(self) -> None:
        candidate = minimal_manifest()
        candidate["summary"] = "A concise factual description with a \u0085 control."
        self.assertTrue(any("summary" in issue for issue in self.issues(candidate)))

    def test_surrounding_whitespace_is_rejected_in_nested_text(self) -> None:
        candidate = minimal_manifest()
        candidate["safety"] = {"notes": ["  Blood and this package are experimental.  "]}
        self.assertTrue(any("$.safety.notes[0]" in issue for issue in self.issues(candidate)))

    def test_copyable_commands_omit_shell_prompts(self) -> None:
        candidate = minimal_manifest()
        candidate["usage"] = {"commands": [{"label": "Install", "command": "$ blood pkg add example"}]}
        self.assertTrue(any("shell prompt" in issue for issue in self.issues(candidate)))

    def test_non_object_json_is_rejected(self) -> None:
        self.assertTrue(self.issues(["not", "an", "object"]))

    def test_spec_version_is_closed(self) -> None:
        candidate = minimal_manifest()
        candidate["specVersion"] = "2.0.0"
        self.assertTrue(any("specVersion" in issue for issue in self.issues(candidate)))

    def test_schema_reference_must_be_canonical_when_present(self) -> None:
        canonical = "https://raw.githubusercontent.com/hashgraph-online/awesome-blood/main/schema/blood-resource-v1.0.0.schema.json"
        self.assertEqual(self.schema["properties"]["$schema"]["const"], canonical)
        candidate = minimal_manifest()
        candidate["$schema"] = "https://example.com/custom.schema.json"
        self.assertTrue(any(canonical in issue or "canonical schema URL" in issue for issue in self.issues(candidate)))

    def test_single_line_commands_reject_newlines(self) -> None:
        candidate = minimal_manifest()
        candidate["usage"] = {"commands": [{"label": "Install", "command": "blood pkg add example\nblood test"}]}
        self.assertTrue(any("command" in issue for issue in self.issues(candidate)))


    def v11_manifest(self) -> dict[str, object]:
        candidate = minimal_manifest()
        candidate["specVersion"] = "1.1.0"
        return candidate

    def test_v11_icon_and_screenshots_are_accepted(self) -> None:
        candidate = self.v11_manifest()
        candidate["icon"] = "https://raw.githubusercontent.com/example/minimal-package/main/assets/icon.svg"
        candidate["screenshots"] = [
            {
                "url": "https://raw.githubusercontent.com/example/minimal-package/main/assets/shot.png",
                "alt": "Terminal output of the package running its example command.",
            }
        ]
        self.assertEqual(self.issues(candidate), [])

    def test_icon_extension_must_be_renderable(self) -> None:
        candidate = self.v11_manifest()
        candidate["icon"] = "https://example.com/assets/icon"
        self.assertTrue(any("$.icon" in issue and "extension" in issue.lower() or ".svg" in issue for issue in self.issues(candidate)))

    def test_media_urls_allow_raw_hosts_but_still_require_https(self) -> None:
        candidate = self.v11_manifest()
        candidate["icon"] = "http://raw.githubusercontent.com/example/minimal-package/main/icon.svg"
        self.assertTrue(any("HTTPS" in issue for issue in self.issues(candidate)))

        candidate = self.v11_manifest()
        candidate["icon"] = "https://raw.githubusercontent.com/example/minimal-package/main/icon.svg"
        self.assertEqual([issue for issue in self.issues(candidate) if "$.icon" in issue], [])

    def test_screenshot_urls_must_not_repeat(self) -> None:
        shot = {
            "url": "https://raw.githubusercontent.com/example/minimal-package/main/shot.png",
            "alt": "Terminal output of the package running its example command.",
        }
        candidate = self.v11_manifest()
        candidate["screenshots"] = [shot, dict(shot)]
        self.assertTrue(any("duplicates" in issue for issue in self.issues(candidate)))

    def test_v10_manifest_rejects_media_fields_under_v10_schema(self) -> None:
        candidate = minimal_manifest()
        candidate["icon"] = "https://raw.githubusercontent.com/example/minimal-package/main/icon.svg"
        self.assertTrue(any("Additional properties" in issue for issue in self.issues(candidate)))

    def test_cli_selects_schema_by_spec_version(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "blood-resource.json"
            path.write_text(json.dumps(load_example()), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(validate_resource_manifest.main([str(path)]), 0)



if __name__ == "__main__":
    unittest.main()