from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_blood_json  # noqa: E402


class GenerateBloodJsonTests(unittest.TestCase):
    def test_repository_catalog_builds_valid_index(self) -> None:
        index = generate_blood_json.build_index((ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(index["name"], "awesome-blood")
        self.assertEqual(index["total"], len(index["resources"]))
        self.assertEqual(index["total"], 36)
        self.assertIn("blood-resource-feed.schema.json", index["$schema"])
        self.assertTrue(any(category["id"] == "cli-tools" for category in index["categories"]))
        self.assertTrue(all(set(resource) >= {"name", "slug", "url", "description", "category", "origin"} for resource in index["resources"]))

    def test_render_is_deterministic_and_matches_tracked_feed(self) -> None:
        markdown = (ROOT / "README.md").read_text(encoding="utf-8")
        rendered = generate_blood_json.render_index(generate_blood_json.build_index(markdown))
        self.assertEqual(rendered, generate_blood_json.render_index(generate_blood_json.build_index(markdown)))
        self.assertEqual((ROOT / "blood.json").read_text(encoding="utf-8"), rendered)

    def test_schema_constraints_match_offline_entry_validation(self) -> None:
        import json

        import catalog_lib

        schema = json.loads((ROOT / "schema/blood-resource-feed.schema.json").read_text(encoding="utf-8"))
        resource = schema["properties"]["resources"]["items"]["properties"]
        self.assertEqual(resource["description"]["maxLength"], catalog_lib.MAX_DESCRIPTION_LENGTH)
        self.assertEqual(resource["description"]["minLength"], catalog_lib.MIN_DESCRIPTION_LENGTH)
        self.assertEqual(resource["name"]["maxLength"], catalog_lib.MAX_NAME_LENGTH)
        self.assertNotIn("subsection", resource)


if __name__ == "__main__":
    unittest.main()
