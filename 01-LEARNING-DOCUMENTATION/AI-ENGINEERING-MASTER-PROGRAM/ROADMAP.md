# Roadmap: 24 Weeks to Applied AI Engineer

This roadmap is the overview of the whole program: six phases, 24 weeks, about 500 hours. It shows what you learn each week, which technologies you use, what you deliver, and how the subjects depend on each other.

For the daily schedule, see [STUDY-PLAN.md](STUDY-PLAN.md). For your personal checklist, see [PROGRESS-TRACKER.md](PROGRESS-TRACKER.md).

---

## The Program at a Glance

```text
 PHASE 1  Weeks 1-4    FOUNDATIONS         Python for AI -> ML -> Deep Learning -> NLP, Transformers, LLMs
    |
 PHASE 2  Weeks 5-8    LLM APPS + RAG      LLM APIs -> Embeddings, Vector DBs -> RAG -> Advanced RAG
    |                                       ==> MAJOR PROJECT 1: Enterprise AI Knowledge Assistant
 PHASE 3  Weeks 9-12   AGENTS              Agent fundamentals -> LangGraph -> MCP
    |                                       ==> MAJOR PROJECT 2: Autonomous Business Agent
 PHASE 4  Weeks 13-16  PRODUCTION AI       Evaluation -> Testing, Observability -> Security -> Performance, Cost
    |                                       (applied to Projects 1 and 2)
 PHASE 5  Weeks 17-20  INFRA + MLOPS       Docker, CI/CD -> AWS -> Kubernetes -> MLOps, Model Serving
    |                                       (Projects deployed to the cloud)
 PHASE 6  Weeks 21-24  CAPSTONE + CAREER   Design -> Build -> Production readiness -> Portfolio, Interviews
                                            ==> FINAL INTEGRATED PROJECT + job applications
```

**Time budget:** 3 to 4 hours per day, 6 days per week, so 18 to 24 hours per week. The plan is built on a **standard week of 21 hours**. Items marked *Stretch* fill the 24-hour version; skipping them gives the 18-hour version.

**How the time is spent over the whole program (approximate):**

| Activity | Share | Hours (of ~500) |
|---|---|---|
| Theory (ebook reading) | 18% | 90 |
| Guided lessons (coding along) | 30% | 150 |
| Exercises | 10% | 50 |
| Mini-projects, assignments and major projects | 35% | 175 |
| Assessments, review and reflection | 7% | 35 |

Projects take the largest share on purpose. Employers hire AI engineers for what they can build, and building is also how theory turns into skill.

---

## Phase 1: AI, Machine Learning and Deep Learning Foundations (Weeks 1-4)

**Goal:** understand how machine learning works, from data to trained model, well enough to reason about any model you use later, including LLMs.

**Why this phase comes first:** without it, LLMs are a black box. With it, you understand tokens, embeddings, sampling, overfitting and evaluation, which are the concepts behind every later decision.

| Week | Focus | Key topics | Technologies | Ebook | Deliverables |
|---|---|---|---|---|---|
| **1** | [Advanced Python for AI](01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/README.md) | Environments and dependencies, project structure, type hints, Pydantic, NumPy, pandas, preprocessing, visualization, notebooks, clean code | Python 3.13, uv, Ruff, mypy, pytest, NumPy, pandas, Matplotlib, seaborn, Jupyter, Pydantic | Ch. 1-3 | *datakit* utility package; cleaned and analyzed real dataset (Inside Airbnb) as a small data-analysis app |
| **2** | [Machine Learning Fundamentals](01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/README.md) | Supervised and unsupervised learning, classification, regression, clustering, train/validation/test, overfitting, bias and variance, feature engineering, scaling, evaluation, cross-validation; linear and logistic regression, decision trees, random forest, gradient boosting, K-Means, SVM | scikit-learn | Ch. 4-7 | End-to-end prediction project on real bank marketing data, and a model comparison report on Inside Airbnb prices |
| **3** | [Deep Learning with PyTorch](01-PHASE-1-AI-FOUNDATIONS/WEEK-03-DEEP-LEARNING-PYTORCH/README.md) | Perceptrons, MLPs, activations, losses, gradient descent, backpropagation, optimizers, training loops, batches and epochs, regularization, dropout, GPU, tensors, models, pipelines | NumPy, PyTorch (CPU or GPU), optional Google Colab | Ch. 8-9 | Neural network from scratch; Fashion-MNIST classifier with saved weights; regularization experiment report |
| **4** | [NLP, Transformers and LLM Fundamentals](01-PHASE-1-AI-FOUNDATIONS/WEEK-04-NLP-TRANSFORMERS-LLMS/README.md) | Text preprocessing, tokenization, embeddings, attention, self-attention, transformers, encoders and decoders, BERT and GPT, pretraining and fine-tuning, context windows, temperature, top-p, inference, LLM APIs | Hugging Face Transformers and Tokenizers, PyTorch, tiktoken, OpenAI and Anthropic SDKs, Ollama | Ch. 10-12 | Self-attention implementation; fine-tuned classifier; ticket classifier and reply generator app |

