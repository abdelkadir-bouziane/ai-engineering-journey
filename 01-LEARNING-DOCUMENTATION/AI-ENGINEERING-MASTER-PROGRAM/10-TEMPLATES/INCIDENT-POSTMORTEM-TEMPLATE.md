# Incident Postmortem: Short Title

A postmortem is a blameless written analysis of an incident. Its goal is to learn and prevent recurrence, not to find someone to blame. Used in Weeks 14 and 23 (for simulated incidents), and a skill interviewers often ask about.

| | |
|---|---|
| **Date of incident** | YYYY-MM-DD |
| **Duration** | From detection to resolution |
| **Severity** | SEV1 (critical) / SEV2 (major) / SEV3 (minor) |
| **Author** | |
| **Status** | Draft / Reviewed / Actions complete |

## 1. Summary

What happened, the impact, and how it was resolved, in three to five sentences.

## 2. Impact

Users affected, requests failed, wrong answers served, cost incurred, data exposed (if any).

## 3. Timeline

| Time (UTC) | Event |
|---|---|
| | First symptom |
| | Alert fired / issue reported |
| | Investigation steps |
| | Mitigation applied |
| | Resolved |

## 4. Root Cause

The technical cause, and the conditions that allowed it (the "five whys"). AI-specific causes include: a provider model update, a prompt change, a drop in retrieval quality after re-indexing, a rate limit, a context window overflow, a prompt injection.

## 5. Detection

How the incident was detected, and how it could have been detected earlier (missing alert, missing evaluation, missing trace).

## 6. Resolution

What was done to mitigate and then fix the problem.

## 7. What Went Well / What Went Badly / Where We Were Lucky

## 8. Action Items

| Action | Type (prevent / detect / mitigate) | Owner | Due date | Status |
|---|---|---|---|---|
