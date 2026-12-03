# Translator Brief: Procedure for One File

This brief is given to every translator of a file (human or AI). It complements [TRANSLATION-GUIDE.md](TRANSLATION-GUIDE.md), which defines the rules. Paths are relative to `KINDLE-EBOOK-SOURCE/`; run every command from that folder.

## Read First, Completely

1. `translations/TRANSLATION-GUIDE.md`, including section 6 (consistency decisions taken in earlier files).
2. `translations/ar/terms.toml`: the glossary terms written in the target language, with their exact rendering. Every other glossary term (the `term` values of `references/glossary.toml`) stays in English.
3. `translations/ar/book.toml`: the exact translated titles of the parts and chapters.
4. The approved reference translation `translations/ar/chapters/00-front-matter/copyright.md` (short), for style. The approved Chapter 4 translation (`translations/ar/chapters/part-1/ch04-the-mathematics-behind-machine-learning.md`) is also available: do not read it whole; search it (`grep`) only when you want to see how a specific term or construction was handled.
5. The English source file, in full.

## Translate

- Write the complete translation to `translations/ar/<same relative path as the English file>`, in as few writes as possible (one, or a few appends for a long chapter); the final file must be complete.
- Work efficiently: read each input once, and do the accuracy re-read section by section rather than re-reading whole files repeatedly.
- Use the chapter or part title of `book.toml` exactly in the level-1 heading: `# الفصل N: العنوان`; for a part introduction `# الجزء الأول: العنوان`.
- Professional publication quality: accurate (nothing added, nothing removed, every number kept), fluent and natural in the target language, consistent with the terminology and with section 6 of the guide, and free of spelling, grammar, agreement and typography errors.

## Check

1. Re-read the translation against the English, paragraph by paragraph: omissions, mistranslations, changed numbers, lost bold or italics.
2. Re-read the translation alone: grammar and agreement (including the gender of English nouns), natural style, punctuation and typography.
3. `python3 build/check_translations.py --lang ar --file <path of the English file>` and fix every ERROR. Warnings: fix typography warnings; number warnings are acceptable only when legitimate (for example numbers that moved from a converted step list into prose). Repeat until there is no error.

Do not create or modify any other file. Do not change the English source, even if you find a mistake in it.

## Report (short)

(a) The final checker line and any remaining warning, with a justification. (b) English technical terms you kept that are not in the glossary or in section 6, and technical terms you translated that are not in `terms.toml` or section 6, so they can be added to the guide. (c) Passages whose meaning was uncertain. (d) Errors noticed in the English source.
