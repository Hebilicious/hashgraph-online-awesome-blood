from __future__ import annotations

import base64
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import github_rest  # noqa: E402


def load_script(module_name: str, filename: str):
    path = ROOT / "scripts" / filename
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


publish = load_script("publish_pr_checks", "publish-pr-checks.py")
star = load_script("require_repo_star", "require-repo-star.py")
open_prs = load_script("validate_open_prs", "validate-open-prs.py")


def result_payload() -> dict[str, object]:
    return {
        "pr_number": 7,
        "author": "octocat",
        "head_sha": "a" * 40,
        "head_repository": "octocat/awesome-blood",
        "state": "failure",
        "failure_reasons": ["line 10: <bad> `finding`\nwith whitespace"],
        "changed_entries": [
            {
                "section": "Official",
                "name": "Example <Resource>",
                "url": "https://github.com/example/resource",
                "line": 10,
            }
        ],
    }


class GitHubRestTests(unittest.TestCase):
    def pull_payload(self) -> dict[str, object]:
        return {
            "number": 7,
            "state": "open",
            "title": "Add resource",
            "user": {"login": "octocat", "type": "User"},
            "head": {"sha": "A" * 40, "repo": {"full_name": "octocat/awesome-blood"}},
            "base": {"sha": "b" * 40},
        }

    def test_parse_pull_request_normalizes_sha_and_author(self) -> None:
        pull = github_rest.parse_pull_request(self.pull_payload())
        self.assertIsNotNone(pull)
        assert pull is not None
        self.assertEqual(pull.head_sha, "a" * 40)
        self.assertFalse(pull.is_automation_author())

    def test_parse_pull_request_rejects_invalid_head_sha(self) -> None:
        payload = self.pull_payload()
        payload["head"]["sha"] = "not-a-sha"  # type: ignore[index]
        with self.assertRaises(github_rest.GitHubApiError):
            github_rest.parse_pull_request(payload)

    def test_repository_path_rejects_non_slug(self) -> None:
        with self.assertRaises(ValueError):
            github_rest.repository_path("bad/repository/extra")

    def test_content_file_uses_exact_sha_and_token(self) -> None:
        encoded = base64.b64encode(b"# README\n").decode("ascii")
        with patch.object(github_rest, "github_api", return_value={"type": "file", "content": encoded}) as api:
            content = github_rest.content_file("owner/repo", "README.md", "a" * 40, "token")
        self.assertEqual(content, "# README\n")
        self.assertEqual(api.call_args.args[1], "token")
        self.assertIn("ref=" + "a" * 40, api.call_args.args[0])


class PublishPrChecksTests(unittest.TestCase):
    def test_valid_result_accepts_trusted_schema_shape(self) -> None:
        result = publish.valid_result(result_payload())
        self.assertEqual(result["pr_number"], 7)
        self.assertEqual(result["head_sha"], "a" * 40)

    def test_valid_result_rejects_bad_sha_and_repository(self) -> None:
        for key, value in (
            ("head_sha", "z" * 40),
            ("head_repository", "not/a/repo"),
        ):
            with self.subTest(key=key):
                payload = result_payload()
                payload[key] = value
                with self.assertRaises(RuntimeError):
                    publish.valid_result(payload)

    def test_clean_text_removes_markup_control_and_backticks(self) -> None:
        cleaned = publish.clean_text("<script> `x`\n\talert(1)</script>", limit=200)
        self.assertNotIn("<", cleaned)
        self.assertNotIn(">", cleaned)
        self.assertNotIn("`", cleaned)
        self.assertNotIn("\n", cleaned)

    def test_comment_body_is_bounded_and_does_not_echo_raw_html(self) -> None:
        result = publish.valid_result(result_payload())
        body = publish.comment_body(result, "owner/awesome-blood", "https://github.com/owner/awesome-blood/actions/runs/123")
        self.assertIn(publish.COMMENT_MARKER, body)
        self.assertIn("failed", body)
        self.assertNotIn("<bad>", body)
        self.assertLessEqual(len(body), publish.MAX_COMMENT_CHARS)

    def test_load_results_rejects_wrong_schema(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text(json.dumps({"schema_version": "other", "results": []}), encoding="utf-8")
            with self.assertRaises(RuntimeError):
                publish.load_results(path)

    def test_status_details_maps_states(self) -> None:
        passing = result_payload() | {"state": "success"}
        self.assertEqual(publish.status_details(publish.valid_result(passing))[0], "success")
        self.assertEqual(publish.status_details(publish.valid_result(result_payload()))[0], "failure")

    def test_missing_report_uses_validated_fail_closed_event_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.json"
            env = {
                "FALLBACK_PR_NUMBER": "7",
                "FALLBACK_HEAD_SHA": "a" * 40,
                "FALLBACK_AUTHOR": "octocat",
                "FALLBACK_HEAD_REPOSITORY": "octocat/awesome-blood",
            }
            with patch.dict(os.environ, env, clear=False):
                results = publish.load_results_or_event_fallback(missing)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["state"], "failure")
        self.assertEqual(results[0]["pr_number"], 7)

    def test_missing_report_without_event_metadata_still_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.json"
            env = {key: "" for key in ("FALLBACK_PR_NUMBER", "FALLBACK_HEAD_SHA", "FALLBACK_AUTHOR", "FALLBACK_HEAD_REPOSITORY")}
            with patch.dict(os.environ, env, clear=False):
                with self.assertRaises(RuntimeError):
                    publish.load_results_or_event_fallback(missing)


