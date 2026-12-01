# Style Guide

The rules every file of the learning library and the ebook follows. They keep 500 files consistent, readable and accurate. You can also use them for your own project documentation.

---

## 1. Audience and Voice

**The reader** is an experienced software engineer (fullstack, 3+ years) who is new to professional AI engineering. Never explain general programming concepts (functions, HTTP, SQL, Git). Always explain AI-specific concepts from the beginning.

**Language:** simple, clear, professional English.

- Short sentences (aim for under 25 words). One idea per paragraph. Paragraphs of 2 to 5 sentences.
- Active voice and second person: "you split the data", not "the data is split".
- American spelling: *optimize, behavior, modeling, artifact*.
- Define every important term the first time it appears, in **bold**, in one plain sentence. Then use it consistently.
- Use an analogy only when it really helps, and say where the analogy stops working.
- Always explain **why** and **when**, not only **how**. For every important choice, give the trade-offs.
- No hype words ("revolutionary", "magic", "game-changer"). No filler ("It is important to note that...").
- Do not present uncertain information as fact. Say "at the time of writing", "usually" or "according to the documentation" when appropriate.

## 2. Terminology

Use these terms consistently across all files.

| Use | Avoid / Notes |
|---|---|
| large language model (LLM) | "AI model" when you mean an LLM specifically |
| retrieval-augmented generation (RAG) | "retrieval augmented generation" (no hyphen) |
| embedding, embedding vector | "vector embedding" as a different concept |
| embedding model | "encoder" unless discussing the architecture |
| vector database, vector index | Say "vector store" only when naming a framework class |
| chunk, chunking | "split", "passage" (except in research citations) |
| tool calling | "function calling" only when naming a provider feature that uses this name |
| agent / workflow | A **workflow** follows a path fixed in code; an **agent** lets the model choose the next step |
| human-in-the-loop (HITL) | "human approval" is fine for the specific action |
| evaluation (eval in code) | "testing" when you mean evaluation of quality |
| golden dataset | "ground truth set" (acceptable once, as a synonym) |
| LLM-as-a-judge | "AI judge" |
| context window | "context length" (acceptable as a synonym once) |
| token | Always explain that a token is not a word |
| prompt injection (direct, indirect) | "jailbreak" is a different, related concept: define both |
| fine-tuning | "training" when you mean fine-tuning a pretrained model |
| inference | "prediction" is fine for classical ML |
| time to first token (TTFT) | Define once per chapter where used |
| p50 / p95 / p99 latency | Define percentiles on first use |
| checkpoint | Two meanings: saved model weights (deep learning) and saved graph state (LangGraph). Always make the meaning clear from context |
| MCP host, client, server | As defined by the MCP specification |

**Product and library names** (exact spelling): Python, NumPy, pandas, scikit-learn, PyTorch, Hugging Face, Transformers (the library), OpenAI, Anthropic, Claude, LangChain, LangGraph, LlamaIndex, FastAPI, Pydantic, SQLAlchemy, PostgreSQL (write "Postgres" only in code and commands), pgvector, Qdrant, Redis, Docker, Docker Compose, GitLab CI/CD, GitHub Actions, AWS, Amazon S3, Amazon EC2, Kubernetes (write "k8s" only in commands), Helm, MLflow, vLLM, Ollama, Langfuse, OpenTelemetry, Ragas, uv, Ruff, mypy, pytest.

## 3. Markdown Conventions (Library)

- One `#` title per file. Then `##` sections, `###` subsections. Do not go deeper than `####`.
- Use ATX headings (`#`), never underlined headings.
- **Relative links only** (`[Week 2](../WEEK-02-MACHINE-LEARNING/README.md)`). Never absolute file paths.
- Code blocks always declare a language: `python`, `typescript`, `bash`, `sql`, `yaml`, `json`, `text`, `mermaid`.
- Tables for comparisons and structured facts; lists for steps and short items; prose for explanations.
- Callouts are block quotes starting with a bold label: `> **Note:**`, `> **Tip:**`, `> **Warning:**`, `> **In practice:**`, `> **Deprecated:**`.
- Hints and model answers are hidden in collapsible blocks:

