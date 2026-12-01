# Project Name

One sentence that says what the product does and for whom.

<!-- Badges (optional): CI status, coverage, license. -->

![Screenshot or short GIF of the main screen](docs/images/screenshot.png)

## The Problem

Two or three sentences on the business problem. Recruiters and hiring managers read this first: make it concrete.

## What It Does

- Feature 1, in user terms.
- Feature 2.
- Feature 3.

**Demo:** link to a 3-5 minute video, and to a live deployment if there is one.

## Architecture

```mermaid
flowchart LR
    U[User] --> FE[React frontend]
    FE --> API[FastAPI backend]
    API --> DB[(PostgreSQL + pgvector)]
    API --> LLM[LLM provider]
```

One paragraph explaining the main components and how a request flows through them. Link to `docs/architecture.md` for details and to `docs/adr/` for the decision records.

## Key Engineering Decisions

| Decision | Why |
|---|---|
| e.g. pgvector instead of a dedicated vector DB | One database for data, permissions and vectors ([ADR-002](docs/adr/002-pgvector.md)) |

## Quality: Evaluation, Testing and Security

- **Evaluation:** dataset size, metrics and current results (for example: Recall@5 = 0.91, faithfulness = 0.94). Link to the evaluation report.
- **Tests:** what is covered and how to run them.
- **Security:** main threats addressed (prompt injection, tenant isolation, secrets).
- **Observability:** tracing and dashboards.

## Performance and Cost

Measured latency (p50/p95), cost per request, and the optimizations applied.

## Tech Stack

Backend, frontend, AI, data, infrastructure, in one short table or list.

## Getting Started

```bash
git clone <repository-url>
cd <project>
cp .env.example .env   # add your API keys
docker compose up --build
```

Then open `http://localhost:5173`. Default demo users and data, if any.

## Running Tests

```bash
uv run pytest
npm --prefix frontend test
```

## Project Structure

A short tree of the main folders.

## Roadmap and Known Limitations

Honest list of what is missing and what you would do next.

## License

Choose a license (for example MIT) or state that the code is for portfolio purposes.
