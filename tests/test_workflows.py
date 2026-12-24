from __future__ import annotations

from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
SHA_PIN_RE = re.compile(r"[0-9a-f]{40}$")
EXPECTED = {
    "catalog-quality.yml",
    "contribution-gate.yml",
    "require-repo-star.yml",
    "audit-links.yml",
    "scan-contributions.yml",
}


def load_workflows() -> dict[str, tuple[object, str]]:
    docs = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        docs[path.name] = (yaml.safe_load(text), text)
    return docs


def walk_steps(document: object):
    if not isinstance(document, dict):
        return
    jobs = document.get("jobs")
    if not isinstance(jobs, dict):
        return
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        for step in steps:
            if isinstance(step, dict):
                yield job_name, step


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.docs = load_workflows()

    def test_expected_workflows_exist_and_parse(self) -> None:
        self.assertEqual(set(self.docs), EXPECTED)
        for name, (document, _text) in self.docs.items():
            with self.subTest(name=name):
                self.assertIsInstance(document, dict)
                self.assertIn("jobs", document)

    def test_every_remote_action_is_full_sha_pinned(self) -> None:
        for name, (document, text) in self.docs.items():
            for job_name, step in walk_steps(document):
                uses = step.get("uses")
                if not isinstance(uses, str) or uses.startswith("./"):
                    continue
                with self.subTest(workflow=name, job=job_name, uses=uses):
                    self.assertIn("@", uses)
                    reference = uses.rsplit("@", 1)[1]
                    self.assertRegex(reference, SHA_PIN_RE)
            raw_uses = [
                line.strip()
                for line in text.splitlines()
                if line.strip().startswith("uses:") and not line.strip().startswith("uses: ./")
            ]
            for line in raw_uses:
                with self.subTest(workflow=name, raw=line):
                    self.assertRegex(line, re.compile(r"@[0-9a-f]{40}\s+#\s+v[0-9]+(?:\.[0-9]+)*"))

    def test_no_repository_secrets_are_referenced(self) -> None:
        for name, (_document, text) in self.docs.items():
            with self.subTest(name=name):
                self.assertNotIn("secrets.", text)
                self.assertNotIn("${{ secrets", text)

    def test_pull_request_target_workflows_have_empty_top_level_permissions(self) -> None:
        for name in ("contribution-gate.yml", "require-repo-star.yml"):
            document, _text = self.docs[name]
            self.assertEqual(document.get("permissions"), {})
            trigger = document.get("on", document.get(True))
            self.assertIn("pull_request_target", trigger)

    def test_pull_request_target_checkouts_are_trusted_and_credentialless(self) -> None:
        for name in ("contribution-gate.yml", "require-repo-star.yml"):
            document, _text = self.docs[name]
            checkout_count = 0
            for job_name, step in walk_steps(document):
                uses = step.get("uses", "")
                if not isinstance(uses, str) or not uses.startswith("actions/checkout@"):
                    continue
                checkout_count += 1
                config = step.get("with")
                with self.subTest(workflow=name, job=job_name):
                    self.assertIsInstance(config, dict)
                    self.assertEqual(config.get("ref"), "${{ github.event.repository.default_branch }}")
                    self.assertIs(config.get("persist-credentials"), False)
            self.assertGreaterEqual(checkout_count, 1)

    def test_pull_request_target_files_do_not_reference_pr_head_checkout_refs(self) -> None:
        # The exact head SHA may be carried as validated inert metadata for a
        # fail-closed status fallback. Checkout trust is enforced structurally
        # above by requiring actions/checkout to use the default branch. What
        # must never appear is a movable contributor-controlled ref.
        forbidden = (
            "github.event.pull_request.head.ref",
            "refs/pull/",
        )
        for name in ("contribution-gate.yml", "require-repo-star.yml"):
            _document, text = self.docs[name]
            for marker in forbidden:
                with self.subTest(workflow=name, marker=marker):
                    self.assertNotIn(marker, text)

    def test_sensitive_permissions_are_job_scoped(self) -> None:
        for name in ("contribution-gate.yml", "require-repo-star.yml"):
            document, text = self.docs[name]
            jobs = document.get("jobs", {})
            self.assertIsInstance(jobs, dict)
            for job_name, job in jobs.items():
                with self.subTest(workflow=name, job=job_name):
                    self.assertIsInstance(job, dict)
                    permissions = job.get("permissions")
                    self.assertIsInstance(permissions, dict)
                    if "statuses" in permissions:
                        self.assertEqual(permissions["statuses"], "write")
                    if name == "require-repo-star.yml":
                        self.assertEqual(permissions.get("contents"), "write")
                        self.assertIn("stargazers API", text)
                    else:
                        self.assertNotEqual(permissions.get("contents"), "write")

    def test_contribution_gate_publisher_can_comment_on_pull_requests(self) -> None:
        document, _text = self.docs["contribution-gate.yml"]
        jobs = document["jobs"]
        self.assertEqual(
            jobs["publish"]["permissions"],
            {"actions": "read", "contents": "read", "pull-requests": "write", "statuses": "write"},
        )
        self.assertEqual(jobs["validate"]["permissions"], {"contents": "read", "pull-requests": "read"})

    def test_catalog_quality_exercises_resource_manifest_spec(self) -> None:
        _document, text = self.docs["catalog-quality.yml"]
        self.assertIn("schema/**", text)
        self.assertIn("docs/**", text)
        self.assertIn("examples/**", text)
        self.assertIn("scripts/validate-resource-manifest.py examples/blood-resource.example.json", text)

    def test_validation_report_schema_is_cross_checked(self) -> None:
        validator = (ROOT / "scripts" / "validate-open-prs.py").read_text(encoding="utf-8")
        publisher = (ROOT / "scripts" / "publish-pr-checks.py").read_text(encoding="utf-8")
        self.assertIn('blood-open-pr-validation.v1', validator)
        self.assertIn('blood-open-pr-validation.v1', publisher)

    def test_dependabot_configuration_parses(self) -> None:
        payload = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
        self.assertEqual(payload.get("version"), 2)
        ecosystems = {item.get("package-ecosystem") for item in payload.get("updates", []) if isinstance(item, dict)}
        self.assertIn("github-actions", ecosystems)
        self.assertIn("pip", ecosystems)

    def test_funding_configuration_is_valid_yaml(self) -> None:
        payload = yaml.safe_load((ROOT / ".github" / "FUNDING.yml").read_text(encoding="utf-8"))
        self.assertEqual(payload, {"github": ["internet-dot"]})


if __name__ == "__main__":
    unittest.main()
