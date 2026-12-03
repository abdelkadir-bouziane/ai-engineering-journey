#!/usr/bin/env python3
"""Build the theory ebook (EPUB 3) from the Markdown sources.

The reading order and metadata come from ``../book.toml``. The script:

1. assembles front matter, the six parts (each with an introduction and its
   chapters) and the back matter into one Markdown document;
2. shifts chapter headings down one level so that parts are level 1,
   chapters level 2 and sections level 3 in the table of contents;
3. calls pandoc to produce a reflowable EPUB 3 with a cover, a navigation
   document and a visible table of contents;
4. optionally runs EPUBCheck.

With ``--lang ar``, it builds the Arabic edition from
``../translations/<lang>/``: translated sources with the same relative paths,
translated titles and metadata from ``translations/<lang>/book.toml``, and a
right-to-left layout (``assets/kindle-rtl.css``).

Requirements: Python 3.11+ and pandoc 3.x. Pandoc can come from your system
package manager or from ``pip install pypandoc-binary``. EPUBCheck needs Java.

Examples::

    python3 build_epub.py                       # full book, fails if a chapter is missing
    python3 build_epub.py --allow-missing       # preview build, skips unwritten chapters
    python3 build_epub.py --parts 1 --output /tmp/part1.epub
    python3 build_epub.py --epubcheck ~/tools/epubcheck.jar --java ~/tools/jre/bin/java
    python3 build_epub.py --lang ar --allow-missing   # Arabic edition (right to left)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = ("en", "ar")
FENCE = re.compile(r"^\s*(```|~~~)")
ATX_HEADING = re.compile(r"^(#{1,5})(\s)")
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def find_pandoc() -> str:
    """Return a pandoc executable from PATH or from the pypandoc-binary package."""
    found = shutil.which("pandoc")
    if found:
        return found
    try:
        import pypandoc  # type: ignore[import-not-found]

        return pypandoc.get_pandoc_path()
    except (ImportError, OSError):
        sys.exit("pandoc not found. Install it (apt install pandoc) or run: pip install pypandoc-binary")


def shift_headings(markdown: str, levels: int = 1) -> str:
    """Add `levels` hashes to every ATX heading outside fenced code blocks."""
    output: list[str] = []
    in_fence = False
    for line in markdown.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence and ATX_HEADING.match(line):
            line = "#" * levels + line
        output.append(line)
    return "\n".join(output)


def demote_subheadings(markdown: str) -> str:
    """Shift level-2+ headings down one level, keeping the level-1 title.

    Front and back matter (introduction, glossary, references) have a level-1
    title and level-2 sections. Because the EPUB is split into files at level 2
    (one file per chapter), their sections would otherwise each start on a new
    page. Demoting them keeps each front or back matter file in one piece.
    """
    output: list[str] = []
    in_fence = False
    for line in markdown.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence and re.match(r"^#{2,5}\s", line):
            line = "#" + line
        output.append(line)
    return "\n".join(output)


def read_source(relative: str, root: Path = SOURCE_ROOT) -> str:
    path = root / relative
    text = path.read_text(encoding="utf-8").strip()
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).strip()


def assemble(book: dict, parts_filter: set[int] | None, allow_missing: bool) -> tuple[str, list[str]]:
    """Return the assembled Markdown and the list of skipped (missing) files."""
    blocks: list[str] = []
    skipped: list[str] = []
    root: Path = book["content_root"]

    def include(relative: str, shift: int = 0, matter: bool = False) -> None:
        if not (root / relative).exists():
            if not allow_missing:
                sys.exit(f"Missing source file: {relative} (use --allow-missing for a preview build)")
            skipped.append(relative)
            return
        text = read_source(relative, root)
        if matter:
            text = demote_subheadings(text)
        blocks.append(shift_headings(text, shift) if shift else text)

    for relative in book["front_matter"]:
        include(relative, matter=True)

    for part in book["parts"]:
        if parts_filter and part["number"] not in parts_filter:
            continue
        chapters = [c for c in book["chapters"] if c["part"] == part["number"]]
        written = [c for c in chapters if (root / c["file"]).exists()]
        if allow_missing and not written:
            skipped.extend([part["intro"]] + [c["file"] for c in chapters])
            continue
        if (root / part["intro"]).exists():
            include(part["intro"])
        else:
            include(part["intro"])  # Reports the missing intro, or skips it in preview mode.
            if allow_missing:
                label = book["labels"]["part"]
                blocks.append(f"# {label} {ROMAN[part['number']]}: {part['title']}")
        for chapter in chapters:
            include(chapter["file"], shift=1)

    for relative in book["back_matter"]:
        include(relative, matter=True)

    return "\n\n".join(blocks) + "\n", skipped


def kindle_lint(book: dict) -> int:
    """Warn about content that reads badly on small screens. Returns the warning count.

    Rules from the style guide: lines in code blocks and text diagrams at most
    60 characters; tables at most 4 columns; no pipe characters inside table cells.
    """
    files = book["front_matter"] + [p["intro"] for p in book["parts"]]
    files += [c["file"] for c in book["chapters"]] + book["back_matter"]
    warnings = 0
    for relative in files:
        path = book["content_root"] / relative
        if not path.exists():
            continue
        in_fence = False
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            problem = ""
            if in_fence and len(line) > 60:
                problem = f"code or diagram line of {len(line)} characters (max 60)"
            elif not in_fence and line.startswith("|") and line.rstrip().endswith("|"):
                cells = line.strip().strip("|").split("|")
                if "\\|" in line:
                    problem = "escaped pipe in a table cell (renders as a backslash)"
                elif len(cells) > 4:
                    problem = f"table with {len(cells)} columns (max 4)"
            if problem:
                warnings += 1
                print(f"kindle-lint: {relative}:{number}: {problem}")
    return warnings


def write_metadata(book: dict, directory: Path, preview: bool) -> Path:
    meta = book["metadata"]
    metadata = {
        "title": [
            {"type": "main", "text": meta["title"]},
            {"type": "subtitle", "text": meta["subtitle"] + (f" ({book['labels']['preview']})" if preview else "")},
        ],
        "creator": [{"role": "author", "text": meta["creator"]}],
        "identifier": [{"scheme": "UUID", "text": meta["identifier"]}],
        "lang": meta["language"],
        "publisher": meta["publisher"],
        "rights": meta["rights"],
        "subject": meta["subject"],
        "description": meta["description"],
        "date": dt.date.today().isoformat(),
        "toc-title": book["labels"]["contents"],
    }
    if meta.get("direction") == "rtl":
        metadata["dir"] = "rtl"
        metadata["page-progression-direction"] = "rtl"
    path = directory / "metadata.yaml"
    # JSON is valid YAML, so no YAML library is needed.
    path.write_text("---\n" + json.dumps(metadata, indent=2, ensure_ascii=False) + "\n...\n", encoding="utf-8")
    return path


def load_book(lang: str) -> dict:
    """The English manifest, with the translated metadata and titles for ar."""
    book = tomllib.loads((SOURCE_ROOT / "book.toml").read_text(encoding="utf-8"))
    book["content_root"] = SOURCE_ROOT
    book["asset_root"] = SOURCE_ROOT
    book["stylesheets"] = [SOURCE_ROOT / book["metadata"]["stylesheet"]]
    book["labels"] = {"preview": "preview edition", "contents": "Contents", "part": "Part"}
    if lang == "en":
        return book
    lang_root = SOURCE_ROOT / "translations" / lang
    overlay = tomllib.loads((lang_root / "book.toml").read_text(encoding="utf-8"))
    book["metadata"] = {**book["metadata"], **overlay["metadata"]}
    book["labels"] = overlay["labels"]
    book["content_root"] = lang_root
    book["asset_root"] = lang_root
    for part in book["parts"]:
        part["title"] = overlay["parts"][str(part["number"])]
    for chapter in book["chapters"]:
        chapter["title"] = overlay["chapters"][str(chapter["number"])]
    if book["metadata"].get("direction") == "rtl":
        book["stylesheets"].append(SOURCE_ROOT / "assets" / "kindle-rtl.css")
    return book


def build(args: argparse.Namespace) -> Path:
    book = load_book(args.lang)
    lint_warnings = kindle_lint(book)
    if lint_warnings:
        print(f"kindle-lint: {lint_warnings} warning(s); fix them before a final build.")
    parts_filter = set(args.parts) if args.parts else None
    markdown, skipped = assemble(book, parts_filter, args.allow_missing)
    output = Path(args.output).resolve() if args.output else (SOURCE_ROOT / book["metadata"]["output"]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        source = tmp_dir / "book.md"
        source.write_text(markdown, encoding="utf-8")
        metadata = write_metadata(book, tmp_dir, preview=bool(skipped or parts_filter))
        command = [
            find_pandoc(),
            str(source),
            "--from=markdown+smart",
            "--to=epub3",
            f"--metadata-file={metadata}",
            *[f"--css={stylesheet}" for stylesheet in book["stylesheets"]],
            f"--epub-cover-image={book['asset_root'] / book['metadata']['cover_image']}",
            f"--resource-path={book['content_root']}",
            "--toc",
            "--toc-depth=3",
            "--split-level=2",
            "--wrap=none",
            f"--output={output}",
        ]
        subprocess.run(command, check=True)
    if book["metadata"].get("direction") == "rtl":
        apply_text_direction(output)

    words = len(re.findall(r"\w+", markdown))
    print(f"EPUB written: {output}")
    print(f"Approximate word count: {words:,}")
    if skipped:
        print(f"Preview build: {len(skipped)} unwritten source file(s) skipped.")
    return output


TAG = re.compile(r"(<[^>]+>)")
NEGATIVE_NUMBER = re.compile(r"(?<![\w.\-\u2212])([-\u2212]\d[\d.,]*%?)")
LTR_ELEMENTS = {"pre", "code", "head"}


def wrap_negative_numbers(xhtml: str) -> str:
    """Keep the minus sign of negative numbers on the left in right-to-left text.

    In an Arabic paragraph, the Unicode bidirectional algorithm displays "-1.3"
    as "1.3-". Outside code, each negative number is wrapped in an LTR span.
    """
    output: list[str] = []
    depth = 0
    for part in TAG.split(xhtml):
        if part.startswith("<"):
            name = re.match(r"</?([a-zA-Z0-9]+)", part)
            if name and name.group(1).lower() in LTR_ELEMENTS and not part.endswith("/>"):
                depth += -1 if part.startswith("</") else 1
            output.append(part)
        else:
            output.append(part if depth else NEGATIVE_NUMBER.sub(r'<span dir="ltr">\1</span>', part))
    return "".join(output)


def apply_text_direction(epub: Path) -> None:
    """Mark a right-to-left edition: dir="rtl" on every page, dir="ltr" on code.

    EPUB style sheets may not use the CSS direction property, so the direction is
    set with HTML attributes after pandoc has written the book. The mimetype entry
    stays first and uncompressed, as the EPUB container format requires.
    """
    with zipfile.ZipFile(epub) as source:
        entries = [(info, source.read(info)) for info in source.infolist()]
    with zipfile.ZipFile(epub, "w") as target:
        for info, data in entries:
            if info.filename.endswith(".xhtml"):
                text = data.decode("utf-8")
                text = re.sub(r"<html(?![^>]*\sdir=)", '<html dir="rtl"', text, count=1)
                # Repeat the direction on every block: some converters (Calibre to AZW3) drop it
                # from <html>, and Kindle then lays out mixed Arabic and English text left to right.
                text = re.sub(r"<(body|p|li|h[1-6]|td|th|blockquote|dd|dt|figcaption|caption|nav|ol|ul)"
                              r"(?=[\s>])(?![^>]*\sdir=)", r'<\1 dir="rtl"', text)
                text = re.sub(r"<(pre|code)(?=[\s>])(?![^>]*\sdir=)", r'<\1 dir="ltr"', text)
                text = wrap_negative_numbers(text)
                data = text.encode("utf-8")
            compression = zipfile.ZIP_STORED if info.filename == "mimetype" else zipfile.ZIP_DEFLATED
            target.writestr(info.filename, data, compress_type=compression)


def run_epubcheck(epub: Path, jar: str, java: str) -> int:
    print(f"\nRunning EPUBCheck on {epub.name} ...")
    result = subprocess.run([java, "-jar", jar, str(epub)], capture_output=True, text=True)
    print((result.stdout + result.stderr).strip())
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lang", choices=LANGUAGES, default="en", help="edition to build (default: en)")
    parser.add_argument("--allow-missing", action="store_true", help="skip chapters that are not written yet")
    parser.add_argument("--parts", type=int, nargs="+", help="only include these part numbers (1-6)")
    parser.add_argument("--output", help="output .epub path (default: value from book.toml)")
    parser.add_argument("--epubcheck", help="path to epubcheck.jar; validates the result when given")
    parser.add_argument("--java", default="java", help="java executable used to run EPUBCheck")
    args = parser.parse_args()

    epub = build(args)
    if args.epubcheck:
        return run_epubcheck(epub, args.epubcheck, args.java)
    return 0


if __name__ == "__main__":
    sys.exit(main())
