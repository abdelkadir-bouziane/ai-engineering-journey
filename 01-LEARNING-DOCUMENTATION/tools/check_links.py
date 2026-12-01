#!/usr/bin/env python3
"""Check links in the learning library.

Two modes:

* ``internal`` (default): finds every relative Markdown link in the given
  folder and reports links whose target file or folder does not exist.
  Anchors (``#section``) are checked against the headings of the target file.
* ``external``: sends an HTTP request to every ``http(s)://`` URL found in the
  given Markdown files and reports the status code and final (redirected) URL.

Only the Python standard library is used, so the script runs anywhere::

    python3 check_links.py internal ../AI-ENGINEERING-MASTER-PROGRAM
    python3 check_links.py external ../AI-ENGINEERING-MASTER-PROGRAM/RESOURCES.md
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
URL_PATTERN = re.compile(r"https?://[^\s)>\]\"'`]+")
FENCE_PATTERN = re.compile(r"^\s*(```|~~~)")
HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
INLINE_CODE = re.compile(r"`[^`]*`")
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) learning-library-link-checker/1.0"


@dataclass(frozen=True)
class LinkProblem:
    source: Path
    line: int
    target: str
    reason: str


def iter_markdown_lines(path: Path):
    """Yield (line_number, line) pairs, skipping fenced code blocks."""
    in_fence = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if FENCE_PATTERN.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield number, line


def github_slug(heading: str) -> str:
    """Approximate the anchor slug GitHub and VS Code generate for a heading."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = unicodedata.normalize("NFKD", text).lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors_in(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in iter_markdown_lines(path):
        match = HEADING_PATTERN.match(line)
        if not match:
            continue
        slug = github_slug(match.group(2))
        seen = counts.get(slug, 0)
        anchors.add(slug if seen == 0 else f"{slug}-{seen}")
        counts[slug] = seen + 1
    return anchors


def check_internal(root: Path) -> list[LinkProblem]:
    problems: list[LinkProblem] = []
    files = [root] if root.is_file() else sorted(root.rglob("*.md"))
    # Templates contain placeholder links on purpose; skip them.
    files = [f for f in files if not f.name.endswith("-TEMPLATE.md")]
    for md_file in files:
        for number, line in iter_markdown_lines(md_file):
            for raw_target in LINK_PATTERN.findall(INLINE_CODE.sub("", line)):
                if raw_target.startswith(("http://", "https://", "mailto:")):
                    continue
                target, _, anchor = raw_target.partition("#")
                resolved = (md_file.parent / target).resolve() if target else md_file
                if not resolved.exists():
                    problems.append(LinkProblem(md_file, number, raw_target, "missing target"))
                    continue
                if anchor and resolved.is_file() and resolved.suffix == ".md":
                    if anchor not in anchors_in(resolved):
                        problems.append(LinkProblem(md_file, number, raw_target, "missing anchor"))
    return problems


def fetch_status(url: str) -> tuple[str, str, str]:
    """Return (url, status, final_url). Tries HEAD first, then GET."""
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return url, str(response.status), response.geturl()
        except urllib.error.HTTPError as error:
            if method == "HEAD" and error.code in (403, 404, 405, 429, 501):
                continue  # Some servers reject HEAD but accept GET.
            return url, str(error.code), url
        except Exception as error:  # noqa: BLE001 - report any network failure.
            if method == "HEAD":
                continue
            return url, f"ERROR {type(error).__name__}", url
    return url, "UNKNOWN", url


def check_external(paths: list[Path]) -> int:
    urls: set[str] = set()
    for path in paths:
        files = sorted(path.rglob("*.md")) if path.is_dir() else [path]
        for md_file in files:
            for _, line in iter_markdown_lines(md_file):
                urls.update(u.rstrip(".,;:") for u in URL_PATTERN.findall(INLINE_CODE.sub("", line)))
    failures = 0
    with ThreadPoolExecutor(max_workers=12) as pool:
        for url, status, final in sorted(pool.map(fetch_status, sorted(urls))):
            ok = status.startswith(("2", "3"))
            failures += 0 if ok else 1
            redirect = f"  ->  {final}" if final.rstrip("/") != url.rstrip("/") else ""
            print(f"{'OK  ' if ok else 'FAIL'} {status:>6}  {url}{redirect}")
    print(f"\nChecked {len(urls)} URLs, {failures} not OK.")
    print("Note: some sites (for example OpenAI and Medium) block automated requests with 403.")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["internal", "external"])
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()

    if args.mode == "external":
        return 1 if check_external(args.paths) else 0

    problems: list[LinkProblem] = []
    for path in args.paths:
        problems.extend(check_internal(path))
    for problem in problems:
        print(f"{problem.source}:{problem.line}: {problem.reason}: {problem.target}")
    print(f"\n{len(problems)} broken internal link(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