**Phase 1 checkpoint:** `phase-1-review.md` in Week 4. You should be able to explain, without notes, how a transformer turns a prompt into the next token, and why a model can perform well in training and badly in production.

---

## Phase 2: LLM Application Development and RAG (Weeks 5-8)

**Goal:** build reliable LLM-powered applications, and master retrieval-augmented generation, the most common architecture in enterprise AI.

| Week | Focus | Key topics | Technologies | Ebook | Deliverables |
|---|---|---|---|---|---|
| **5** | [LLM Application Development](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-05-LLM-APPLICATIONS/README.md) | LLM APIs, prompt engineering, system and user prompts, structured and JSON outputs, function and tool calling, streaming, conversation history, context management, error handling, rate limits, cost management, reliability | OpenAI SDK, Anthropic SDK, FastAPI, Pydantic, React, Server-Sent Events | Ch. 13-15 | *LLM Chat Service*: FastAPI API with streaming, structured outputs and a React chat UI |
| **6** | [Embeddings and Vector Databases](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-06-EMBEDDINGS-VECTOR-DATABASES/README.md) | Embeddings, semantic similarity, cosine similarity, vector search, approximate nearest neighbors, vector databases, indexing, metadata filtering, hybrid search, reranking | PostgreSQL + pgvector, Qdrant, sentence-transformers, embedding APIs, Docker | Ch. 16-17 | Semantic search engine; keyword vs semantic vs hybrid comparison report |
| **7** | [RAG Fundamentals](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-07-RAG-FUNDAMENTALS/README.md) | RAG architecture, ingestion, PDF processing, text extraction, chunking, chunk size and overlap, metadata, embeddings, vector storage, retrieval, context construction, grounded generation, citations, evaluation basics; RAG without frameworks, then with LangChain and LlamaIndex | pypdf / PyMuPDF / Docling, LangChain, LlamaIndex, pgvector | Ch. 18 | RAG from scratch; **Project 1 milestones M01-M04** |
| **8** | [Advanced RAG and Major Project 1](02-PHASE-2-LLM-APPLICATIONS-RAG/WEEK-08-ADVANCED-RAG/README.md) | Hybrid retrieval, reranking, query rewriting, query expansion, multi-query, metadata filtering, contextual retrieval, parent-child retrieval, retrieval optimization, failure analysis | Cross-encoder rerankers, PostgreSQL full-text search, React | Ch. 19-20 | **Project 1 milestones M05-M10: Enterprise AI Knowledge Assistant v1** |

### Major Project 1: Enterprise AI Knowledge Assistant

A multi-tenant product that lets organizations upload internal documents and ask questions about them, with answers grounded in those documents and cited. It includes authentication, organization and role permissions, document-level access control, conversation history, a React + TypeScript frontend, a FastAPI backend, PostgreSQL with pgvector, logging, error handling, tests and Docker. [Project guide](02-PHASE-2-LLM-APPLICATIONS-RAG/MAJOR-PROJECT-01-ENTERPRISE-KNOWLEDGE-ASSISTANT/README.md).

---

## Phase 3: AI Agents and Autonomous Systems (Weeks 9-12)

**Goal:** build agents that plan, use tools, keep state, and work safely with humans, and know when *not* to use an agent.

