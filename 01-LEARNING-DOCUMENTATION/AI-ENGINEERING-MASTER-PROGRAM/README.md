# AI Engineering Master Program

A complete 24-week learning program that takes an experienced fullstack software engineer to a job-ready **Applied AI Engineer / LLM Engineer**, with solid foundations in **AI infrastructure and MLOps**.

The program has two parts that are designed to work together:

| Part | Format | Use it for |
|---|---|---|
| **Theory ebook** | EPUB 3 for Kindle (`AI-Engineering-Complete-Guide.epub`) | Reading and understanding concepts away from the computer |
| **This learning library** | Markdown files, code and projects | Hands-on lessons, exercises, solutions, projects, assessments and interview preparation |

> **Build status:** the library is written phase by phase. Folders that are not written yet contain a README marked *"Status: planned"* that shows the final plan. See [PROJECT-STATUS.md](../../PROJECT-STATUS.md) for the exact state.

---

## 1. Purpose of the Program

AI engineering is the discipline of building reliable software products on top of machine learning models, especially large language models (LLMs). An AI engineer is a software engineer first. What makes the job different is the extra set of skills needed to work with components that are probabilistic, expensive, slow, and sometimes wrong:

- understanding how models learn and why they fail;
- building LLM applications, retrieval-augmented generation (RAG) systems and agents;
- measuring quality with evaluation datasets instead of only unit tests;
- securing systems against new attacks such as prompt injection;
- controlling latency and cost;
- deploying, monitoring and maintaining models and AI services in the cloud.

This program teaches all of these skills in a fixed order. Each phase builds on the previous one and ends with something you can show to an employer.

## 2. Learner Profile and Objectives

**Starting point:** Computer Science engineer with 3+ years of professional fullstack experience (React, TypeScript, Python, FastAPI, Java, Spring Boot, Node.js, PostgreSQL, Kafka, microservices, Docker, GitLab CI/CD), and academic experience with machine learning, neural networks and deep reinforcement learning.

**Target roles (primary):** Applied AI Engineer, LLM Engineer, AI Engineer, AI Software Engineer, AI Agent Engineer.

**Secondary skills:** AI infrastructure, MLOps, model deployment, AI system architecture, LLM optimization and monitoring.

**Long-term goal:** well-paid international remote positions.

**What "job-ready" means at the end of the program.** You can:

1. explain the theory behind the systems you build, from gradient descent to attention to retrieval;
2. design an AI product, justify its architecture and estimate its cost;
3. build it with production practices: typed code, tests, evaluation, security, observability;
4. deploy and operate it with Docker, CI/CD, AWS and Kubernetes;
5. show three serious projects and talk about them convincingly in interviews.

## 3. The Six Phases

| Phase | Weeks | Theme | Main deliverable |
|---|---|---|---|
| 1 | 1-4 | [AI, ML and Deep Learning Foundations](01-PHASE-1-AI-FOUNDATIONS/) | Solid understanding of ML, deep learning, NLP, transformers and LLMs |
| 2 | 5-8 | [LLM Applications and RAG](02-PHASE-2-LLM-APPLICATIONS-RAG/) | **Major Project 1:** Enterprise AI Knowledge Assistant |
| 3 | 9-12 | [AI Agents and Autonomous Systems](03-PHASE-3-AI-AGENTS/) | **Major Project 2:** Autonomous Business Agent |
| 4 | 13-16 | [Production-Ready AI Engineering](04-PHASE-4-PRODUCTION-AI/) | Both projects evaluated, tested, monitored, secured and optimized |
| 5 | 17-20 | [AI Infrastructure, Cloud and MLOps](05-PHASE-5-INFRASTRUCTURE-MLOPS/) | Projects containerized, in CI/CD, deployed on AWS and Kubernetes; MLflow and vLLM experience |
| 6 | 21-24 | [Final Project, Portfolio and Career](06-PHASE-6-FINAL-PROJECT-CAREER/) | **Final integrated project**, portfolio, CV, LinkedIn, interview readiness |

The full week-by-week view is in [ROADMAP.md](ROADMAP.md). The day-by-day schedule is in [STUDY-PLAN.md](STUDY-PLAN.md).

