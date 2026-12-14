#!/usr/bin/env python3
"""Validate links, raw HTML usage, and line count in a Markdown README.

Standard library only. GitHub repository, pull request, and profile URLs are
verified with the GitHub CLI (`gh api` / `gh pr view`); all other HTTP(S) URLs
are verified with `urllib` using a browser User-Agent.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

BROWSER_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

RESERVED_GITHUB_PATHS = frozenset(
    {
        "about",
        "collections",
        "contact",
        "enterprise",
        "events",
        "explore",
        "features",
        "issues",
        "login",
        "marketplace",
        "new",
        "notifications",
        "orgs",
        "pricing",
        "pulls",
        "search",
        "security",
        "settings",
        "signup",
        "sponsors",
        "team",
        "topics",
        "trending",
    }
)

URL_PATTERN = re.compile(r"https?://[^\s<>)\"'\]]+")
FENCED_CODE_PATTERN = re.compile(r"(?m)^```.*?^```[ \t]*$", re.DOTALL)
INLINE_CODE_PATTERN = re.compile(r"`[^`\n]+`")
RAW_HTML_PATTERN = re.compile(
    r"<!--[\s\S]*?-->|</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?>"
)


@dataclass(frozen=True)
class CheckResult:
    target: str
    ok: bool
    detail: str


def extract_urls(markdown_text: str) -> list[str]:
    """Extract unique HTTP(S) URLs from Markdown while preserving order."""
    seen: set[str] = set()
    urls: list[str] = []
    for match in URL_PATTERN.finditer(markdown_text):
        url = match.group(0).rstrip(".,;:!?")
        if url and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def find_raw_html(markdown_text: str) -> list[str]:
    """Return any raw HTML tags or comments found outside code blocks/spans."""
    stripped = FENCED_CODE_PATTERN.sub("", markdown_text)
    stripped = INLINE_CODE_PATTERN.sub("", stripped)
    return [m.group(0) for m in RAW_HTML_PATTERN.finditer(stripped)]


def run_gh(args: Sequence[str]) -> tuple[int, str, str]:
    """Execute a `gh` subcommand and return (returncode, stdout, stderr)."""
    try:
        proc = subprocess.run(
            ["gh", *args],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return 127, "", "gh CLI not found in PATH"
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def check_github_url(url: str) -> CheckResult | None:
    """Validate GitHub PR, repo, or user profile URLs via `gh`.

    Returns None when the URL does not match a known GitHub API resource shape
    so the caller can fall back to HTTP checking.
    """
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in {"github.com", "www.github.com"}:
        return None

    parts = [segment for segment in parsed.path.split("/") if segment]
    if not parts or parts[0].lower() in RESERVED_GITHUB_PATHS:
        return None

    if len(parts) == 1:
        username = parts[0]
        rc, out, err = run_gh(["api", f"users/{username}", "--jq", ".login"])
        if rc != 0 or not out:
            return CheckResult(url, False, f"gh api users/{username} failed: {err or out}")
        return CheckResult(url, True, f"gh api user={out}")

    owner, repo = parts[0], parts[1]

    if len(parts) == 2:
        rc, out, err = run_gh(["api", f"repos/{owner}/{repo}", "--jq", ".full_name"])
        if rc != 0 or not out:
            return CheckResult(url, False, f"gh api repos/{owner}/{repo} failed: {err or out}")
        return CheckResult(url, True, f"gh api repo={out}")

    if len(parts) == 4 and parts[2] == "pull" and parts[3].isdigit():
        pr_number = parts[3]
        rc_repo, out_repo, err_repo = run_gh(
            ["api", f"repos/{owner}/{repo}", "--jq", ".full_name"]
        )
        if rc_repo != 0 or not out_repo:
            return CheckResult(
                url,
                False,
                f"gh api repos/{owner}/{repo} failed: {err_repo or out_repo}",
            )

        rc_pr, out_pr, err_pr = run_gh(
            ["pr", "view", pr_number, "-R", f"{owner}/{repo}", "--json", "state,url"]
        )
        if rc_pr != 0 or not out_pr:
            return CheckResult(
                url,
                False,
                f"gh pr view {pr_number} -R {owner}/{repo} failed: {err_pr or out_pr}",
            )
        try:
            payload = json.loads(out_pr)
        except json.JSONDecodeError as exc:
            return CheckResult(url, False, f"invalid JSON from gh pr view: {exc}")

        state = payload.get("state")
        pr_url = payload.get("url")
        if not state or not pr_url:
            return CheckResult(url, False, f"incomplete PR metadata: {payload}")
        return CheckResult(url, True, f"gh pr repo={out_repo} state={state}")

    return None


def check_http_url(url: str, *, strict_linkedin: bool = False, timeout: int = 15) -> CheckResult:
    """Validate a non-API HTTP(S) URL with urllib and a browser User-Agent."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": BROWSER_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            status = getattr(response, "status", response.getcode())
            if status == 200:
                return CheckResult(url, True, f"HTTP {status}")
            return CheckResult(url, False, f"unexpected HTTP {status}")
    except urllib.error.HTTPError as exc:
        if exc.code == 999 and host in {"linkedin.com", "www.linkedin.com"} and not strict_linkedin:
            return CheckResult(
                url,
                True,
                "HTTP 999 (LinkedIn anti-bot response on datacenter IP; use --strict-linkedin to fail)",
            )
        return CheckResult(url, False, f"HTTP {exc.code}")
    except urllib.error.URLError as exc:
        return CheckResult(url, False, f"URLError: {exc.reason}")
    except OSError as exc:
        return CheckResult(url, False, f"network error: {exc}")