| Week | Focus | Key topics | Technologies | Ebook | Deliverables |
|---|---|---|---|---|---|
| **9** | [AI Agent Fundamentals](03-PHASE-3-AI-AGENTS/WEEK-09-AGENT-FUNDAMENTALS/README.md) | LLM vs agent, agent architecture, reasoning and planning, tool usage, function calling, agent loops, short-term and long-term memory, state, decision-making, limitations, human-in-the-loop | OpenAI and Anthropic tool calling, free public APIs, overview of agent frameworks | Ch. 21-22 | Agent loop from scratch; multi-step travel research agent |
| **10** | [LangGraph and Advanced Agents](03-PHASE-3-AI-AGENTS/WEEK-10-LANGGRAPH/README.md) | Graph-based architecture, nodes and edges, state graphs, conditional routing, checkpointing, persistence, human approval, error recovery, workflows, multi-agent systems, supervisor pattern, collaboration, when to use agents | LangGraph, PostgreSQL checkpointer | Ch. 23-24 | Invoice approval workflow with persistence and human approval |
| **11** | [MCP and External Integrations](03-PHASE-3-AI-AGENTS/WEEK-11-MCP-INTEGRATIONS/README.md) | Model Context Protocol, architecture, clients and servers, tools, resources, prompts, transports, authentication and permissions, API integrations, security | MCP Python SDK, MCP Inspector, LangChain MCP adapters | Ch. 25 | Business systems MCP server (reused in Project 2) |
| **12** | [Major Project 2](03-PHASE-3-AI-AGENTS/WEEK-12-AUTONOMOUS-AGENT-PROJECT/README.md) | Applying everything to a business workflow | LangGraph, MCP, FastAPI, React, PostgreSQL | Ch. 26 | **Autonomous Business Agent v1** |

### Major Project 2: Autonomous Business Agent

A **procurement operations agent**. An employee submits a purchase request in plain language ("We need 15 laptops for the new Paris hires before March"). The agent understands the request, retrieves the purchasing policy from internal documents, checks inventory, approved vendors and budgets through MCP-connected systems, plans the purchase, executes the steps, asks a manager or the finance team for approval before any sensitive action (such as committing money), records every step in an audit history, and reports the result. [Project guide](03-PHASE-3-AI-AGENTS/MAJOR-PROJECT-02-AUTONOMOUS-BUSINESS-AGENT/README.md).

---

## Phase 4: Production-Ready AI Engineering (Weeks 13-16)

**Goal:** turn working demos into products that you can trust: measured, tested, observable, secure, fast and affordable. Every week of this phase is applied to Projects 1 and 2.

| Week | Focus | Key topics | Technologies | Ebook | Deliverables |
|---|---|---|---|---|---|
| **13** | [LLM and RAG Evaluation](04-PHASE-4-PRODUCTION-AI/WEEK-13-EVALUATION/README.md) | Why evaluation is hard, evaluation and golden datasets, Precision@K, Recall@K, MRR, NDCG, answer relevance, faithfulness, groundedness, hallucination detection, LLM-as-a-judge, pipelines, regression testing | Ragas, pytest, custom evaluation harness | Ch. 27 | Evaluation dataset and evaluation report for Project 1, with measured improvements |
| **14** | [Testing, Observability and Monitoring](04-PHASE-4-PRODUCTION-AI/WEEK-14-OBSERVABILITY-TESTING/README.md) | Unit, integration and end-to-end tests, testing LLM apps, mocking LLM APIs, tracing, logging, metrics, token usage, latency, error monitoring, production debugging | pytest, Testcontainers, Playwright, Langfuse, OpenTelemetry, Prometheus, Grafana | Ch. 28-29 | Both projects fully tested and traced |
| **15** | [AI Security](04-PHASE-4-PRODUCTION-AI/WEEK-15-AI-SECURITY/README.md) | Prompt injection (direct and indirect), data leakage, sensitive information, insecure tool use, excessive agency, input and output validation, access control, secure retrieval, OWASP Top 10 for LLM Applications, security testing | OWASP guidance, Presidio, promptfoo, garak | Ch. 30 | Security audit, fixes and a prompt-injection test suite for both projects |
| **16** | [Performance and Cost Optimization](04-PHASE-4-PRODUCTION-AI/WEEK-16-PERFORMANCE-OPTIMIZATION/README.md) | Latency, tokens, prompts, caching, semantic caching, batching, streaming, model selection and routing, rate limits, parallelism, retrieval optimization, cost monitoring, reliability, scalability | Redis, provider prompt caching, Locust or k6 | Ch. 31 | Before-and-after optimization report for Project 1 |

**Phase 4 checkpoint:** `phase-4-review.md` in Week 16.

---

## Phase 5: AI Infrastructure, Cloud and MLOps (Weeks 17-20)

**Goal:** deploy, operate and maintain AI applications and models in real cloud environments.

