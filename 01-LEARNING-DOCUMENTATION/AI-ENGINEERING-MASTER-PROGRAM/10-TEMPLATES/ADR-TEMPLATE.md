# ADR-NNN: Title of the Decision

An **architecture decision record (ADR)** captures one important technical decision, its context and its consequences. Write one when a decision is hard to reverse, affects several components, or will make someone ask "why did we do it this way?" later. Store ADRs in `docs/adr/` in your project, numbered in order.

| | |
|---|---|
| **Status** | Proposed / Accepted / Superseded by ADR-MMM / Deprecated |
| **Date** | YYYY-MM-DD |
| **Deciders** | Who made the decision |

## Context

What is the problem? What forces are at play (requirements, constraints, team skills, cost, deadlines)? Write facts, not opinions.

## Options Considered

| Option | Advantages | Disadvantages |
|---|---|---|
| Option A | ... | ... |
| Option B | ... | ... |
| Option C | ... | ... |

## Decision

"We will use Option B, because ..." State the decision clearly and the main reasons.

## Consequences

- **Positive:** what becomes easier.
- **Negative:** what becomes harder, the risks accepted, the technical debt created.
- **Follow-up:** what must be done or monitored because of this decision.

## Validation

How we will know the decision was right (a metric, a benchmark, a review date).

---

**Example (from Major Project 1):** *ADR-002: Use PostgreSQL with pgvector instead of a dedicated vector database.* Context: fewer than 5 million chunks expected, one small team, documents must respect relational permissions. Decision: pgvector, because it keeps vectors, metadata and permissions in one transactional database and avoids synchronizing two stores. Consequence: if the corpus grows by two orders of magnitude, revisit with a benchmark against Qdrant.