## 4. Repository Structure

```text
AI-ENGINEERING-MASTER-PROGRAM/
├── README.md                  ← you are here
├── ROADMAP.md                 ← phases, weeks, objectives, technologies, deliverables
├── STUDY-PLAN.md              ← what to do each day of each week
├── PROGRESS-TRACKER.md        ← your checklist and weekly self-assessment
├── RESOURCES.md               ← a short, curated list of the best external resources
│
├── 00-FOUNDATIONS/            ← environment setup, accounts and costs, study method, Git workflow
├── 01-PHASE-1-AI-FOUNDATIONS/         ← weeks 1-4
├── 02-PHASE-2-LLM-APPLICATIONS-RAG/   ← weeks 5-8 + Major Project 1
├── 03-PHASE-3-AI-AGENTS/              ← weeks 9-12 + Major Project 2
├── 04-PHASE-4-PRODUCTION-AI/          ← weeks 13-16
├── 05-PHASE-5-INFRASTRUCTURE-MLOPS/   ← weeks 17-20
├── 06-PHASE-6-FINAL-PROJECT-CAREER/   ← weeks 21-24 + Final Project
│
├── 07-EXERCISE-SOLUTIONS/     ← solutions, kept separate so you try first
├── 08-INTERVIEW-PREPARATION/  ← question banks with model answers, system design, coding
├── 09-REFERENCE-MATERIAL/     ← glossary, cheat sheets, decision guides
└── 10-TEMPLATES/              ← style guide and templates (ADR, design doc, reports, reviews)
```

Every week folder has the same layout:

```text
WEEK-XX-NAME/
├── README.md                ← week guide: objectives, prerequisites, reading, plan, skills checklist
├── lessons/                 ← hands-on lessons (concept recap, code, explanations, mistakes, best practices)
├── code/                    ← runnable code used by the lessons
├── exercises.md             ← exercises with hints and additional challenges (solutions are elsewhere)
├── mini-project.md          ← mini-project implementation guide (most weeks)
├── assignment.md            ← the graded deliverable of the week
├── assessment.md            ← final weekly assessment
└── interview-questions.md   ← interview questions with model answers
```

The matching solutions are in `07-EXERCISE-SOLUTIONS/WEEK-XX/`: `exercise-solutions.md`, `knowledge-check-answers.md`, `assessment-answers.md` and `mini-project-solution.md`.

## 5. How the Ebook and the Library Work Together

The theory is written **once**, as the chapters of the ebook. This avoids two versions of the same explanation drifting apart.

- On your **Kindle**, you read the chapters as a book.
- On your **computer**, you can read the same chapters as Markdown in [`../KINDLE-EBOOK-SOURCE/chapters/`](../KINDLE-EBOOK-SOURCE/chapters/). Each week README links directly to its chapters.
- The **lessons** in this library do not repeat the theory. Each lesson starts with a short *concept recap* (a few paragraphs and the key definitions), then moves to practice: complete code, explanations of the code, expected results, common mistakes, best practices and real-world use cases. Each lesson ends with knowledge-check questions.

The recommended loop for every week:

```text
 1. Read the week README (10 minutes)            -> know the goal and the plan
 2. Read the ebook chapters for the week (Kindle) -> understand the concepts
 3. Do the lessons in order (computer)            -> see the concepts in code
 4. Solve the exercises, then check solutions     -> build skill
 5. Build the mini-project or project tasks       -> combine skills
 6. Take the weekly assessment                    -> verify understanding
 7. Update PROGRESS-TRACKER.md                    -> reflect, plan revision
```

## 6. How to Use the Documentation

- **Open the whole `01-LEARNING-DOCUMENTATION` folder in VS Code** and use the Markdown preview (`Ctrl+Shift+V`, or `Ctrl+K V` for a side-by-side preview). All links are relative, so they work offline. Installing the *Markdown Preview Mermaid Support* extension lets you see the architecture diagrams.
- **Follow the week README.** It tells you what to read, which lessons to do, and what you must master before you move on.
- **Write your own code in `03-PRACTICAL-PROJECTS/`** (outside this library), never inside the library. Keep the library clean so that you can update it.
- **Try every exercise before you open its solution.** Hints are hidden in collapsible blocks. Open them one at a time.
- **Labels used everywhere:**