| Week | Focus | Key topics | Technologies | Ebook | Deliverables |
|---|---|---|---|---|---|
| **17** | [Docker and CI/CD](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-17-DOCKER-CICD/README.md) | Dockerfiles, images and containers, Compose, networking, volumes, environment variables, secrets, production containers, CI/CD, automated tests, build and deployment pipelines | Docker, Docker Compose, GitLab CI/CD (plus GitHub Actions for portfolio repositories) | Ch. 32-33 | Both projects containerized with CI/CD pipelines |
| **18** | [AWS for AI Engineers](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-18-AWS/README.md) | Cloud fundamentals, IAM, EC2, S3, ECR, networking, security groups, load balancing, environments, deployment architecture, cost management | AWS CLI, IAM, VPC, EC2, S3, ECR, RDS, ALB, Secrets Manager, AWS Budgets | Ch. 34 | Project 1 deployed on AWS with documents in S3 |
| **19** | [Kubernetes](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-19-KUBERNETES/README.md) | Pods, Deployments, Services, ConfigMaps, Secrets, persistent volumes, Ingress and Gateway API, scaling, health checks, resource limits, rolling updates, architecture | kind, kubectl, Helm, metrics-server | Ch. 35 | Project 1 running on Kubernetes with probes and autoscaling |
| **20** | [MLOps and Model Serving](05-PHASE-5-INFRASTRUCTURE-MLOPS/WEEK-20-MLOPS-MODEL-SERVING/README.md) | ML lifecycle, versioning, experiment tracking, model registries, deployment, serving, GPU inference, monitoring, drift, reproducibility, deployment strategies, self-hosted models | MLflow, vLLM, Ollama, Evidently, Google Colab or a rented GPU | Ch. 36-37 | MLflow-tracked experiment, deployed model, vLLM experiment, hosted vs self-hosted report |

**Phase 5 checkpoint:** `phase-5-review.md` in Week 20.

---

## Phase 6: Final Project, Portfolio and Career Preparation (Weeks 21-24)

**Goal:** prove everything in one integrated product, then turn your work into job offers.

| Week | Focus | Key topics | Ebook | Deliverables |
|---|---|---|---|---|
| **21** | [Architecture and Planning](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-21-ARCHITECTURE-PLANNING/README.md) | Product requirements, architecture, system design, database schema, API contracts, technology choices, milestones, testing and deployment strategies | Ch. 38 | Complete design package (PRD, design document, ADRs, plan) |
| **22** | [Implementation](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-22-IMPLEMENTATION/README.md) | Backend, frontend, AI components, RAG, agent workflows, integrations, database, authentication, testing | Ch. 39 | Final project milestones M01-M07 |
| **23** | [Production Readiness](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-23-PRODUCTION-READINESS/README.md) | Security, evaluation, observability, performance and cost, Docker, deployment, documentation, error handling, reliability | Ch. 39 | Final project milestones M08-M12 and production readiness report |
| **24** | [Portfolio and Career](06-PHASE-6-FINAL-PROJECT-CAREER/WEEK-24-CAREER-PREPARATION/README.md) | GitHub portfolio, documentation, READMEs, diagrams, CV, LinkedIn, international remote applications, technical, LLM, system design and coding interviews, explaining projects, negotiation | Ch. 40 | Published portfolio, CV, LinkedIn profile, mock interviews, final skills assessment |

### Final Integrated Project

The default subject is a **Customer Support Operations Platform**: a multi-tenant product where incoming support tickets are classified and routed, answers are drafted from a knowledge base with citations, and a resolution agent uses MCP-connected systems (CRM, billing, issue tracker) to resolve tickets, with human approval for refunds and other sensitive actions. It combines LLMs, RAG, agents, tool calling, MCP, backend APIs, a database, authentication, monitoring, evaluation, security, Docker and cloud deployment. Week 21 also offers two alternative subjects if you prefer a different domain. [Project guide](06-PHASE-6-FINAL-PROJECT-CAREER/FINAL-PROJECT-INTEGRATED-AI-PLATFORM/README.md).

---

## How the Subjects Depend on Each Other

You can only skip ahead safely if you already master what an arrow points from.

```text
Python, NumPy, pandas (W1)
   └─> ML fundamentals, evaluation (W2)
          └─> Neural networks, PyTorch (W3)
                 └─> Tokenization, embeddings, attention, transformers, LLMs (W4)
                        ├─> LLM APIs, prompts, structured outputs, tool calling (W5)
                        │      ├─> Agents (W9) ─> LangGraph (W10) ─> MCP (W11) ─> Project 2 (W12)
                        │      └─────────────────────────────────────────────┐
                        └─> Embeddings, vector search (W6)                     │
                               └─> RAG (W7) ─> Advanced RAG + Project 1 (W8)  │
                                                   │                          │
                        Evaluation (W13) <─────────┴──────────────────────────┘
                           └─> Testing, observability (W14) ─> Security (W15) ─> Performance (W16)
                                  └─> Docker, CI/CD (W17) ─> AWS (W18) ─> Kubernetes (W19)
                        ML lifecycle (W2-W3) ─────────────────────────────> MLOps, serving (W20)
                                  └─> Final project (W21-W23) ─> Career (W24)
```

