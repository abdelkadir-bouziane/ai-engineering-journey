# Design Document: System Name

A design document describes how a system will be built before it is built. It lets others review the design when changes are still cheap. Used in Week 21 for the final project, and useful for any project larger than a few days of work.

| | |
|---|---|
| **Author** | |
| **Status** | Draft / In review / Approved / Implemented |
| **Last updated** | YYYY-MM-DD |
| **Reviewers** | |

## 1. Summary

Five sentences maximum: what we build, for whom, and the key idea of the design.

## 2. Context and Problem

The current situation, the problem, who has it, and why it matters now.

## 3. Goals and Non-Goals

- **Goals:** measurable outcomes (for example "answer 80% of tier-1 tickets with a draft that agents accept with minor edits").
- **Non-goals:** what is explicitly out of scope, to prevent scope creep.

## 4. Requirements

- **Functional:** what the system must do (user stories or use cases).
- **Non-functional:** latency, availability, cost per request, security, privacy, compliance, scale.
- **AI quality requirements:** target metrics on an evaluation dataset (for example faithfulness >= 0.9).

## 5. High-Level Design

Architecture diagram (C4 context and container levels) and a description of each component and its responsibility.

## 6. Detailed Design

- Data model (entity-relationship diagram, important tables and indexes).
- API contracts (endpoints, request and response schemas, errors).
- AI components: models, prompts, retrieval design, agent graph, tools, guardrails.
- Key flows as sequence diagrams.

## 7. Alternatives Considered

For each major decision, the alternatives and why they were rejected (link to ADRs).

## 8. Evaluation Plan

Datasets, metrics, thresholds, and how evaluation runs in CI.

## 9. Security and Privacy

Threat model (assets, threats, mitigations), data classification, access control, OWASP LLM risks addressed.

## 10. Observability and Operations

Logs, traces, metrics, dashboards, alerts, runbooks, on-call expectations.

## 11. Cost Estimate

Expected request volume, tokens per request, model prices, infrastructure costs; monthly estimate with assumptions.

## 12. Rollout Plan

Milestones, environments, feature flags, migration steps, rollback strategy.

## 13. Risks and Open Questions

| Risk or question | Impact | Mitigation or owner |
|---|---|---|
