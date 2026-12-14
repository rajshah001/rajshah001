"""Unit tests for scripts/check_readme.py (standard library only)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_readme  # noqa: E402


class FakeResponse:
    def __init__(self, status: int = 200) -> None:
        self.status = status

    def getcode(self) -> int:
        return self.status

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class CheckReadmeTests(unittest.TestCase):
    def test_extract_urls_deduplicates_and_strips_trailing_punctuation(self) -> None:
        md = (
            "Visit [GitHub](https://github.com/rajshah001), "
            "https://www.linkedin.com/in/rajshah001. "
            "Duplicate: https://github.com/rajshah001"
        )
        self.assertEqual(
            check_readme.extract_urls(md),
            [
                "https://github.com/rajshah001",
                "https://www.linkedin.com/in/rajshah001",
            ],
        )

    def test_find_raw_html_ignores_code_and_detects_tags(self) -> None:
        clean = "Inline `<div>` and fenced:\n```html\n<p>ok</p>\n```\n"
        self.assertEqual(check_readme.find_raw_html(clean), [])

        dirty = "Hello <br> world <!-- comment -->"
        self.assertEqual(check_readme.find_raw_html(dirty), ["<br>", "<!-- comment -->"])

    def test_check_github_pr_url_uses_gh_api_and_pr_view(self) -> None:
        calls: list[list[str]] = []

        def fake_run_gh(args):
            calls.append(list(args))
            if args[0] == "api":
                return 0, "prowler-cloud/prowler", ""
            return 0, json.dumps({"state": "OPEN", "url": "https://github.com/prowler-cloud/prowler/pull/13789"}), ""

        with mock.patch.object(check_readme, "run_gh", side_effect=fake_run_gh):
            result = check_readme.check_github_url(
                "https://github.com/prowler-cloud/prowler/pull/13789"
            )

        self.assertIsNotNone(result)
        assert result is not None
        self.assertTrue(result.ok)
        self.assertEqual(
            calls,
            [
                ["api", "repos/prowler-cloud/prowler", "--jq", ".full_name"],
                ["pr", "view", "13789", "-R", "prowler-cloud/prowler", "--json", "state,url"],
            ],
        )

    def test_check_github_repo_404_fails(self) -> None:
        with mock.patch.object(check_readme, "run_gh", return_value=(1, "", "HTTP 404")):
            result = check_readme.check_github_url("https://github.com/rajshah001/nonexistent")

        self.assertIsNotNone(result)
        assert result is not None
        self.assertFalse(result.ok)

    def test_check_github_user_url_uses_gh_api(self) -> None:
        with mock.patch.object(check_readme, "run_gh", return_value=(0, "rajshah001", "")):
            result = check_readme.check_github_url("https://github.com/rajshah001")

        self.assertIsNotNone(result)
        assert result is not None
        self.assertTrue(result.ok)
        self.assertIn("rajshah001", result.detail)

    def test_check_http_url_passes_on_200_and_fails_on_404(self) -> None:
        with mock.patch.object(
            check_readme.urllib.request, "urlopen", return_value=FakeResponse(200)
        ):
            ok_res = check_readme.check_http_url("https://example.com")
        self.assertTrue(ok_res.ok)

        err_404 = urllib.error.HTTPError(
            "https://example.com/missing", 404, "Not Found", {}, io.BytesIO()
        )
        with mock.patch.object(check_readme.urllib.request, "urlopen", side_effect=err_404):
            fail_res = check_readme.check_http_url("https://example.com/missing")
        self.assertFalse(fail_res.ok)
        self.assertIn("404", fail_res.detail)

    def test_check_http_url_linkedin_999_default_vs_strict(self) -> None:
        err_999 = urllib.error.HTTPError(
            "https://www.linkedin.com/in/rajshah001", 999, "Request Denied", {}, io.BytesIO()
        )
        with mock.patch.object(check_readme.urllib.request, "urlopen", side_effect=err_999):
            default_res = check_readme.check_http_url("https://www.linkedin.com/in/rajshah001")
            strict_res = check_readme.check_http_url(
                "https://www.linkedin.com/in/rajshah001", strict_linkedin=True
            )
        self.assertTrue(default_res.ok)
        self.assertFalse(strict_res.ok)

    def test_validate_readme_enforces_line_limit_and_no_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "README.md"
            sample.write_text("# Test\n\n<p>html</p>\nhttps://example.com\n", encoding="utf-8")
            results = check_readme.validate_readme(sample, max_lines=2, skip_network=True)

        by_target = {r.target: r for r in results}
        self.assertFalse(by_target[f"{sample} line count"].ok)
        self.assertFalse(by_target[f"{sample} raw HTML"].ok)

    def test_run_gh_handles_missing_binary(self) -> None:
        with mock.patch.object(
            check_readme.subprocess, "run", side_effect=FileNotFoundError("gh")
        ):
            rc, out, err = check_readme.run_gh(["--version"])
        self.assertEqual(rc, 127)
        self.assertEqual(out, "")
        self.assertIn("gh CLI not found", err)


if __name__ == "__main__":
    unittest.main()
