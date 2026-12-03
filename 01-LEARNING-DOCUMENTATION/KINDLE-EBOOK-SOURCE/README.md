# Kindle Ebook Source

This folder contains the Markdown source of **AI Engineering: The Complete Guide**, the theory-only ebook of the program, in two editions (English and Arabic), and the scripts that turn each edition into a validated EPUB 3 file for Kindle.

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
├── references/
│   └── glossary.toml            ← glossary source: English terms and definitions
├── translations/
│   ├── TRANSLATION-GUIDE.md     ← rules for the Arabic edition
│   ├── TRANSLATOR-BRIEF.md      ← procedure for translating one file
│   └── ar/                      ← Arabic edition: book.toml (titles, metadata), terms.toml
│                                  (terms written in Arabic), glossary.toml (definitions),
│                                  chapters/ (same paths as above), assets/cover.jpg
├── assets/
│   ├── kindle.css               ← Kindle-friendly stylesheet
│   ├── kindle-rtl.css           ← right-to-left additions for the Arabic edition
│   ├── kindle-rtl-azw3.css      ← right-to-left style added when converting Arabic to AZW3
│   └── cover.jpg                ← generated cover (1600 x 2560)
└── build/
    ├── build_epub.py            ← assembles the chapters and runs pandoc (--lang en|ar)
    ├── make_cover.py            ← generates the cover (--lang en|ar)
    ├── make_glossary.py         ← generates the glossary chapters and checks coverage
    ├── check_translations.py    ← compares a translation with its English source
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

## The Arabic Edition

The English chapters are the source of truth. Each chapter is translated into Arabic following [translations/TRANSLATION-GUIDE.md](translations/TRANSLATION-GUIDE.md): **AI, machine learning and software jargon stays in English, explanations are translated**; school-level mathematics and statistics words, and a few universally translated terms, use the renderings listed in `translations/ar/terms.toml`. Code, formulas and diagrams are not translated. There is no French edition.

```bash
python make_cover.py --lang ar
python make_glossary.py --lang ar                                               # glossary chapter
python make_glossary.py --lang ar --check                                       # every definition translated
python check_translations.py --lang ar                                          # structure, code, numbers
python build_epub.py --lang ar --allow-missing                                  # 02-KINDLE-EBOOK/...-AR.epub
```

The Arabic edition is right to left: `build_epub.py` adds `dir="rtl"` to every page and `dir="ltr"` to code (EPUB style sheets may not set the text direction), declares a right-to-left page progression, and loads `kindle-rtl.css`. It repeats `dir="rtl"` on every paragraph, heading, list item and table cell, because Calibre drops it from the page element when converting to AZW3. Convert the Arabic edition for Kindle with the extra right-to-left style (Kindle needs it; EPUB files may not contain it), otherwise sentences that contain English words are displayed in reverse order:

```bash
ebook-convert AI-Engineering-Complete-Guide-AR.epub AI-Engineering-Complete-Guide-AR.azw3 \
  --extra-css ../01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/assets/kindle-rtl-azw3.css
```

**Rule:** whenever an English chapter is added or changed, its Arabic version is updated in the same batch, new glossary terms get translated definitions, and both the English and the Arabic EPUB and AZW3 files are rebuilt and validated.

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
