# Kindle Ebook

This folder holds the generated ebook, **AI Engineering: The Complete Guide**, in two formats, and its cover:

| File | Use it for |
|---|---|
| `AI-Engineering-Complete-Guide.azw3` | Copying to a Kindle with a USB cable (Kindle e-readers ignore EPUB files copied over USB). Put it in the Kindle's `documents` folder |
| `AI-Engineering-Complete-Guide.epub` | Sending with Amazon's Send to Kindle (browser, app or email), or reading in any EPUB reader |

- How to send it to your Kindle (browser, email or USB): see section 2 of the [main README](../README.md#2-read-the-ebook-on-your-kindle).
- How it is built and validated: see the [ebook source README](../01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/README.md).

**Current status (2026-12-01): preview edition.** The files contain the front matter, the introduction of Part I, **Chapters 1 to 7** (the theory of Weeks 1 and 2) and the glossary of their terms (357 entries, about 39,000 words in total). The EPUB is a valid EPUB 3 (EPUBCheck 5.4.0: 0 errors, 0 warnings); the AZW3 file is converted from it with Calibre 9.2.1 (`ebook-convert`, no warnings). The title page says "preview edition" until all 40 chapters are written. A new version is built after each program week, so you can always read ahead of your practice.

**Updating the book on your Kindle:** replace the old file with the new one (over USB, delete `AI-Engineering-Complete-Guide.azw3` from the Kindle's `documents` folder, then copy the new one). Highlights and notes made in the old file do not move to a new file; export them first if you want to keep them (see the main README).