class RequireRepoStarTests(unittest.TestCase):
    def test_star_check_result_human_and_bot_paths(self) -> None:
        self.assertEqual(star.star_check_result(True)[0], "success")
        self.assertEqual(star.star_check_result(False)[0], "failure")
        self.assertEqual(star.star_check_result(False, bot_exempt=True)[0], "success")

    def test_repository_stargazers_accepts_plain_and_star_json_shapes(self) -> None:
        values = [
            {"login": "OctoCat"},
            {"user": {"login": "SecondUser"}},
            {"user": {"login": "bad login"}},
        ]
        with patch.object(star, "paginate_list", return_value=values):
            logins = star.repository_stargazers("owner/repo", "token")
        self.assertEqual(logins, frozenset({"octocat", "seconduser"}))

    def test_user_starred_repository_matches_case_insensitively(self) -> None:
        with patch.object(star, "paginate_list", return_value=[{"full_name": "Owner/Repo"}]) as paginate:
            self.assertTrue(star.user_starred_repository("owner/repo", "OctoCat", "token"))
        path = paginate.call_args.args[0]
        self.assertIn("/users/OctoCat/starred?", path)
        self.assertIn("sort=created", path)
        self.assertIn("direction=desc", path)

    def test_star_resolver_uses_repository_list_before_user_fallback(self) -> None:
        resolver = star.StarResolver("owner/repo", "token")
        with (
            patch.object(star, "repository_stargazers", return_value=frozenset({"octocat"})),
            patch.object(star, "user_starred_repository", side_effect=AssertionError("fallback must not be used")),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertTrue(resolver.author_starred("OctoCat"))
            self.assertFalse(resolver.author_starred("other-user"))

    def test_star_resolver_falls_back_when_repository_list_is_restricted(self) -> None:
        resolver = star.StarResolver("owner/repo", "token")
        with (
            patch.object(star, "repository_stargazers", side_effect=github_rest.GitHubApiError("denied", 403)),
            patch.object(star, "user_starred_repository", return_value=True) as user_lookup,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertTrue(resolver.author_starred("OctoCat"))
        user_lookup.assert_called_once_with("owner/repo", "OctoCat", "token")

    def test_bot_only_pull_request_does_not_require_stargazer_listing(self) -> None:
        pull = github_rest.PullRequest(
            number=2,
            title="Bump dependency",
            author_login="dependabot[bot]",
            head_sha="a" * 40,
            base_sha="b" * 40,
            head_repository="owner/repo",
            author_is_bot=True,
        )
        env = {"GITHUB_TOKEN": "token"}
        with (
            patch.object(star, "list_open_pull_requests", return_value=[pull]),
            patch.object(star, "current_status", return_value=None),
            patch.object(star, "repository_stargazers", side_effect=AssertionError("stargazer list must be lazy")),
            patch.dict(os.environ, env, clear=False),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            result = star.main([
                "--repository",
                "owner/repo",
                "--run-url",
                "https://github.com/owner/repo/actions/runs/1",
                "--dry-run",
            ])
        self.assertEqual(result, 0)

    def test_head_recheck_api_error_fails_closed(self) -> None:
        with patch.object(star, "github_api", side_effect=github_rest.GitHubApiError("temporary")):
            with self.assertRaises(github_rest.GitHubApiError):
                star.pull_request_still_current("owner/repo", 7, "a" * 40, "token")


class ValidateOpenPrsTests(unittest.TestCase):
    def test_bounded_failure_collapses_sanitizes_and_limits_text(self) -> None:
        text = open_prs.bounded_failure("  <bad> `line` one\n" + "x" * 1000)
        self.assertNotIn("\n", text)
        self.assertNotIn("<bad>", text)
        self.assertNotIn("`", text)
        self.assertLessEqual(len(text), open_prs.MAX_FAILURE_LENGTH)


    def test_validate_one_pull_requires_generated_feed_match(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        expected_feed = open_prs.render_index(open_prs.build_index(readme))
        pull = github_rest.PullRequest(
            number=7,
            title="Add resource",
            author_login="octocat",
            head_sha="a" * 40,
            base_sha="b" * 40,
            head_repository="octocat/awesome-blood",
        )

        def content(repository: str, path: str, ref: str, token: str) -> str:
            if path == "README.md":
                return readme
            if path == "blood.json":
                return expected_feed
            raise AssertionError(path)

        with patch.object(open_prs, "content_file", side_effect=content):
            result = open_prs.validate_one_pull("owner/awesome-blood", pull, "token")
        self.assertEqual(result["state"], "success")

        def stale_content(repository: str, path: str, ref: str, token: str) -> str:
            return readme if path == "README.md" else "{\"stale\": true}\n"

        with patch.object(open_prs, "content_file", side_effect=stale_content):
            result = open_prs.validate_one_pull("owner/awesome-blood", pull, "token")
        self.assertEqual(result["state"], "failure")
        self.assertTrue(any("blood.json" in reason for reason in result["failure_reasons"]))

    def test_markdown_report_handles_empty_and_failing_results(self) -> None:
        self.assertIn("No matching", open_prs.markdown_report([]))
        report = open_prs.markdown_report([
            {
                "pr_number": 7,
                "state": "failure",
                "failure_reasons": ["one", "two"],
                "changed_entries": [],
            }
        ])
        self.assertIn("PR #7", report)
        self.assertIn("one", report)


if __name__ == "__main__":
    unittest.main()