```markdown
<details>
<summary>Hint 1</summary>

Text of the hint.

</details>
```

- File names: lessons and lowercase files use `kebab-case.md` with a two-digit prefix (`03-chunking-strategies.md`); top-level guides use `UPPERCASE.md`.
- Diagrams: Mermaid (`flowchart`, `sequenceDiagram`, `erDiagram`) in the library. Add a short text explanation after every diagram.

## 4. Lesson Format (Library)

Every lesson follows [LESSON-TEMPLATE.md](LESSON-TEMPLATE.md):

1. **Header:** lesson number and title, estimated time, prerequisites, ebook sections it builds on.
2. **Learning objectives:** 3 to 6 measurable objectives ("Implement...", "Explain...", "Choose...").
3. **Concept recap:** at most about 400 words plus a table of key definitions. The full theory is in the ebook; the recap reminds, it does not replace.
4. **Setup:** dependencies with minimum versions, install commands, environment variables.
5. **Walkthrough:** numbered steps. Every code block is complete and runnable (no `...` placeholders unless clearly marked as "your code here" in an exercise), followed by a *How it works* explanation and the *Expected output*.
6. **Common mistakes:** 3 to 6 concrete mistakes, each with its symptom and its fix.
7. **Best practices:** short, actionable list.
8. **Real-world use cases:** where professionals use this, with concrete examples.
9. **Knowledge check:** 3 to 5 questions, numbered `KC X.Y.N`. Answers in `07-EXERCISE-SOLUTIONS/WEEK-XX/knowledge-check-answers.md`.
10. **Further reading:** at most 3 links, official documentation first.
11. **Verification note** (lessons that use external APIs or fast-moving libraries): "Verified against <documentation link> on <date> with <library> <version>."

## 5. Code Standards

### Python

- Python 3.12+ syntax; projects target 3.13. Type hints on all functions, including return types. Use built-in generics (`list[str]`, `dict[str, int]`) and `X | None`.
- Pydantic v2 for data validation; `pydantic-settings` for configuration. **Never hard-code secrets.** Read API keys from environment variables.
- `pathlib` for paths, f-strings for formatting, `logging` in library and application code (`print` is acceptable in short demo scripts).
- Explicit error handling: catch specific exceptions, add context, never use a bare `except:`.
- Async (`asyncio`, `httpx`, async SDK clients) for I/O-bound services such as LLM APIs and web backends.
- Formatting and linting with Ruff (line length 100). Type checking with mypy or Pyright on projects.
- Tests with pytest. Mock external APIs; never call a paid API in unit tests.
- Reproducibility: fix random seeds in ML code and say so.
- Model names and other provider settings live in configuration, not scattered in code. Default examples use a small, inexpensive model, and the lesson states the approximate cost when a step calls a paid API.
- Dependencies are declared in `pyproject.toml` with minimum versions and locked with `uv.lock`.

### TypeScript and React

- TypeScript `strict` mode, no `any` (use `unknown` and narrow it).
- Function components and hooks. Server state with a data-fetching library or clear custom hooks.
- `fetch` with `AbortController` for cancellable requests (important for streaming).
- Tests with Vitest and Testing Library; end-to-end tests with Playwright.

### Claims about code

- Write "tested with" only for code that was actually run, and give the versions.
- When an API changed recently, show the current form and mention the old form in a `> **Deprecated:**` callout.
- Never invent methods, parameters or behavior. When unsure, check the official documentation or reduce the example to what is certain.

## 6. Exercises, Solutions and Assessments

**Exercise IDs:** `Exercise W.L.N`, where W is the week, L the lesson and N the exercise number (for example `Exercise 6.3.2` is the second exercise of Lesson 6.3). Exercises are grouped by lesson in `exercises.md`.

Each exercise contains:

| Field | Content |
|---|---|
| Level | **Core** (required) or **Stretch** (optional) |
| Time | Estimated minutes |
| Goal | One sentence: what skill it builds |
| Instructions | Clear numbered steps |
| Acceptance criteria | How you know you are done |
| Hints | One to three hints in collapsible blocks, from gentle to specific |
| Additional challenge | Optional harder variation |

