#!/usr/bin/env python3
"""Generate the glossary from references/glossary.toml, and check term coverage.

The glossary source is a TOML file with one entry per term::

    terms = [
      { term = "Broadcasting", ch = 3, def = "NumPy rules that ..." },
      { term = "Large language model (LLM)", ch = 1, def = "...", aka = ["LLM", "LLMs"] },
    ]

Commands::

    python3 make_glossary.py            # writes chapters/99-back-matter/glossary.md
                                        # and the library copy 09-REFERENCE-MATERIAL/GLOSSARY.md
    python3 make_glossary.py --check    # lists bold terms in written chapters that have no entry
    python3 make_glossary.py --lang ar  # Arabic glossary chapter (translations/ar/...)
    python3 make_glossary.py --lang ar --check   # every term translated, no stale entry

Translated editions keep the English terms. ``translations/<lang>/glossary.toml``
holds the translated definitions (``[definitions]``, keyed by the English term),
``translations/<lang>/terms.toml`` the terms written in that language in the text
(shown in parentheses), and ``translations/<lang>/book.toml`` the title and intro.

The check is a heuristic: bold text ending with "." or ":" (lead-in phrases),
and bold references such as "Chapter 1" or "Part II", are not treated as terms.
Bold emphasis that is deliberately not a glossary term is listed in the
`ignore` array of glossary.toml.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent
GLOSSARY_SOURCE = SOURCE_ROOT / "references" / "glossary.toml"
EBOOK_OUTPUT = SOURCE_ROOT / "chapters" / "99-back-matter" / "glossary.md"
LIBRARY_OUTPUT = SOURCE_ROOT.parent / "AI-ENGINEERING-MASTER-PROGRAM" / "09-REFERENCE-MATERIAL" / "GLOSSARY.md"
BOLD = re.compile(r"\*\*([^*]+?)\*\*")
FENCE = re.compile(r"^\s*```")


def load_terms() -> list[dict]:
    terms = tomllib.loads(GLOSSARY_SOURCE.read_text(encoding="utf-8"))["terms"]
    return sorted(terms, key=lambda t: t["term"].lower())


def normalize(text: str) -> str:
    text = re.sub(r"[`()]", "", text.lower()).strip()
    return re.sub(r"\s+", " ", text)


def known_names(terms: list[dict]) -> set[str]:
    names: set[str] = set()
    for entry in terms:
        term = entry["term"]
        names.add(normalize(term))
        # "Large language model (LLM)" is known as both parts.
        match = re.match(r"^(.*?)\s*\((.*?)\)$", term)
        if match:
            names.add(normalize(match.group(1)))
            names.add(normalize(match.group(2)))
        for alias in entry.get("aka", []):
            names.add(normalize(alias))
    return names


def render(terms: list[dict], for_library: bool) -> str:
    lines = ["# Glossary", ""]
    if for_library:
        lines += [
            "Definitions of the technical terms used in the program. This file is generated from",
            "`KINDLE-EBOOK-SOURCE/references/glossary.toml`, the same source as the ebook glossary;",
            "edit the source, not this file. The number in brackets is the ebook chapter that explains the term.",
            "",
        ]
    else:
        lines += [
            "This glossary defines the important terms used in the book. The number in brackets is the",
            "chapter where the term is explained in detail.",
            "",
        ]
    current = ""
    for entry in terms:
        letter = entry["term"][0].upper()
        letter = letter if letter.isalpha() else "#"
        if letter != current:
            lines += [f"## {letter}", ""]
            current = letter
        lines.append(f"**{entry['term']}**: {entry['def']} [{entry['ch']}]")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def written_chapters() -> list[Path]:
    book = tomllib.loads((SOURCE_ROOT / "book.toml").read_text(encoding="utf-8"))
    return [SOURCE_ROOT / c["file"] for c in book["chapters"] if (SOURCE_ROOT / c["file"]).exists()]


def check(terms: list[dict]) -> int:
    names = known_names(terms)
    ignored = {normalize(x) for x in tomllib.loads(GLOSSARY_SOURCE.read_text(encoding="utf-8")).get("ignore", [])}
    names |= ignored
    missing: dict[str, str] = {}
    for chapter in written_chapters():
        in_fence = False
        for line in chapter.read_text(encoding="utf-8").splitlines():
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence or line.lstrip().startswith(">"):
                continue
            for bold in BOLD.findall(line):
                text = bold.strip()
                if text.endswith((".", ":", "?")) or re.match(r"^(Chapter|Part) [0-9IVX]", text):
                    continue
                if normalize(text) not in names:
                    missing.setdefault(text, chapter.name)
    for text, chapter in sorted(missing.items(), key=lambda kv: kv[0].lower()):
        print(f"missing: {text!r}  ({chapter})")
    print(f"\n{len(terms)} glossary entries; {len(missing)} bold term(s) without an entry.")
    return 1 if missing else 0


def load_translation(lang: str) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    """Definitions, in-text renderings and glossary title/intro for a translated edition."""
    root = SOURCE_ROOT / "translations" / lang
    definitions_file = root / "glossary.toml"
    definitions = (tomllib.loads(definitions_file.read_text(encoding="utf-8")).get("definitions", {})
                   if definitions_file.exists() else {})
    renderings = tomllib.loads((root / "terms.toml").read_text(encoding="utf-8"))["text"]
    texts = tomllib.loads((root / "book.toml").read_text(encoding="utf-8"))["glossary"]
    return definitions, renderings, texts


def check_translation(terms: list[dict], lang: str) -> int:
    definitions, renderings, _ = load_translation(lang)
    english = {entry["term"] for entry in terms}
    problems = [f"missing definition: {term!r}" for term in sorted(english - definitions.keys(), key=str.lower)]
    problems += [f"definition for an unknown term: {term!r}" for term in sorted(definitions.keys() - english)]
    problems += [f"rendering for an unknown term in terms.toml: {term!r}" for term in sorted(renderings.keys() - english)]
    problems += [f"empty definition: {term!r}" for term, text in definitions.items() if not text.strip()]
    for problem in problems:
        print(f"{lang}: {problem}")
    print(f"{lang}: {len(definitions)} of {len(english)} definitions translated; {len(problems)} problem(s).")
    return 1 if problems else 0


def render_translation(terms: list[dict], lang: str) -> str:
    definitions, renderings, texts = load_translation(lang)
    separator = ":"
    lines = [f"# {texts['title']}", "", texts["intro"], ""]
    current = ""
    for entry in terms:
        letter = entry["term"][0].upper()
        letter = letter if letter.isalpha() else "#"
        if letter != current:
            lines += [f"## {letter}", ""]
            current = letter
        rendering = renderings.get(entry["term"])
        if rendering:
            # "تحليل المكوّنات الرئيسية (PCA)" next to "Principal component analysis (PCA)": the acronym
            # is already shown by the English term, so drop it from the rendering.
            acronym = re.search(r"\s*\(([^()]*)\)$", rendering)
            if acronym and f"({acronym.group(1)})" in entry["term"]:
                rendering = rendering[:acronym.start()]
        shown = f"**{entry['term']}**"
        if rendering and normalize(rendering) != normalize(entry["term"]):
            shown += f" ({rendering})"
        definition = definitions.get(entry["term"], "").strip()
        if not definition:
            sys.exit(f"{lang}: no translated definition for {entry['term']!r} (run with --check)")
        lines.append(f"{shown}{separator} {definition} [{entry['ch']}]")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="report bold terms without a glossary entry")
    parser.add_argument("--lang", choices=["en", "ar"], default="en", help="edition (default: en)")
    args = parser.parse_args()
    terms = load_terms()
    if args.lang != "en":
        if args.check:
            return check_translation(terms, args.lang)
        output = SOURCE_ROOT / "translations" / args.lang / "chapters" / "99-back-matter" / "glossary.md"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render_translation(terms, args.lang), encoding="utf-8")
        print(f"Glossary written with {len(terms)} terms:\n  {output}")
        return 0
    if args.check:
        return check(terms)
    EBOOK_OUTPUT.write_text(render(terms, for_library=False), encoding="utf-8")
    LIBRARY_OUTPUT.write_text(render(terms, for_library=True), encoding="utf-8")
    print(f"Glossary written with {len(terms)} terms:\n  {EBOOK_OUTPUT}\n  {LIBRARY_OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
