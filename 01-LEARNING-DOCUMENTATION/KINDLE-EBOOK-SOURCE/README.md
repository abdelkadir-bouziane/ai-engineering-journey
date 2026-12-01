# Kindle Ebook Source

This folder contains the Markdown source of **AI Engineering: The Complete Guide**, the theory-only ebook of the program, and the scripts that turn it into a validated EPUB 3 file for Kindle.

The chapters are also the theory of the learning library: each week README links to its chapters here, so you can read them on the computer as well as on the Kindle. The theory is written once, in one place.

## Structure

```text
KINDLE-EBOOK-SOURCE/
├── README.md
├── book.toml                    ← metadata and reading order (single source of truth)
├── chapters/
│   ├── 00-front-matter/         ← copyright and notices, introduction
│   ├── part-1/ ... part-6/      ← 00-part-intro.md + one file per chapter (ch01-...md to ch40-...md)
│   └── 99-back-matter/          ← conclusion, glossary, references
├── references/                  ← source notes used while writing (not included in the book)
├── assets/
│   ├── kindle.css               ← Kindle-friendly stylesheet
│   └── cover.jpg                ← generated cover (1600 x 2560)
└── build/
    ├── build_epub.py            ← assembles the chapters and runs pandoc
    ├── make_cover.py            ← generates the cover
    └── requirements.txt
```

## How the Book Is Assembled

`build_epub.py` reads `book.toml` and:

1. adds the front matter (pandoc generates the title page and the table of contents from the metadata);
2. adds each part: its introduction as a level-1 heading, then its chapters, whose headings are shifted one level down (chapters become level 2, sections level 3);
3. adds the back matter;
4. runs pandoc to produce a reflowable EPUB 3, split into one file per chapter (each chapter starts on a new page), with a three-level clickable table of contents (part, chapter, section), the cover, the stylesheet and the metadata.

## Building the Ebook

Requirements: Python 3.11+, and pandoc 3 (installed automatically by `pypandoc-binary`).

```bash
cd build
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python make_cover.py                      # optional: regenerate the cover
python build_epub.py --allow-missing      # preview: includes only the chapters written so far
python build_epub.py                      # final build: fails if any chapter is missing
python build_epub.py --parts 1 --output part-1.epub   # only Part I
```

The output goes to `02-KINDLE-EBOOK/AI-Engineering-Complete-Guide.epub` unless `--output` is given.

## Validating with EPUBCheck

[EPUBCheck](https://www.w3.org/publishing/epubcheck/) is the official EPUB validator. It needs Java.

```bash
sudo apt install default-jre              # or any Java 11+ runtime
# Download the latest epubcheck-X.Y.Z.zip from https://github.com/w3c/epubcheck/releases and unzip it
python build_epub.py --epubcheck /path/to/epubcheck-X.Y.Z/epubcheck.jar
```

The build pipeline was validated with EPUBCheck 5.4.0 on 2026-12-01: **0 fatal errors, 0 errors, 0 warnings.**

## Writing Rules for Chapters

Chapters follow section 7 of the [style guide](../AI-ENGINEERING-MASTER-PROGRAM/10-TEMPLATES/STYLE-GUIDE.md#7-ebook-chapter-format). The most important rules for Kindle readability:

- exactly one `# Chapter N: Title` heading per file, numbered sections `## N.k Title`, and a final `## Key Takeaways`;
- theory only: no exercises, installation steps or long code listings;
- tables of at most four columns; text diagrams at most 60 characters wide;
- no links to library files; refer to other chapters as "Section 16.2";
- every bold-defined term is added to the glossary.

## Status

Which chapters are written is tracked in [MASTER-CHECKLIST.md](../../MASTER-CHECKLIST.md#3-ebook-chapters).