| Label | Meaning |
|---|---|
| **Core** | Required. Do it before moving on. |
| **Stretch** | Optional. Do it if you have time (the 24-hour version of the week). |
| **Hint** | A nudge, hidden in a collapsible block. |
| **Solution** | Always in `07-EXERCISE-SOLUTIONS/`, never next to the exercise. |
| **Additional challenge** | A harder variation for deeper practice. |

## 7. How to Use the Ebook

The ebook is in `02-KINDLE-EBOOK/AI-Engineering-Complete-Guide.epub` (at the top of your learning folder). Instructions for sending it to your Kindle are in the main [README of your learning folder](../../README.md#2-read-the-ebook-on-your-kindle). Each week README tells you exactly which chapters to read, and each chapter has numbered sections, so the lessons can point to specific parts of the theory.

## 8. How to Track Progress

Use [PROGRESS-TRACKER.md](PROGRESS-TRACKER.md):

1. Tick the boxes (`- [ ]` becomes `- [x]`) as you finish chapters, lessons, exercises and projects.
2. At the end of each week, record your hours, your assessment score and a confidence rating, and answer the four self-assessment questions.
3. Add anything you did not fully understand to *Topics to revise*, and review that list at the start of the next week.
4. Commit the tracker to Git every week, so that you can see your progress over time.

## 9. How to Complete the Projects

The program contains three large projects and many mini-projects.

| Project | Weeks | Documentation | Your code |
|---|---|---|---|
| Enterprise AI Knowledge Assistant | 7-8, improved in 13-19 | [MAJOR-PROJECT-01](02-PHASE-2-LLM-APPLICATIONS-RAG/MAJOR-PROJECT-01-ENTERPRISE-KNOWLEDGE-ASSISTANT/) | `03-PRACTICAL-PROJECTS/01-ENTERPRISE-AI-KNOWLEDGE-ASSISTANT/` |
| Autonomous Business Agent | 11-12, improved in 13-17 | [MAJOR-PROJECT-02](03-PHASE-3-AI-AGENTS/MAJOR-PROJECT-02-AUTONOMOUS-BUSINESS-AGENT/) | `03-PRACTICAL-PROJECTS/02-AUTONOMOUS-BUSINESS-AGENT/` |
| Final Integrated AI Project | 21-23 | [FINAL-PROJECT](06-PHASE-6-FINAL-PROJECT-CAREER/FINAL-PROJECT-INTEGRATED-AI-PLATFORM/) | `03-PRACTICAL-PROJECTS/03-FINAL-INTEGRATED-AI-PROJECT/` |

Each project guide explains the business problem, requirements, architecture and the reasons behind it, the database schema, the API design, the folder structure, and then breaks the work into **milestones** of a few hours each. The guides give complete code for the difficult or important components, and clear specifications for the rest, so that you design and write most of the application yourself. Each project lives in its own Git repository from day one, because these repositories become your portfolio.

## 10. Conventions

- **Python:** 3.13 recommended (3.12 or newer required), managed with `uv`. Code uses type hints everywhere.
- **Frontend:** React + TypeScript + Vite.
- **Backend:** FastAPI + Pydantic v2 + SQLAlchemy 2 + PostgreSQL (with pgvector).
- **LLM providers:** OpenAI and Anthropic through their official SDKs, behind a small provider interface; local models through Ollama when you want to avoid API costs.
- **Diagrams:** Mermaid in the library (renders on GitHub and in VS Code with an extension), plain text diagrams in the ebook.
- **Writing rules:** see [10-TEMPLATES/STYLE-GUIDE.md](10-TEMPLATES/STYLE-GUIDE.md).

## 11. Where to Start

1. Read [ROADMAP.md](ROADMAP.md) (15 minutes).
2. Read [00-FOUNDATIONS/README.md](00-FOUNDATIONS/README.md) and set up your environment.
3. Read the introduction of the ebook ("How to Use This Book").
4. Open [Week 1](01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/README.md) and follow [STUDY-PLAN.md](STUDY-PLAN.md).