def check_url(url: str, *, strict_linkedin: bool = False) -> CheckResult:
    """Validate a single URL using GitHub CLI when applicable, else urllib."""
    gh_result = check_github_url(url)
    if gh_result is not None:
        return gh_result
    return check_http_url(url, strict_linkedin=strict_linkedin)


def validate_readme(
    readme_path: Path,
    *,
    max_lines: int = 80,
    strict_linkedin: bool = False,
    skip_network: bool = False,
) -> list[CheckResult]:
    """Run structural and URL checks on a Markdown README file."""
    text = readme_path.read_text(encoding="utf-8")
    results: list[CheckResult] = []

    line_count = len(text.splitlines())
    if max_lines > 0:
        results.append(
            CheckResult(
                f"{readme_path} line count",
                line_count <= max_lines,
                f"{line_count} lines (limit: {max_lines})",
            )
        )

    html_matches = find_raw_html(text)
    results.append(
        CheckResult(
            f"{readme_path} raw HTML",
            len(html_matches) == 0,
            "none found" if not html_matches else f"found raw HTML: {html_matches[:3]}",
        )
    )

    urls = extract_urls(text)
    if not urls:
        results.append(CheckResult(f"{readme_path} URLs", False, "no HTTP(S) URLs found"))
        return results

    if not skip_network:
        for url in urls:
            results.append(check_url(url, strict_linkedin=strict_linkedin))

    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate links, raw HTML usage, and line count in README.md."
    )
    parser.add_argument(
        "readme",
        nargs="?",
        default="README.md",
        help="Path to the Markdown README file to validate (default: README.md).",
    )
    parser.add_argument(
        "--max-lines",
        type=int,
        default=80,
        help="Maximum allowed line count (default: 80; pass 0 to disable).",
    )
    parser.add_argument(
        "--strict-linkedin",
        action="store_true",
        help="Fail if linkedin.com returns HTTP 999 instead of HTTP 200.",
    )
    parser.add_argument(
        "--skip-network",
        action="store_true",
        help="Skip live URL checks and run only local structural checks.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    readme_path = Path(args.readme)
    if not readme_path.is_file():
        print(f"FAIL  {readme_path}: file not found", file=sys.stderr)
        return 1

    results = validate_readme(
        readme_path,
        max_lines=args.max_lines,
        strict_linkedin=args.strict_linkedin,
        skip_network=args.skip_network,
    )

    failures = 0
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        print(f"{status:4s}  {result.target} ({result.detail})")
        if not result.ok:
            failures += 1

    if failures:
        print(f"\nValidation failed: {failures} check(s) failed.", file=sys.stderr)
        return 1

    print(f"\nValidation passed: {len(results)} check(s) succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