**Solutions** live in `07-EXERCISE-SOLUTIONS/WEEK-XX/exercise-solutions.md` with the same IDs. Each solution explains the reasoning, gives complete code, mentions alternative approaches and lists common wrong answers.

**Weekly assessment** (`assessment.md`, about 60-90 minutes, 100 points, pass mark 70):

- Part A: 10 multiple-choice or true/false concept questions (20 points).
- Part B: 5 short-answer questions that require explanations (30 points).
- Part C: 1 practical task (50 points), with a scoring rubric.

Answers and the rubric are in `assessment-answers.md`.

**Interview questions** (`interview-questions.md`): 8 to 12 questions per week, labeled *Fundamental*, *Intermediate* or *Advanced*. Each has a model answer and "what the interviewer is looking for" in a collapsible block, because these are practiced out loud.

## 7. Ebook Chapter Format

The ebook is read on a Kindle. Its source files are in `KINDLE-EBOOK-SOURCE/chapters/`.

**Structure of every chapter:**

```text
# Chapter N: Title                    <- exactly one level-1 heading
(2-4 paragraphs of introduction: why it matters, what you will understand)
## N.1 Section Title                  <- numbered sections
### Subsection Title                  <- unnumbered, optional
## N.k ...
## Key Takeaways                      <- 5-8 bullets, always the last section
```

**Rules:**

- Theory only: no exercises, no installation steps, no schedules, no checklists, no interview banks, no long code listings.
- Code fragments only when they explain an idea better than words, and at most about 12 lines.
- Plain-text diagrams in `text` code blocks, **at most 60 characters wide** so they do not wrap on small screens.
- Tables have **at most 4 columns** and short cells.
- No links to library files (they do not exist inside the ebook). Refer to other chapters in plain text: "as explained in Section 16.2".
- Every term defined in bold must also appear in the glossary (`chapters/99-back-matter/glossary.md`).
- Bullets are used sparingly. Explanations are written as connected prose.
- Target length: 5,000 to 8,000 words per chapter (shorter for narrow topics).
- Callouts: `> **Note:**`, `> **In practice:**`, `> **Warning:**` only.

## 8. Project Documentation Format

Each major project folder contains the files listed below. Together they cover the 22 required elements of a project guide.

| File | Covers |
|---|---|
| `README.md` | Overview, business problem, objectives, how to use the guide, expected final result |
| `01-requirements.md` | Functional and non-functional requirements, features, user stories, scope |
| `02-architecture.md` | Technology stack, system architecture, diagrams, reasoning and ADRs |
| `03-database-schema.md` | Entity-relationship diagram, tables, indexes, migrations |
| `04-api-design.md` | Endpoints, request and response models, errors, authentication |
| `05-setup-and-folder-structure.md` | Folder structure, environment setup, installation |
| `06-implementation-plan.md` | Milestones and tasks, with dependencies and estimates |
| `milestones/MXX-*.md` | Step-by-step implementation with complete code for important components |
| `07-testing-strategy.md` | Test pyramid, test cases, tools, coverage goals |
| `08-security.md` | Threat model, security requirements, controls |
| `09-deployment.md` | Docker, environments, deployment instructions |
| `10-troubleshooting.md` | Common problems and fixes |
| `11-final-result-and-improvements.md` | Definition of done, demo script, possible improvements |

Milestones give complete code for difficult or important components, and precise specifications (interfaces, acceptance criteria, tests to pass) for the rest, so that the learner designs and writes most of the code.

## 9. Accuracy Process

1. Check every library or API usage against the official documentation at the time of writing.
2. Run code examples whenever the environment allows it; record the versions used.
3. Mark deprecated approaches explicitly.
4. Prefer durable concepts over version-specific details in the ebook.
5. Keep terminology identical between the ebook and the library (section 2 of this guide).
6. Run the link checker before considering a batch complete: `python3 tools/check_links.py internal AI-ENGINEERING-MASTER-PROGRAM`.
