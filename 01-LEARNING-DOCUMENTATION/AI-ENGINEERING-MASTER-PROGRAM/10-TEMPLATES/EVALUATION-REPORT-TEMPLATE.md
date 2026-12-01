# Evaluation Report: System Name, Version X

An evaluation report records how well an AI system performs on a fixed dataset, what fails, and what changed between versions. Used from Week 13 onward. Keep reports in `docs/evaluation/` and never overwrite old ones: comparing versions is the point.

| | |
|---|---|
| **Date** | YYYY-MM-DD |
| **System version** | Git commit or tag |
| **Dataset** | Name, version, number of examples, how it was built |
| **Models** | Generation model, embedding model, judge model (with versions) |

## 1. Summary

Three to five sentences: overall result, the most important failure mode, the recommended next step.

## 2. Setup

- Configuration evaluated (chunk size, top-k, reranker, prompt version, temperature).
- How metrics were computed (library, judge prompt, number of runs).
- Known limitations of the evaluation itself.

## 3. Results

### Retrieval

| Metric | Value | Previous version | Change |
|---|---|---|---|
| Recall@5 | | | |
| Precision@5 | | | |
| MRR | | | |
| NDCG@10 | | | |

### Generation

| Metric | Value | Previous version | Change |
|---|---|---|---|
| Faithfulness | | | |
| Answer relevance | | | |
| Citation accuracy | | | |
| Refusal correctness | | | |

### Operational

| Metric | Value |
|---|---|
| p50 / p95 latency | |
| Average cost per question | |
| Average input / output tokens | |

## 4. Failure Analysis

Group failures by cause (retrieval miss, wrong chunk ranked first, answer not grounded, wrong refusal, formatting). For each group: count, two representative examples, probable root cause.

| Failure category | Count | Example IDs | Probable cause |
|---|---|---|---|

## 5. Changes Made and Their Effect

| Change | Hypothesis | Metric affected | Result |
|---|---|---|---|

## 6. Judge Calibration (if an LLM judge is used)

Agreement between the judge and human labels on a sample (for example Cohen's kappa or percentage agreement), and the known biases.

## 7. Conclusions and Next Steps

What to fix next, what to monitor in production, and whether this version can be released.
