# My AI Engineering Journey

This folder contains everything for the 24-week transition from fullstack software engineer to **Applied AI Engineer / LLM Engineer**: the learning documentation, the Kindle ebook, your project code, your portfolio and your career materials.

> **Build status:** the learning system is being written in batches. See [PROJECT-STATUS.md](PROJECT-STATUS.md) for what is finished and what comes next, and [MASTER-CHECKLIST.md](MASTER-CHECKLIST.md) for the full content plan.

## Folder Map

```text
AI ENGINEERING LEARNING/                  (your "MY-AI-ENGINEERING-JOURNEY" folder)
├── README.md                             ← you are here
├── PROJECT-STATUS.md                     ← build status of the learning system
├── MASTER-CHECKLIST.md                   ← every topic, lesson, chapter and file that is planned
│
├── 01-LEARNING-DOCUMENTATION/
│   ├── AI-ENGINEERING-MASTER-PROGRAM/    ← the Markdown learning library (start with its README)
│   ├── KINDLE-EBOOK-SOURCE/              ← Markdown source of the ebook + build scripts
│   └── tools/                            ← link checker and curriculum status scripts
│
├── 02-KINDLE-EBOOK/
│   ├── AI-Engineering-Complete-Guide.epub   ← the ebook (generated)
│   └── COVER/
│
├── 03-PRACTICAL-PROJECTS/                ← YOUR code: weekly labs and the three major projects
├── 04-PORTFOLIO/                         ← diagrams, documentation, screenshots for your portfolio
└── 05-CAREER/                            ← CV, LinkedIn, interview notes, job applications
```

The rule that keeps everything maintainable: **the learning documentation is read-only material; everything you produce goes into folders 03, 04 and 05.**

## Start Here

1. Read the [learning library README](01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/README.md).
2. Read the [ROADMAP](01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/ROADMAP.md).
3. Set up your machine with [00-FOUNDATIONS](01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/00-FOUNDATIONS/README.md).
4. Put the ebook on your Kindle (section 2 below) and read the introduction.
5. Follow the [STUDY-PLAN](01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/STUDY-PLAN.md), starting with Week 1.

---

## 1. Open and Navigate the Markdown Documentation

**Recommended: VS Code**

1. *File > Open Folder* and choose this folder (`AI ENGINEERING LEARNING`).
2. Open any `.md` file and press `Ctrl+Shift+V` for a rendered preview, or `Ctrl+K` then `V` for a side-by-side preview.
3. Click links in the preview to move between files. All links are relative, so everything works offline.
4. Use the *Outline* panel (in the Explorer sidebar) to jump between the headings of a long lesson.
5. Use `Ctrl+Shift+F` to search the whole library, for example for a term you want to revise.

Recommended extensions:

| Extension | Why |
|---|---|
| *Markdown All in One* | Toggle checkboxes with `Alt+C`, table of contents, better editing |
| *Markdown Preview Mermaid Support* | Renders the architecture diagrams in the preview |
| *Python* and *Jupyter* (Microsoft) | Run the lesson code and notebooks |

