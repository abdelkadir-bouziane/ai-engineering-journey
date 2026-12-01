# Study Plan: What to Do Every Day for 24 Weeks

This plan turns the [ROADMAP](ROADMAP.md) into daily work. It is built for **3 to 4 hours per day, 6 days per week**.

---

## How This Plan Works

### The standard week

Every week is planned as **21 hours** (6 days of 3.5 hours). This is the *standard path*.

- **18-hour path (minimum):** skip everything marked *Stretch*. You still cover every required topic.
- **24-hour path (full):** do the *Stretch* exercises and the *Additional challenges*. Recommended when a topic is important for the jobs you target.

### The daily session

A good 3.5-hour session has three blocks:

| Block | Duration | Content |
|---|---|---|
| Warm-up | 10-15 min | Review yesterday's notes, or answer 3 knowledge-check questions from memory |
| Deep work | 2.5-3 h | Reading, a lesson, exercises or project work, with breaks every 50 minutes |
| Close | 10-15 min | Write 3 lines in your learning journal: what I learned, what is unclear, what is next. Commit your code. |

### Theory on the Kindle, practice on the computer

Days that start with *Theory* are reading days: read on your Kindle first, then move to the computer. Do not do the lessons of a topic before you read its chapter. The lessons assume you know the concepts and focus on implementation.

### Labels

- **Core:** required before you move on.
- **Stretch:** optional; use it to reach the 24-hour path.
- **Gate:** the list at the end of each week. Do not start the next week until you can do everything in it.

---

## If You Fall Behind

Falling behind is normal on a 24-week program. Use these rules instead of rushing:

1. **Never skip the theory chapter or the Core lessons.** Skip Stretch items first, then reduce the mini-project to its core features.
2. **Projects can carry over.** Project 1 is revisited in Weeks 13-19 and Project 2 in Weeks 13-17, so unfinished non-core milestones can be completed then.
3. **Use two optional buffer weeks** if you need them: one after Week 8 (to finish Project 1) and one after Week 16 (to consolidate Phase 4). The program then takes 26 weeks, which is better than 24 weeks of shallow learning.
4. **The gate is the real deadline.** If you cannot pass a week's gate, spend 1-2 more days on it.

---

## Phase 1: Foundations (Weeks 1-4)

### Week 1: Advanced Python for AI