Three dependencies are especially important:

1. **Week 2 evaluation concepts come back in Week 13.** Train/test splits, overfitting and metrics are the same ideas applied to LLMs.
2. **Week 5 tool calling is the foundation of every agent** in Weeks 9-12.
3. **Weeks 13-19 improve the existing projects** instead of building new ones. This mirrors real work, where most effort goes into making a first version reliable.

---

## Technology Stack and Why It Was Chosen

| Area | Choice | Why |
|---|---|---|
| Language | Python 3.13 (3.12+) | The language of the AI ecosystem; 3.13 is mature and widely supported by AI libraries |
| Environments | uv | Fast, reproducible environments and lockfiles; the modern default in the Python community. `pip` + `venv` are also taught |
| Data | NumPy, pandas | Universal foundations; every ML library speaks NumPy |
| Classical ML | scikit-learn | The reference library for classical ML, with a consistent API |
| Deep learning | PyTorch | Dominant in research and industry; used by Hugging Face and vLLM |
| NLP models | Hugging Face Transformers | The standard hub and library for open models |
| LLM APIs | OpenAI and Anthropic SDKs | The two most requested providers in job descriptions; learning both prevents lock-in |
| Local models | Ollama, then vLLM | Ollama for free local development; vLLM for production-grade self-hosted serving |
| Backend | FastAPI, Pydantic v2, SQLAlchemy 2 | You already know FastAPI; async support suits LLM I/O; Pydantic is central to structured outputs |
| Frontend | React, TypeScript, Vite | Your strongest stack; lets you build real products, not notebooks |
| Database | PostgreSQL + pgvector | One database for relational data, full-text search and vectors; simplest correct choice for most products |
| Dedicated vector DB | Qdrant | Taught for comparison: when a dedicated engine is worth its extra operational cost |
| RAG frameworks | LangChain, LlamaIndex | Widely used; taught after building RAG by hand so that you understand what they do |
| Agents | LangGraph | Explicit, testable graphs with persistence and human-in-the-loop built in |
| Integrations | Model Context Protocol (MCP) | The open standard for connecting AI applications to tools and data |
| Evaluation | Ragas + custom harness | A standard library plus the understanding to build your own metrics |
| Observability | Langfuse, OpenTelemetry | Langfuse is open source and specialized for LLMs; OpenTelemetry is the industry standard |
| Containers and CI | Docker, GitLab CI/CD | Matches your professional experience; GitHub Actions shown for public portfolio repositories |
| Cloud | AWS | The most requested cloud in job descriptions |
| Orchestration | Kubernetes (kind locally) | The industry standard; a local cluster keeps cost at zero |
| MLOps | MLflow | Open source, widely adopted, covers tracking, registry and serving |

Exact library versions are pinned in each week's lessons and checked against official documentation at the time of writing. When a library changes after that, the lesson notes say how to adapt.

---

## Milestones and Checkpoints

| When | Checkpoint | Pass criteria |
|---|---|---|
| End of Week 4 | Phase 1 review | Can explain training, overfitting, attention and next-token generation without notes; Phase 1 assessments passed at 70% or more |
| End of Week 8 | Project 1 v1 | Users of an organization can upload PDFs and get cited answers; access control works; tests pass; runs with `docker compose up` |
| End of Week 12 | Project 2 v1 | A purchase request runs end to end with an approval gate and a complete audit history |
| End of Week 16 | Production quality | Both projects have evaluation reports, tests, tracing, a security audit and measured optimizations |
| End of Week 20 | Deployed | Project 1 is reachable on AWS and runs on a local Kubernetes cluster; MLflow and vLLM experiments documented |
| End of Week 23 | Final project | Integrated platform deployed, evaluated, monitored and documented |
| End of Week 24 | Job-ready | Portfolio published, CV and LinkedIn updated, two mock interviews done, final skills assessment passed |

If you fall behind, use the catch-up rules in [STUDY-PLAN.md](STUDY-PLAN.md#if-you-fall-behind). Do not skip Phase 4: it is what separates AI engineers from people who have built demos.
