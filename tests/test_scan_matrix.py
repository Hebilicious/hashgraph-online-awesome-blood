"""Offline tests for scan-matrix extraction in validate-contribution."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(REPO / "scripts"))


class ScanMatrixTests(unittest.TestCase):
    def run_validator(self, base: str, head: str) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            # build a tiny git repo with base/head README states
            subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
            (tmp_path / "README.md").write_text(base, encoding="utf-8")
            subprocess.run(["git", "-C", str(tmp_path), "add", "README.md"], check=True)
            import os
            env = dict(os.environ)
            env.update({
                # The machine-level git identity hook requires commits to use
                # the active GitHub account identity, even in scratch repos.
                "GIT_AUTHOR_NAME": "Michael Kantor",
                "GIT_AUTHOR_EMAIL": "6068672+kantorcodes@users.noreply.github.com",
                "GIT_COMMITTER_NAME": "Michael Kantor",
                "GIT_COMMITTER_EMAIL": "6068672+kantorcodes@users.noreply.github.com",
            })
            subprocess.run(
                ["git", "-C", str(tmp_path), "commit", "-qm", "base"],
                check=True, env=env,
            )
            (tmp_path / "README.md").write_text(head, encoding="utf-8")
            out = tmp_path / "out.json"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO / "scripts" / "validate-contribution.py"),
                    "--readme", str(tmp_path / "README.md"),
                    "--base-ref", "HEAD",
                    "--output-json", str(out),
                ],
                cwd=tmp_path,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
            return json.loads(out.read_text(encoding="utf-8"))

    def catalog(self, extra_lines: str) -> str:
        # Build on the real README so every mandatory section stays intact;
        # the fixture entry is appended at the end of the Packages section,
        # which keeps it alphabetically placed (fixture names start with "z"),
        # the diff minimal, and ordering deterministic.
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        if not extra_lines:
            return readme
        marker = "## Standard Library & Packages\n"
        start = readme.index(marker) + len(marker)
        next_section = readme.index("\n## ", start)
        block = readme[start:next_section].rstrip("\n")
        return readme[:start] + block + "\n" + extra_lines + readme[next_section:]

    def test_github_entries_enter_scan_matrix(self) -> None:
        base = self.catalog("")
        head = self.catalog("- [zeta-scan-fixture](https://github.com/b/zeta-scan-fixture) - a fixture package used to exercise scan matrix extraction.\n")
        result = self.run_validator(base, head)
        self.assertEqual(result["scan_matrix"], [{"owner": "b", "repo": "zeta-scan-fixture", "name": "zeta-scan-fixture"}])

    def test_non_github_entries_are_not_scanned(self) -> None:
        base = self.catalog("")
        head = self.catalog("- [zeta-docs-fixture](https://example.com/docs) - a fixture documentation link for scan matrix exclusion tests.\n")
        result = self.run_validator(base, head)
        self.assertEqual(result["scan_matrix"], [])

    def test_unchanged_entries_produce_empty_matrix(self) -> None:
        base = self.catalog("")
        result = self.run_validator(base, base)
        self.assertEqual(result["scan_matrix"], [])