**Alternatives:** [Obsidian](https://obsidian.md/) (open this folder as a vault; checkboxes are clickable), or push the folder to a private GitHub repository to read it on any device, since GitHub renders Markdown and Mermaid diagrams.

## 2. Read the Ebook on Your Kindle

The ebook (`02-KINDLE-EBOOK/AI-Engineering-Complete-Guide.epub`) is a reflowable EPUB 3 validated with EPUBCheck. It contains only theory. Each week README tells you which chapters to read.

### Option A: Send to Kindle from the browser (simplest on Linux)

1. Open [amazon.com/sendtokindle](https://www.amazon.com/sendtokindle) and sign in with the Amazon account linked to your Kindle.
2. Drag and drop the `.epub` file and choose your device.
3. After a few minutes, the book appears in your Kindle library, under the *Documents* (or *Docs*) filter. It also syncs to the Kindle apps on your phone and computer.

### Option B: Send to Kindle by email

1. In your Amazon account, go to *Manage Your Content and Devices > Preferences > Personal Document Settings*.
2. Note your *Send-to-Kindle e-mail address* (it ends in `@kindle.com`).
3. In the same page, add the email address you will send from to the *Approved Personal Document E-mail List*.
4. Send an email to your Kindle address with the `.epub` file attached. If Amazon emails you to confirm the request, confirm it.

(Amazon also offers a Send to Kindle desktop app for Windows and macOS, and a *Share to Kindle* option in the Kindle mobile app.)

### Option C: USB cable (with Calibre)

Kindle e-readers do not open EPUB files copied directly over USB. A ready-made Kindle file, `02-KINDLE-EBOOK/AI-Engineering-Complete-Guide.azw3`, is rebuilt with every new version of the ebook: connect the Kindle, copy that file into its `documents` folder, and eject the Kindle. To convert the EPUB yourself instead:

1. Install [Calibre](https://calibre-ebook.com/) (on Linux: `sudo apt install calibre`, or the installer on the Calibre website).
2. Add the `.epub` to Calibre, select it, click *Convert books* and choose **AZW3** as the output format.
3. Connect the Kindle with a USB cable. Calibre detects it (including recent models that connect as MTP devices).
4. Select the book and click *Send to device*. (Alternatively, copy the `.azw3` file into the Kindle's `documents` folder.)

Books copied by USB stay on that one device; highlights do not sync to your other devices. Options A and B are better if you also read on your phone.

### When a new version of the ebook is built

The ebook grows as the theory chapters are written. To update it: export or note your important highlights, delete the old version from your Kindle library (*Manage Your Content and Devices > Docs*), and send the new file. Highlights belong to a specific file, so they do not move to the new version automatically.

### Reading tips

- Use *Go To > Table of Contents* to jump to any part, chapter or section.
- Highlight definitions and write short notes in your own words.
- Read the chapter introduction and key takeaways first, then the body.
- Keep a list of open questions and answer them during the practical lessons.

## 3. Update the Progress Tracker

The tracker is [PROGRESS-TRACKER.md](01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/PROGRESS-TRACKER.md).

- **Daily:** tick finished items by changing `- [ ]` to `- [x]` (or press `Alt+C` on the line with *Markdown All in One*).
- **Weekly (Day 6):** fill in the dashboard row (status, hours, assessment score, confidence), tick the skills you can apply *without help*, answer the four self-assessment questions, and list topics to revise.
- **Version it:** turn this folder into a Git repository (`git init` once), and commit each week with a message such as `Week 3 progress`. Your history then becomes a record of the journey.

## 4. Organize Your Practical Projects

All of your code lives in [03-PRACTICAL-PROJECTS](03-PRACTICAL-PROJECTS/README.md), never inside the learning documentation.

```text
03-PRACTICAL-PROJECTS/
├── 00-WEEKLY-LABS/                       ← one sub-folder per week: lesson code, exercises, mini-projects
│   ├── week-01/
│   └── ...
├── 01-ENTERPRISE-AI-KNOWLEDGE-ASSISTANT/ ← its own Git repository (Major Project 1)
├── 02-AUTONOMOUS-BUSINESS-AGENT/         ← its own Git repository (Major Project 2)
└── 03-FINAL-INTEGRATED-AI-PROJECT/       ← its own Git repository (Final Project)
```

Rules that save time later:

1. **Each major project is its own Git repository from the first day,** with a clear history. These repositories become your public portfolio, and recruiters read commit histories.
2. **Never commit secrets.** API keys go in a `.env` file that is listed in `.gitignore`. Commit a `.env.example` with empty values instead.
3. **Keep a `docs/` folder in each project** for architecture diagrams, decision records (ADRs) and evaluation reports. Templates are in `10-TEMPLATES`.
4. **Commit small and often,** with meaningful messages. Tag each milestone (`git tag m05-retrieval`).
5. **Copy finished diagrams, screenshots and reports** to `04-PORTFOLIO/` when a project milestone is complete. It makes Week 24 much faster.

## 5. Rebuild the Ebook

You only need this if you edit the chapters yourself; otherwise the ebook is rebuilt for you as new chapters are written.

```bash
cd "01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/build"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # pandoc (via pypandoc-binary) and Pillow
python make_cover.py                     # regenerates the cover (optional)
python build_epub.py --allow-missing     # builds the EPUB from the chapters written so far
```

Details, including validation with EPUBCheck, are in the [ebook source README](01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/README.md).

## 6. Resume the Program After a Break

Breaks happen. Restart deliberately instead of jumping back where you stopped:

1. **Open the tracker** and find the last week marked *In progress* or *Done*. Read its *Topics to revise* and self-assessment.
2. **Size the review to the length of the break:**

| Break length | What to do before continuing |
|---|---|
| Less than 1 week | Re-read the key takeaways of the last chapter you read, then continue. |
| 1 to 3 weeks | Re-take the knowledge checks of the last week (answers in `07-EXERCISE-SOLUTIONS`), re-read the chapter sections you got wrong, then continue. |
| More than 3 weeks | Do the review file of the last completed phase (`phase-N-review.md`), re-take the last weekly assessment, and repeat any week scoring below 70%. |

3. **Restart your projects:** pull the repository, run the tests and start the app with `docker compose up`. Read your last commit messages and your project journal to remember where you stopped.
4. **Re-plan:** update the dates in the tracker and, if needed, use one of the optional buffer weeks described in the study plan.
5. **Start with a small win:** on the first day back, finish one exercise or one small task, not a whole lesson.