**Goal:** a professional Python setup and fluency with the data stack that all AI work relies on.
**Time budget (21.5h):** Setup 1.5h · Theory 3.5h · Lessons 8h · Core exercises 2.5h · Mini-project 2h · Assignment 2.5h · Assessment and review 1.5h
**Read in the ebook:** Ch. 1 (The AI Engineering Landscape), Ch. 2 (Python for Professional AI Development), Ch. 3 (Numerical Computing and Data Manipulation)
**Library:** [Week 1 README](01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 1; Ch. 2 sections 2.1-2.4 | [00-FOUNDATIONS](00-FOUNDATIONS/README.md) setup; Lesson 1.1 | 3.5 |
| 2 | Ch. 2 sections 2.5-2.9 | Lessons 1.2, 1.3; Core exercise 1.1.1 | 3.5 |
| 3 | Ch. 3 sections 3.1-3.6 | Lessons 1.4, 1.5, 1.6 | 3.5 |
| 4 | Ch. 3 sections 3.7-3.11 | Lessons 1.7, 1.8; Core exercises 1.3.2, 1.4.1 and 1.5.1 | 3.5 |
| 5 | - | Mini-project *datakit* (2h); assignment: download, profile and clean the Inside Airbnb data (1.5h) | 3.5 |
| 6 | - | Core exercise 1.2.2 (0.5h); assignment: analysis, report and tests (1h); weekly assessment (1.5h); progress tracker (0.5h) | 3.5 |

**Gate:** you can create a typed, tested Python package with uv; manipulate data with NumPy and pandas without loops; validate data with Pydantic; clean a messy real dataset and explain your cleaning decisions.

### Week 2: Machine Learning Fundamentals

**Goal:** understand and apply the complete classical ML workflow, and evaluate models honestly.
**Time budget (21.5h):** Theory 4.5h · Lessons 7.25h · Core exercises 2.5h · Mini-project 2.5h · Assignment 2h · Assessment 1.5h · Notes and review 1.25h
**Read in the ebook:** Ch. 4 (Mathematics), Ch. 5 (ML Fundamentals), Ch. 6 (Classical Algorithms), Ch. 7 (Features, Evaluation and Model Selection)
**Library:** [Week 2 README](01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 4; Ch. 5 | Lesson 2.1 | 3.5 |
| 2 | Ch. 6 sections 6.1-6.4 (linear models, logistic regression, trees) | Lessons 2.2, 2.3; Core exercises 2.1.1 and 2.3.1 | 3.5 |
| 3 | Ch. 6 sections 6.5-6.11 (ensembles, SVM, k-NN, K-Means, PCA) | Lessons 2.4, 2.5; Core exercise 2.4.1 | 3.5 |
| 4 | Ch. 7 | Lessons 2.6, 2.7 | 3.5 |
| 5 | - | Core exercises 2.6.1 and 2.7.1 (1.25h); mini-project *bank-campaign*, M1 to M6 (2.25h) | 3.5 |
| 6 | - | Mini-project report (0.25h); assignment: price model comparison (2h); weekly assessment (1.5h); progress tracker (0.25h) | 4 |

**Gate:** you can build a leak-free scikit-learn pipeline, choose the right metric for a problem, use cross-validation, diagnose overfitting, and explain why one model beats another.

### Week 3: Deep Learning with PyTorch

**Goal:** understand neural network training from first principles and write clean PyTorch training code.
**Time budget (21h):** Theory 4h · Lessons 8h · Exercises 2.5h · Mini-project and assignment 5.5h · Review 1h
**Read in the ebook:** Ch. 8 (Neural Networks from First Principles), Ch. 9 (Training Deep Neural Networks)
**Library:** [Week 3 README](01-PHASE-1-AI-FOUNDATIONS/WEEK-03-DEEP-LEARNING-PYTORCH/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 8 | Lesson 3.1 (network from scratch) | 3.5 |
| 2 | Ch. 9 first half | Lessons 3.2, 3.3 | 3.5 |
| 3 | Ch. 9 second half | Lesson 3.4 | 3.5 |
| 4 | - | Lessons 3.5, 3.6; Core exercises | 3.5 |
| 5 | - | Mini-project: Fashion-MNIST classifier | 3.5 |
| 6 | - | Assignment: regularization experiment report; assessment; tracker | 3.5 |

**Gate:** you can explain backpropagation with the chain rule, implement a training loop from memory, read learning curves, and save, load and resume a model.

### Week 4: NLP, Transformers and LLM Fundamentals

**Goal:** understand how text becomes tokens, vectors and predictions, and how transformers and LLMs work.
**Time budget (21h):** Theory 4.5h · Lessons 7h · Exercises 2h · Mini-project and assignment 5h · Phase review and assessment 2.5h
**Read in the ebook:** Ch. 10 (NLP Foundations), Ch. 11 (Attention and the Transformer), Ch. 12 (Large Language Models)
**Library:** [Week 4 README](01-PHASE-1-AI-FOUNDATIONS/WEEK-04-NLP-TRANSFORMERS-LLMS/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 10 | Lessons 4.1, 4.2 | 3.5 |
| 2 | Ch. 11 | Lesson 4.3 (self-attention in PyTorch) | 3.5 |
| 3 | Ch. 12 | Lessons 4.4, 4.5 | 3.5 |
| 4 | - | Lessons 4.6 (fine-tuning, Colab recommended), 4.7; Core exercises | 3.5 |
| 5 | - | Mini-project: ticket classifier and reply generator | 3.5 |
| 6 | - | Assignment (*Stretch* if short on time); Phase 1 review; assessment; tracker | 3.5 |

**Gate (end of Phase 1):** you can explain tokenization, embeddings, self-attention and next-token sampling; you know the difference between BERT-style and GPT-style models; you have called an LLM by API and run a local model.

---

## Phase 2: LLM Applications and RAG (Weeks 5-8)

### Week 5: LLM Application Development

**Goal:** build LLM features that are reliable, structured, streaming and cost-aware.
**Time budget (21h):** Theory 4.5h · Lessons 7h · Exercises 2h · Mini-project and assignment 6.5h · Review 1h
**Read in the ebook:** Ch. 13 (Building on LLM APIs), Ch. 14 (Prompt Engineering), Ch. 15 (Structured Outputs and Tool Calling)
**Library:** [Week 5 README](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-05-LLM-APPLICATIONS/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 13 | Lesson 5.1 | 3.5 |
| 2 | Ch. 14 | Lessons 5.2, 5.3 | 3.5 |
| 3 | Ch. 15 | Lesson 5.4 | 3.5 |
| 4 | - | Lessons 5.5, 5.6, 5.7 | 3.5 |
| 5 | - | Core exercises; mini-project *LLM Chat Service*: backend | 3.5 |
| 6 | - | Mini-project: React UI and streaming; assignment; assessment; tracker | 3.5 |

**Gate:** you can call both providers, produce validated structured output, implement a tool-calling loop, stream tokens to a browser, keep a conversation within a token budget, and handle rate limits and failures.

### Week 6: Embeddings and Vector Databases

**Goal:** master semantic search, the retrieval half of RAG.
**Time budget (21h):** Theory 3.5h · Lessons 7h · Exercises 2h · Mini-project and assignment 7h · Review 1.5h
**Read in the ebook:** Ch. 16 (Embeddings and Semantic Similarity), Ch. 17 (Vector Search and Vector Databases)
**Library:** [Week 6 README](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-06-EMBEDDINGS-VECTOR-DATABASES/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 16 | Lessons 6.1, 6.2 | 3.5 |
| 2 | Ch. 17 first half | Lesson 6.3 (pgvector) | 3.5 |
| 3 | Ch. 17 second half | Lessons 6.4, 6.5 | 3.5 |
| 4 | - | Lesson 6.6; Core exercises | 3.5 |
| 5 | - | Mini-project: semantic search engine | 3.5 |
| 6 | - | Assignment: keyword vs semantic vs hybrid report; assessment; tracker | 3.5 |

**Gate:** you can embed and index documents in pgvector with an HNSW index, filter by metadata, implement hybrid search with reciprocal rank fusion, and show with numbers when hybrid search or reranking helps.

### Week 7: RAG Fundamentals (+ Project 1 starts)

**Goal:** build RAG by hand, then with frameworks, and start Major Project 1.
**Time budget (21h):** Theory 2.5h · Lessons 7h · Exercises 1.5h · Project 9h · Review 1h
**Read in the ebook:** Ch. 18 (Retrieval-Augmented Generation)
**Library:** [Week 7 README](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-07-RAG-FUNDAMENTALS/README.md) and [Major Project 1](02-PHASE-2-LLM-APPLICATIONS-RAG/MAJOR-PROJECT-01-ENTERPRISE-KNOWLEDGE-ASSISTANT/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 18 | Lesson 7.1 (RAG from scratch) | 3.5 |
| 2 | - | Lessons 7.2, 7.3, 7.4 | 3.5 |
| 3 | - | Lessons 7.5, 7.6, 7.7; Core exercises | 3.5 |
| 4 | - | Project 1: read the guide (requirements, architecture); M01 skeleton | 3.5 |
| 5 | - | Project 1: M02 authentication and organizations; M03 upload | 3.5 |
| 6 | - | Project 1: M04 extraction, chunking, embeddings; assessment; tracker | 3.5 |

**Gate:** you can explain every step of a RAG pipeline, justify a chunking strategy with evidence, and produce answers with correct citations. Project 1 ingests a PDF into pgvector.

### Week 8: Advanced RAG and Major Project 1

**Goal:** improve retrieval quality and deliver Project 1 v1.
**Time budget (21h):** Theory 2.5h · Lessons 3.5h · Exercises 1h · Project 12h · Phase review and assessment 2h
**Read in the ebook:** Ch. 19 (Advanced Retrieval Techniques), Ch. 20 (Designing an Enterprise Knowledge Assistant)
**Library:** [Week 8 README](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-08-ADVANCED-RAG/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 19 | Lessons 8.1, 8.2 | 3.5 |
| 2 | Ch. 20 | Lessons 8.3, 8.4; Core exercises | 3.5 |
| 3 | - | Project 1: M05 retrieval and grounded answers; M06 conversations | 3.5 |
| 4 | - | Project 1: M07 permissions and access control | 3.5 |
| 5 | - | Project 1: M08 frontend | 3.5 |
| 6 | - | Project 1: M09 advanced retrieval, M10 tests and Docker (*carry over if needed*); Phase 2 review | 3.5 |

**Gate (end of Phase 2):** Project 1 v1 works end to end: two organizations, users with roles, uploaded PDFs, permission-aware cited answers, conversation history, `docker compose up` to run.

> **Optional buffer week:** if M09-M10 are not finished, take a buffer week now or carry them into Weeks 13-14.

---

## Phase 3: AI Agents (Weeks 9-12)

### Week 9: AI Agent Fundamentals

**Goal:** understand agents by building one from scratch, without a framework.
**Time budget (21h):** Theory 3.5h · Lessons 7h · Exercises 2h · Mini-project and assignment 7h · Review 1.5h
**Read in the ebook:** Ch. 21 (From Language Models to Agents), Ch. 22 (Memory, State and Human Oversight)
**Library:** [Week 9 README](03-PHASE-3-AI-AGENTS/WEEK-09-AGENT-FUNDAMENTALS/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 21 | Lesson 9.1 (agent loop from scratch) | 3.5 |
| 2 | - | Lessons 9.2, 9.3 | 3.5 |
| 3 | Ch. 22 | Lesson 9.4 | 3.5 |
| 4 | - | Lessons 9.5, 9.6; Core exercises | 3.5 |
| 5 | - | Mini-project: travel research agent | 3.5 |
| 6 | - | Assignment: memory and approval step; assessment; tracker | 3.5 |

**Gate:** you can implement an agent loop with tools, step limits and budgets; explain ReAct and plan-and-execute; and argue when a fixed workflow is better than an agent.

### Week 10: LangGraph and Advanced Agents

**Goal:** build durable, controllable agent workflows with LangGraph.
**Time budget (21h):** Theory 3.5h · Lessons 8h · Exercises 2h · Mini-project and assignment 6h · Review 1.5h
**Read in the ebook:** Ch. 23 (Graph-Based Agent Orchestration), Ch. 24 (Multi-Agent Systems)
**Library:** [Week 10 README](03-PHASE-3-AI-AGENTS/WEEK-10-LANGGRAPH/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 23 | Lessons 10.1, 10.2 | 3.5 |
| 2 | - | Lessons 10.3, 10.4 | 3.5 |
| 3 | Ch. 24 | Lessons 10.5, 10.6 | 3.5 |
| 4 | - | Lesson 10.7; Core exercises | 3.5 |
| 5 | - | Mini-project: invoice approval workflow | 3.5 |
| 6 | - | Assignment: port the Week 9 agent to LangGraph; assessment; tracker | 3.5 |

**Gate:** you can design a state graph, persist it with a PostgreSQL checkpointer, pause for human approval and resume, recover from tool errors, and build a supervisor with two worker agents.

### Week 11: MCP and External Integrations

**Goal:** connect AI applications to external systems through the Model Context Protocol.
**Time budget (21h):** Theory 2.5h · Lessons 7h · Exercises 2h · Mini-project and assignment 8h · Review 1.5h
**Read in the ebook:** Ch. 25 (The Model Context Protocol)
**Library:** [Week 11 README](03-PHASE-3-AI-AGENTS/WEEK-11-MCP-INTEGRATIONS/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 25 | Lesson 11.1 | 3.5 |
| 2 | - | Lessons 11.2, 11.3 | 3.5 |
| 3 | - | Lessons 11.4, 11.5 | 3.5 |
| 4 | - | Lesson 11.6; Core exercises | 3.5 |
| 5 | - | Mini-project: business systems MCP server | 3.5 |
| 6 | - | Assignment: connect it to a LangGraph agent and a desktop MCP client; read the Project 2 guide; tracker | 3.5 |

**Gate:** you can build an MCP server exposing tools, resources and prompts over stdio and Streamable HTTP, connect an LLM application to it, and explain the main MCP security risks.

### Week 12: Major Project 2 (Autonomous Business Agent)

**Goal:** deliver the procurement operations agent end to end.
**Time budget (21h):** Theory 1.5h · Project 17.5h · Phase review and assessment 2h
**Read in the ebook:** Ch. 26 (Designing Autonomous Business Agents)
**Library:** [Week 12 README](03-PHASE-3-AI-AGENTS/WEEK-12-AUTONOMOUS-AGENT-PROJECT/README.md) and [Major Project 2](03-PHASE-3-AI-AGENTS/MAJOR-PROJECT-02-AUTONOMOUS-BUSINESS-AGENT/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 26 | Review M01-M02 (built in Week 11); M03 policy knowledge base | 3.5 |
| 2 | - | M04 agent graph: understand, retrieve, search, analyze, plan | 3.5 |
| 3 | - | M05 execution and approval gates; M06 persistence and audit | 3.5 |
| 4 | - | M07 authentication, authorization and tool permissions | 3.5 |
| 5 | - | M08 frontend: requests, progress, approval inbox, history | 3.5 |
| 6 | - | M09-M10 errors, logging, tests, Docker (*carry over if needed*); Phase 3 review | 3.5 |

**Gate (end of Phase 3):** a purchase request runs end to end, pauses for approval before committing money, resumes after approval, and leaves a complete audit history.

---

## Phase 4: Production-Ready AI (Weeks 13-16)

### Week 13: LLM and RAG Evaluation

**Goal:** measure quality with numbers, and use them to improve Project 1.
**Time budget (21h):** Theory 2.5h · Lessons 7h · Exercises 2h · Assignment 8h · Review 1.5h
**Read in the ebook:** Ch. 27 (Evaluating LLM and RAG Systems)
**Library:** [Week 13 README](04-PHASE-4-PRODUCTION-AI/WEEK-13-EVALUATION/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 27 | Lessons 13.1, 13.2 | 3.5 |
| 2 | - | Lessons 13.3, 13.4 | 3.5 |
| 3 | - | Lessons 13.5, 13.6, 13.7 | 3.5 |
| 4 | - | Core exercises; assignment: build the golden dataset for Project 1 | 3.5 |
| 5 | - | Assignment: run the evaluation, analyze failures, improve | 3.5 |
| 6 | - | Assignment: re-evaluate, write the report, add the eval to CI; assessment; tracker | 3.5 |

**Gate:** you can build a golden dataset, compute retrieval and generation metrics, calibrate an LLM judge against human labels, and block a regression in CI.

### Week 14: Testing, Observability and Monitoring

**Goal:** make both projects testable and observable.
**Time budget (21h):** Theory 3.5h · Lessons 7h · Exercises 1.5h · Assignment 8h · Review 1h
**Read in the ebook:** Ch. 28 (Testing AI Applications), Ch. 29 (Observability and Monitoring)
**Library:** [Week 14 README](04-PHASE-4-PRODUCTION-AI/WEEK-14-OBSERVABILITY-TESTING/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 28 | Lessons 14.1, 14.2 | 3.5 |
| 2 | - | Lesson 14.3; assignment: tests for Project 1 | 3.5 |
| 3 | Ch. 29 | Lesson 14.4 (Langfuse) | 3.5 |
| 4 | - | Lessons 14.5, 14.6, 14.7 | 3.5 |
| 5 | - | Core exercises; assignment: tracing and dashboards in both projects | 3.5 |
| 6 | - | Assignment: tests for Project 2; assessment; tracker | 3.5 |

**Gate:** both projects have deterministic tests with mocked LLMs, at least one end-to-end test, traces for every LLM call, and a dashboard of tokens, latency, cost and errors.

### Week 15: AI Security

**Goal:** attack your own projects, then defend them.
**Time budget (21h):** Theory 2.5h · Lessons 8h · Exercises 2h · Assignment 7h · Review 1.5h
**Read in the ebook:** Ch. 30 (Securing AI Applications)
**Library:** [Week 15 README](04-PHASE-4-PRODUCTION-AI/WEEK-15-AI-SECURITY/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 30 | Lessons 15.1, 15.2 | 3.5 |
| 2 | - | Lessons 15.3, 15.4 | 3.5 |
| 3 | - | Lessons 15.5, 15.6, 15.7 | 3.5 |
| 4 | - | Lesson 15.8; Core exercises | 3.5 |
| 5 | - | Assignment: threat model and attack both projects | 3.5 |
| 6 | - | Assignment: fix, retest, write the security report; assessment; tracker | 3.5 |

**Gate:** you can demonstrate indirect prompt injection against your own RAG system, explain why no single defense is sufficient, apply layered defenses, and prove that a user can never retrieve another organization's documents.

### Week 16: Performance and Cost Optimization

**Goal:** make Project 1 faster and cheaper, and prove it with measurements.
**Time budget (21h):** Theory 2.5h · Lessons 7h · Exercises 1.5h · Assignment 7h · Phase review and assessment 3h
**Read in the ebook:** Ch. 31 (Performance, Cost and Reliability)
**Library:** [Week 16 README](04-PHASE-4-PRODUCTION-AI/WEEK-16-PERFORMANCE-OPTIMIZATION/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 31 | Lesson 16.1; assignment: baseline measurements | 3.5 |
| 2 | - | Lessons 16.2, 16.3 | 3.5 |
| 3 | - | Lessons 16.4, 16.5 | 3.5 |
| 4 | - | Lessons 16.6, 16.7; Core exercises | 3.5 |
| 5 | - | Assignment: apply optimizations and re-measure | 3.5 |
| 6 | - | Assignment: optimization report; Phase 4 review; assessment; tracker | 3.5 |

**Gate (end of Phase 4):** you have a before-and-after report showing measured changes in latency percentiles, cost per request and quality (quality must not drop).

> **Optional buffer week:** a good moment to consolidate Phase 4 before the infrastructure phase.

---

## Phase 5: Infrastructure, Cloud and MLOps (Weeks 17-20)

### Week 17: Docker and CI/CD

**Goal:** production containers and automated pipelines for both projects.
**Time budget (21h):** Theory 3h · Lessons 7h · Exercises 1.5h · Assignment 8h · Review 1.5h
**Read in the ebook:** Ch. 32 (Containers and Docker), Ch. 33 (CI and CD)
**Library:** [Week 17 README](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-17-DOCKER-CICD/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 32 | Lessons 17.1, 17.2 | 3.5 |
| 2 | - | Lessons 17.3, 17.4, 17.5 | 3.5 |
| 3 | Ch. 33 | Lesson 17.6 | 3.5 |
| 4 | - | Lesson 17.7; Core exercises | 3.5 |
| 5 | - | Assignment: containerize both projects | 3.5 |
| 6 | - | Assignment: GitLab CI/CD pipelines with evaluation gate; assessment; tracker | 3.5 |

**Gate:** both projects build small, non-root images; start with one Compose command; and run lint, tests, evaluation and image builds in CI on every push.

### Week 18: AWS for AI Engineers

**Goal:** deploy Project 1 to AWS securely and cheaply. **Set a billing alarm before anything else.**
**Time budget (21h):** Theory 3h · Lessons 7h · Exercises 1.5h · Assignment 8h · Review 1.5h
**Read in the ebook:** Ch. 34 (Cloud Computing with AWS)
**Library:** [Week 18 README](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-18-AWS/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 34 first half | Lesson 18.1 (account security, budgets, CLI) | 3.5 |
| 2 | Ch. 34 second half | Lessons 18.2, 18.3 | 3.5 |
| 3 | - | Lessons 18.4, 18.5 | 3.5 |
| 4 | - | Lesson 18.6; Core exercises | 3.5 |
| 5 | - | Assignment: deploy Project 1 (ECR, EC2, S3, database) | 3.5 |
| 6 | - | Assignment: security review, documentation, **teardown**; assessment; tracker | 3.5 |

**Gate:** Project 1 runs on AWS with documents in a private S3 bucket, least-privilege IAM roles, restrictive security groups, and a documented teardown procedure.

### Week 19: Kubernetes

**Goal:** run Project 1 on Kubernetes with health checks and scaling.
**Time budget (21h):** Theory 3h · Lessons 8h · Exercises 1.5h · Assignment 7h · Review 1.5h
**Read in the ebook:** Ch. 35 (Kubernetes)
**Library:** [Week 19 README](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-19-KUBERNETES/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 35 first half | Lessons 19.1, 19.2 | 3.5 |
| 2 | Ch. 35 second half | Lessons 19.3, 19.4 | 3.5 |
| 3 | - | Lessons 19.5, 19.6 | 3.5 |
| 4 | - | Lesson 19.7; Core exercises | 3.5 |
| 5 | - | Assignment: deploy Project 1 to kind | 3.5 |
| 6 | - | Assignment: probes, autoscaling, rolling update demo; assessment; tracker | 3.5 |

**Gate:** you can deploy a multi-service application to Kubernetes, configure probes and resource limits, scale it automatically, and perform a rolling update and a rollback.

### Week 20: MLOps and Model Serving

**Goal:** manage the lifecycle of models and serve open models yourself.
**Time budget (21h):** Theory 3.5h · Lessons 8h · Exercises 1.5h · Assignment 5.5h · Phase review and assessment 2.5h
**Read in the ebook:** Ch. 36 (MLOps and the ML Lifecycle), Ch. 37 (Model Serving and Self-Hosted LLMs)
**Library:** [Week 20 README](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-20-MLOPS-MODEL-SERVING/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 36 | Lessons 20.1, 20.2 | 3.5 |
| 2 | - | Lessons 20.3, 20.4, 20.5 | 3.5 |
| 3 | Ch. 37 | Lesson 20.6 | 3.5 |
| 4 | - | Lessons 20.7 (vLLM on a GPU), 20.8; Core exercises | 3.5 |
| 5 | - | Assignment: MLflow experiment, registered and deployed model | 3.5 |
| 6 | - | Assignment: hosted vs self-hosted report; Phase 5 review; assessment; tracker | 3.5 |

**Gate (end of Phase 5):** you can track and register models with MLflow, estimate the GPU memory needed for an LLM, serve one with vLLM through an OpenAI-compatible API, and compare its cost with a hosted API.

---

## Phase 6: Final Project and Career (Weeks 21-24)

### Week 21: Final Architecture and Project Planning

**Goal:** a professional design package before writing any code.
**Time budget (21h):** Theory 2.5h · Lessons 5h · Exercises 1.5h · Design work 10.5h · Review 1.5h
**Read in the ebook:** Ch. 38 (AI System Design)
**Library:** [Week 21 README](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-21-ARCHITECTURE-PLANNING/README.md) and [Final Project](06-PHASE-6-FINAL-PROJECT-CAREER/FINAL-PROJECT-INTEGRATED-AI-PLATFORM/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 38 | Lesson 21.1; choose the subject | 3.5 |
| 2 | - | Lesson 21.2; write the product requirements document | 3.5 |
| 3 | - | Lesson 21.3; system design and diagrams | 3.5 |
| 4 | - | Lesson 21.4; data model, API contracts and ADRs | 3.5 |
| 5 | - | Lesson 21.5; milestones, testing and deployment strategies | 3.5 |
| 6 | - | Core exercises; review the package against the checklist; assessment; tracker | 3.5 |

**Gate:** a design package that another engineer could implement: requirements, architecture, schema, API contracts, ADRs, milestones, test and deployment plans.

### Week 22: Final Project Implementation

**Goal:** build the core of the final project in vertical slices.
**Time budget (21h):** Theory 1.5h · Lesson 1h · Project 17.5h · Review 1h
**Read in the ebook:** Ch. 39 (From Prototype to Production), first half
**Library:** [Week 22 README](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-22-IMPLEMENTATION/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 39 first half | Lesson 22.1; M01 foundation | 3.5 |
| 2 | - | M02 knowledge base | 3.5 |
| 3 | - | M03 ticket intake; M04 answer drafting | 3.5 |
| 4 | - | M05 MCP integrations | 3.5 |
| 5 | - | M06 resolution agent | 3.5 |
| 6 | - | M07 agent console frontend; assessment; tracker | 3.5 |

**Gate:** the main user journey works end to end in a local environment.

### Week 23: Production Readiness

**Goal:** make the final project production-ready and deploy it.
**Time budget (21h):** Theory 1.5h · Lessons 2h · Project 16h · Review 1.5h
**Read in the ebook:** Ch. 39 (From Prototype to Production), second half
**Library:** [Week 23 README](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-23-PRODUCTION-READINESS/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 39 second half | Lessons 23.1, 23.2; M08 tests | 3.5 |
| 2 | - | M09 evaluation and security | 3.5 |
| 3 | - | M10 observability and optimization | 3.5 |
| 4 | - | M11 containerization and cloud deployment | 3.5 |
| 5 | - | M12 documentation and demo | 3.5 |
| 6 | - | Assignment: production readiness report; assessment; tracker | 3.5 |

**Gate:** the final project is deployed, evaluated, monitored, documented and demonstrable in a 5-minute video.

### Week 24: Portfolio and Career Preparation

**Goal:** turn six months of work into interviews and offers.
**Time budget (21h):** Theory 1.5h · Lessons 6h · Portfolio and applications 9h · Mock interviews and final assessment 4.5h
**Read in the ebook:** Ch. 40 (Professional Practice for AI Engineers)
**Library:** [Week 24 README](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-24-CAREER-PREPARATION/README.md) and [08-INTERVIEW-PREPARATION](08-INTERVIEW-PREPARATION/README.md)

| Day | Theory (Kindle) | Practice (computer) | Hours |
|---|---|---|---|
| 1 | Ch. 40 | Lessons 24.1, 24.2, 24.3; polish the three project repositories | 3.5 |
| 2 | - | Lesson 24.4; rewrite CV and LinkedIn | 3.5 |
| 3 | - | Lessons 24.5, 24.6; build a target company list; first applications | 3.5 |
| 4 | - | Lesson 24.7; record project explanations; system design practice | 3.5 |
| 5 | - | Lesson 24.8; two mock interviews (technical and system design) | 3.5 |
| 6 | - | Final skills assessment; plan the next 3 months | 3.5 |

**Gate (end of program):** portfolio public, CV and LinkedIn updated, at least 10 targeted applications sent, two mock interviews completed, final skills assessment passed.

---

## Interview Practice During the Whole Program

Do not wait for Week 24. Every week has an `interview-questions.md` file. On Day 6 of each week, answer three of its questions **out loud**, in under two minutes each, then compare with the model answers. Spoken explanations are a separate skill from understanding, and they need months of practice.

## After a Break

See the main [README of your learning folder](../../README.md#6-resume-the-program-after-a-break) for the resume procedure.
