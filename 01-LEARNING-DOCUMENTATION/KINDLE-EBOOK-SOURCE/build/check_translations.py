#!/usr/bin/env python3
"""Compare the Arabic ebook sources with their English originals.

A translation must keep the structure and every fact of the English text. This
script checks what a machine can check; the language itself is checked by
reading (see ``translations/TRANSLATION-GUIDE.md``).

For every English source that exists (front matter, part introductions,
chapters; the glossary is generated and checked by ``make_glossary.py``):

* the translation exists;
* the same headings at each level, with the same section numbers;
* code blocks: every block other than ``text`` is identical, in the same order;
  ``text`` blocks (diagrams, formulas) are identical; numbered step lists may
  become Markdown lists;
* the same inline code spans, link targets, tables (with the same number of
  columns) and block quotes;
* every number of the English text appears in the translation;
* no Eastern Arabic digits (numbers are written as in English).

Usage::

    python3 check_translations.py --lang ar
    python3 check_translations.py --lang ar --file chapters/part-1/ch04-the-mathematics-behind-machine-learning.md
    python3 check_translations.py --lang ar --allow-missing   # untranslated files are not errors

Exit code 1 if any error is found. Warnings deserve a look but can be legitimate.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^\s*(```|~~~)\s*([\w-]*)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
INLINE_CODE = re.compile(r"`([^`]+)`")
LINK_TARGET = re.compile(r"\]\(([^)\s]+)[^)]*\)")
LIST_MARKER = re.compile(r"^\s*\d+\.\s+")
EN_NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
EASTERN_DIGITS = re.compile(r"[٠-٩۰-۹]")


class Document:
    """The parts of a Markdown file that a translation must preserve."""

    def __init__(self, text: str):
        text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
        self.headings: list[tuple[int, str]] = []
        self.blocks: list[tuple[str, list[str]]] = []
        self.prose: list[str] = []
        self.tables: list[int] = []
        self.quotes = 0
        lines = text.splitlines()
        i = 0
        in_quote = False
        while i < len(lines):
            line = lines[i]
            fence = FENCE.match(line)
            if fence:
                language = fence.group(2) or "text"
                j = i + 1
                while j < len(lines) and not FENCE.match(lines[j]):
                    j += 1
                self.blocks.append((language, lines[i + 1:j]))
                i = j + 1
                continue
            heading = HEADING.match(line)
            if heading:
                self.headings.append((len(heading.group(1)), heading.group(2)))
            if re.match(r"^\s*\|?\s*:?-{3,}", line) and "|" in line:
                self.tables.append(len(line.strip().strip("|").split("|")))
            quote = line.lstrip().startswith(">")
            if quote and not in_quote:
                self.quotes += 1
            in_quote = quote
            self.prose.append(line)
            i += 1

    def numbered_headings(self) -> list[tuple[int, str]]:
        """Heading levels with their leading section number ("4.2"), or the chapter number."""
        result = []
        for level, text in self.headings:
            match = re.match(r"^(\d+(?:\.\d+)*)\b", text) or (re.search(r"\b(\d+)\b", text) if level == 1 else None)
            result.append((level, match.group(1) if match else ""))
        return result

    def inline_code(self) -> Counter:
        return Counter(code for line in self.prose for code in INLINE_CODE.findall(line))

    def link_targets(self) -> Counter:
        return Counter(target for line in self.prose for target in LINK_TARGET.findall(line))

    def numbers(self, lang: str) -> Counter:
        found: Counter = Counter()
        for line in self.prose:
            line = INLINE_CODE.sub(" ", line)
            line = LINK_TARGET.sub("]", line)
            line = LIST_MARKER.sub("", line)
            line = re.sub(r"^#{1,6}\s+", "", line)
            for raw in EN_NUMBER.findall(line):
                found[raw.replace(",", "") if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", raw) else raw] += 1
        return found


def is_step_list(block: list[str]) -> bool:
    numbered = [line for line in block if re.match(r"^\s*\d+\.\s", line)]
    return len(numbered) >= 3


def compare(english: Document, translated: Document, lang: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if english.numbered_headings() != translated.numbered_headings():
        en, tr = english.numbered_headings(), translated.numbered_headings()
        errors.append(f"headings differ: {len(en)} in English, {len(tr)} in translation")
        for index, (a, b) in enumerate(zip(en, tr)):
            if a != b:
                errors.append(f"  first difference at heading {index + 1}: English {a}, translation {b}")
                break

    en_code = [b for b in english.blocks if b[0] != "text"]
    tr_code = [b for b in translated.blocks if b[0] != "text"]
    if en_code != tr_code:
        errors.append(f"code blocks differ ({len(en_code)} in English, {len(tr_code)} in translation, "
                      "they must be identical and in the same order)")

    en_text = [b[1] for b in english.blocks if b[0] == "text"]
    tr_text = [b[1] for b in translated.blocks if b[0] == "text"]
    removable = [block for block in en_text if is_step_list(block)]
    if not len(en_text) - len(removable) <= len(tr_text) <= len(en_text):
        errors.append(f"text blocks: {len(en_text)} in English ({len(removable)} step lists that may become "
                      f"Markdown lists), {len(tr_text)} in translation")
    step_lines = {line.strip() for block in removable for line in block if line.strip()}
    for block in tr_text:
        if block in en_text:
            continue
        if block and all(line.strip() in step_lines for line in block if line.strip()):
            continue  # A formula kept from a step list that became a Markdown list.
        errors.append("a text block (diagram or formula) differs from every English block; they are copied unchanged")
        if any(len(line) > 60 for line in block):
            errors.append(f"a text block has a line longer than 60 characters: {block[0][:40]!r}")

    for name, en_items, tr_items in [
        ("inline code", english.inline_code(), translated.inline_code()),
        ("link target", english.link_targets(), translated.link_targets()),
    ]:
        missing = en_items - tr_items
        extra = tr_items - en_items
        for item, count in sorted(missing.items()):
            errors.append(f"{name} missing in translation ({count}x): {item!r}")
        for item, count in sorted(extra.items()):
            errors.append(f"{name} not in English ({count}x): {item!r}")

    if english.tables != translated.tables:
        errors.append(f"tables differ: English columns {english.tables}, translation {translated.tables}")
    if english.quotes != translated.quotes:
        errors.append(f"block quotes: {english.quotes} in English, {translated.quotes} in translation")

    en_numbers = english.numbers("en")
    tr_numbers = translated.numbers(lang)
    # Step lists that became Markdown lists move their numbers from code to prose.
    for number, count in sorted((en_numbers - tr_numbers).items()):
        errors.append(f"number missing in translation ({count}x): {number}")
    for number, count in sorted((tr_numbers - en_numbers).items()):
        warnings.append(f"number not in the English text ({count}x): {number}")

    prose = "\n".join(LINK_TARGET.sub("]", INLINE_CODE.sub("CODE", line)) for line in translated.prose)
    if EASTERN_DIGITS.search(prose):
        errors.append("Eastern Arabic digits found; use 0-9 as in English")
    return errors, warnings


def sources(book: dict) -> list[str]:
    files = list(book["front_matter"]) + [p["intro"] for p in book["parts"]] + [c["file"] for c in book["chapters"]]
    return [f for f in files if (SOURCE_ROOT / f).exists()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lang", choices=["ar"], default="ar")
    parser.add_argument("--file", help="check one source (path relative to KINDLE-EBOOK-SOURCE)")
    parser.add_argument("--allow-missing", action="store_true", help="untranslated files are reported, not errors")
    parser.add_argument("--quiet", action="store_true", help="hide warnings")
    args = parser.parse_args()

    book = tomllib.loads((SOURCE_ROOT / "book.toml").read_text(encoding="utf-8"))
    files = [args.file] if args.file else sources(book)
    root = SOURCE_ROOT / "translations" / args.lang
    total_errors = total_warnings = missing = 0
    for relative in files:
        target = root / relative
        if not target.exists():
            missing += 1
            if not args.allow_missing:
                total_errors += 1
                print(f"ERROR {args.lang}/{relative}: not translated")
            continue
        english = Document((SOURCE_ROOT / relative).read_text(encoding="utf-8"))
        translated = Document(target.read_text(encoding="utf-8"))
        errors, warnings = compare(english, translated, args.lang)
        for error in errors:
            print(f"ERROR {args.lang}/{relative}: {error}")
        if not args.quiet:
            for warning in warnings:
                print(f"warn  {args.lang}/{relative}: {warning}")
        total_errors += len(errors)
        total_warnings += len(warnings)
    checked = len(files) - missing
    print(f"\n{args.lang}: {checked} file(s) checked, {missing} not translated, "
          f"{total_errors} error(s), {total_warnings} warning(s).")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
