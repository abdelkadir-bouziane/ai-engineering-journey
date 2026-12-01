# Master Content Checklist

This checklist ensures nothing in the original requirements is forgotten. It maps every topic of the 24-week roadmap to the ebook chapter that explains it and the library lesson, project milestone or assignment that practices it. It is used during writing and for the final quality review.

- **File-level status** (which planned files exist) is computed automatically: `python3 01-LEARNING-DOCUMENTATION/tools/curriculum.py status --missing`.
- **Topic-level coverage** is checked against this document when each week is written.
- Abbreviations: **Ch** = ebook chapter · **L** = library lesson · **M** = project milestone · **MP** = mini-project · **A** = assignment.

---

## 1. Final Deliverables

| Deliverable | Format | Location | Status |
|---|---|---|---|
| Complete learning library | Markdown | `01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/` | In progress: global documents, foundations, templates and **Week 1** done |
| Full 24-week roadmap | ROADMAP.md | Library root | **Done** |
| Detailed weekly schedule | STUDY-PLAN.md | Library root | **Done** |
| Progress tracking | PROGRESS-TRACKER.md | Library root | **Done** |
| Learning resources | RESOURCES.md | Library root | **Done** (133 links verified) |
| Main README | README.md | Library root and journey root | **Done** |
| Major Project 1 documentation | Markdown | `02-PHASE-2-.../MAJOR-PROJECT-01-...` | Planned (batch 3) |
| Major Project 2 documentation | Markdown | `03-PHASE-3-.../MAJOR-PROJECT-02-...` | Planned (batch 4) |
| Final project documentation | Markdown | `06-PHASE-6-.../FINAL-PROJECT-...` | Planned (batch 7) |
| Exercises and separate solutions | Markdown | Week folders and `07-EXERCISE-SOLUTIONS/` | Planned (batches 2-7) |
| Interview preparation | Markdown | `08-INTERVIEW-PREPARATION/` and weekly files | Planned (batches 2-7) |
| Kindle theoretical textbook | EPUB 3 | `02-KINDLE-EBOOK/AI-Engineering-Complete-Guide.epub` | Preview edition with Chapters 1-3 (validated); remaining chapters in batches 2.2-7; final build in batch 8 |
| Ebook source | Markdown | `01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/` | In progress |
| Main learning library package | ZIP | Journey root | Planned (batch 9) |
| Final quality report | Markdown | `QUALITY-REPORT.md` | Planned (batch 9) |

## 2. Curriculum Coverage by Week

### Week 1: Advanced Python for AI

**Status: Done (batch 2.1).** All topics below are covered in Chapters 1-3 and Lessons 1.1-1.8.

| Roadmap topic | Ebook | Library |
|---|---|---|
| Python for professional AI development | Ch 1, Ch 2 | L1.1, L1.2 |
| Advanced Python concepts | Ch 2 | L1.3 |
| Virtual environments and dependency management | Ch 2 | L1.1 |
| NumPy | Ch 3 | L1.5 |
| Pandas | Ch 3 | L1.6 |
| Data preprocessing | Ch 3 | L1.7 |
| Data manipulation | Ch 3 | L1.6 |
| Data visualization | Ch 3 | L1.8 |
| Jupyter Notebooks | Ch 2 | L1.8 |
| Python project structure | Ch 2 | L1.2 |
| Type hints | Ch 2 | L1.3 |
| Pydantic fundamentals | Ch 2 | L1.4 |
| Clean, maintainable Python code | Ch 2 | L1.2, L1.3 |
| *Practical:* data-processing utilities; structured Python project | | MP *datakit* |
| *Practical:* analyze and clean a real dataset; small data-analysis application | | A (Inside Airbnb) |

### Week 2: Machine Learning Fundamentals

**Status: Done (batch 2.2).** All topics below are covered in Chapters 4-7 and Lessons 2.1-2.7.

| Roadmap topic | Ebook | Library |
|---|---|---|
| What is machine learning; supervised and unsupervised learning | Ch 5 | L2.1, L2.5 |
| Classification, regression, clustering | Ch 5, Ch 6 | L2.2, L2.3, L2.5 |
| Training and testing datasets; validation | Ch 5, Ch 7 | L2.1, L2.7 |
| Overfitting and underfitting; bias and variance | Ch 5 | L2.2, L2.7 |
| Feature engineering; data preprocessing; feature scaling | Ch 7 | L2.6 |
| Model evaluation; cross-validation | Ch 7 | L2.7 |
| Scikit-learn | - | L2.1-L2.7 |
| Linear regression, logistic regression | Ch 6 | L2.2, L2.3 |
| Decision trees, SVM | Ch 6 | L2.3 |
| Random forest, gradient boosting | Ch 6 | L2.4 |
| K-Means | Ch 6 | L2.5 |
| Supporting mathematics | Ch 4 | `09-REFERENCE-MATERIAL/math-refresher-exercises.md` |
| *Practical:* complete ML project; train and evaluate models | | MP *bank-campaign* (UCI Bank Marketing) |
| *Practical:* compare performance; explain results | | A (price model comparison report, Inside Airbnb) |

### Week 3: Deep Learning with PyTorch

| Roadmap topic | Ebook | Library |
|---|---|---|
| Neural networks; perceptrons; multilayer perceptrons | Ch 8 | L3.1, L3.3 |
| Activation functions; loss functions | Ch 8 | L3.3 |
| Gradient descent; backpropagation | Ch 8 | L3.1, L3.2 |
| Optimizers | Ch 9 | L3.5 |
| Training loops; batch size and epochs | Ch 9 | L3.4 |
| Regularization; dropout | Ch 9 | L3.5 |
| GPU acceleration | Ch 9 | L3.6 |
| PyTorch tensors | Ch 9 | L3.2 |
| PyTorch models | Ch 9 | L3.3 |
| Training and evaluation pipelines | Ch 9 | L3.4 |
| *Practical:* neural network from scratch | | L3.1 |
| *Practical:* classification model; train and evaluate; save and load weights | | MP (Fashion-MNIST), L3.6 |

### Week 4: NLP, Transformers and LLM Fundamentals

| Roadmap topic | Ebook | Library |
|---|---|---|
| Introduction to NLP; text preprocessing; tokenization | Ch 10 | L4.1 |
| Word embeddings; semantic representations | Ch 10 | L4.2 |
| Attention; self-attention; transformer architecture | Ch 11 | L4.3 |
| Encoder and decoder architectures; BERT and GPT | Ch 11 | L4.4 |
| Pretraining and fine-tuning | Ch 12 | L4.6 |
| Large language models; context windows | Ch 12 | L4.5 |
| Temperature; top-p sampling; inference | Ch 12 | L4.5 |
| Hugging Face Transformers | - | L4.4, L4.6 |
| Introduction to LLM APIs | Ch 12 | L4.7 |
| *Practical:* pretrained NLP models; Hugging Face models | | L4.4-L4.6 |
| *Practical:* text classification or text generation app | | MP (ticket classifier and reply generator) |

### Week 5: LLM Application Development

| Roadmap topic | Ebook | Library |
|---|---|---|
| LLM APIs; OpenAI API; Anthropic API | Ch 13 | L5.1 |
| Prompt engineering; system and user prompts | Ch 14 | L5.2 |
| Structured outputs; JSON outputs | Ch 15 | L5.3 |
| Function calling; tool calling | Ch 15 | L5.4 |
| Streaming responses | Ch 13 | L5.5 |
| Conversation history; context management | Ch 13 | L5.6 |
| Error handling; rate limits; API cost management | Ch 13 | L5.7 |
| Building reliable LLM applications | Ch 13-15 | L5.7 |
| *Practical:* professional LLM API with FastAPI; streaming; structured outputs; conversational app | | MP (*LLM Chat Service*) |

### Week 6: Embeddings and Vector Databases

| Roadmap topic | Ebook | Library |
|---|---|---|
| What embeddings are; how they work | Ch 16 | L6.1 |
| Semantic similarity; cosine similarity | Ch 16 | L6.2 |
| Vector search; approximate nearest neighbors | Ch 17 | L6.2, L6.3 |
| Vector databases; PostgreSQL with pgvector | Ch 17 | L6.3 |
| Qdrant | Ch 17 | L6.4 |
| Indexing; metadata filtering; similarity search | Ch 17 | L6.3, L6.4 |
| Hybrid search; reranking | Ch 17 | L6.6 |
| *Practical:* generate embeddings; store in pgvector; semantic search | | L6.1, L6.3, MP |
| *Practical:* compare keyword and semantic search | | L6.5, A |

### Week 7: Retrieval-Augmented Generation

| Roadmap topic | Ebook | Library |
|---|---|---|
| What RAG is; RAG architecture | Ch 18 | L7.1 |
| Document ingestion; PDF processing; text extraction | Ch 18 | L7.2 |
| Chunking strategies; chunk size and overlap | Ch 18 | L7.3 |
| Metadata extraction | Ch 18 | L7.2, L7.4 |
| Embedding generation; vector storage; retrieval | Ch 16-18 | L7.1 |
| Context construction; grounded generation; source citations | Ch 18 | L7.4 |
| RAG evaluation fundamentals | Ch 18 | L7.7 |
| LangChain | Ch 18 | L7.5 |
| LlamaIndex | Ch 18 | L7.6 |
| Basic RAG pipeline without frameworks | Ch 18 | L7.1 |
| *Practical:* Project 1 begins | | P1 M01-M04 |

### Week 8: Advanced RAG and Major Project 1

| Roadmap topic | Ebook | Library |
|---|---|---|
| Advanced retrieval techniques | Ch 19 | L8.1-L8.4 |
| Hybrid retrieval; reranking; metadata filtering | Ch 19 | L8.2 |
| Query rewriting; query expansion; multi-query retrieval | Ch 19 | L8.1 |
| Contextual retrieval; parent-child retrieval | Ch 19 | L8.3 |
| Retrieval optimization; RAG failure analysis | Ch 19 | L8.4 |
| Enterprise knowledge assistant design | Ch 20 | P1 guide |

**Major Project 1 required features**

| Feature | Where |
|---|---|
| PDF and document upload; processing and ingestion | M03, M04 |
| Text extraction; chunking; embeddings; vector database | M04 |
| Semantic search; RAG pipeline; grounded answers; source citations | M05 |
| Conversation history | M06 |
| Authentication | M02 |
| User and organization permissions; document access control | M02, M07 |
| Frontend (React + TypeScript) | M08 |
| Backend (FastAPI); PostgreSQL | M01-M07 |
| Advanced retrieval | M09 |
| Logging; error handling; tests; Docker configuration | M01, M10 |
| Architecture, schema, API design, folder structure, development steps, testing strategy | Guide files 01-11 |

### Week 9: AI Agent Fundamentals

| Roadmap topic | Ebook | Library |
|---|---|---|
| What an AI agent is; LLM versus agent; agent architecture | Ch 21 | L9.1 |
| Reasoning and planning; decision-making | Ch 21 | L9.3 |
| Tool usage; function calling; agent loops | Ch 21 | L9.1, L9.2 |
| Memory; short-term and long-term memory; state management | Ch 22 | L9.4 |
| Agent limitations; human-in-the-loop | Ch 21, Ch 22 | L9.5 |
| *Practical:* simple agent; external tools; multi-step task | | L9.1, L9.2, MP |

### Week 10: LangGraph and Advanced Agents

| Roadmap topic | Ebook | Library |
|---|---|---|
| LangGraph fundamentals; graph-based architecture; nodes and edges; state graphs | Ch 23 | L10.1 |
| Conditional routing; agent workflows | Ch 23 | L10.2 |
| Checkpointing; persistence | Ch 23 | L10.3 |
| Human approval | Ch 23 | L10.4 |
| Error recovery | Ch 23 | L10.5 |
| Multi-agent systems; supervisor patterns; agent collaboration | Ch 24 | L10.6 |
| When to use agents and when not to | Ch 24 | L10.7 |
| *Practical:* multi-step workflow; persistent state; human approval | | MP (invoice approval) |

### Week 11: MCP and External Integrations

| Roadmap topic | Ebook | Library |
|---|---|---|
| Model Context Protocol; MCP architecture | Ch 25 | L11.1 |
| MCP clients and servers; tools, resources, prompts | Ch 25 | L11.2, L11.4 |
| Transports and deployment | Ch 25 | L11.3 |
| Connecting AI applications to external systems; API integrations | Ch 25 | L11.4, L11.5 |
| Authentication and permissions; security considerations | Ch 25 | L11.6 |
| *Practical:* MCP server; connect an AI application; external APIs | | MP, A |
| *Research item:* changes introduced by the 2026-07-28 specification | Ch 25 | L11.1 |

### Week 12: Major Project 2 (Autonomous Business Agent)

| Requirement | Where |
|---|---|
| Realistic business use case (procurement operations) | P2 README, 01-requirements |
| Understand request; retrieve internal documents; search connected systems | M03, M04 |
| Analyze; plan; execute multiple steps | M04, M05 |
| Human approval before sensitive actions; execute approved actions | M05 |
| Record execution history; report final result | M06, M08 |
| LangGraph; tool calling; MCP integration; multi-step workflows | M02, M04, M05 |
| State persistence; memory where appropriate | M06 |
| Error handling; logging; tests | M09 |
| Authentication; authorization | M07 |
| React + TypeScript frontend; FastAPI backend | M08, M01-M07 |
| Design theory | Ch 26 |

### Week 13: LLM and RAG Evaluation

| Roadmap topic | Ebook | Library |
|---|---|---|
| Why AI evaluation is difficult | Ch 27 | L13.1 |
| Evaluation datasets; golden datasets | Ch 27 | L13.2 |
| Retrieval evaluation; Precision@K, Recall@K, MRR, NDCG | Ch 27 | L13.3 |
| Answer relevance; faithfulness; groundedness; hallucination detection | Ch 27 | L13.4 |
| LLM-as-a-judge | Ch 27 | L13.5 |
| Evaluation pipelines; regression testing | Ch 27 | L13.6 |
| *Extra:* evaluating agents | Ch 27 | L13.7 |
| *Practical:* dataset; evaluate Project 1; weaknesses; improvements | | A |

### Week 14: Testing, Observability and Monitoring

| Roadmap topic | Ebook | Library |
|---|---|---|
| Unit, integration and end-to-end testing; testing LLM applications | Ch 28 | L14.1-L14.3 |
| Mocking LLM APIs | Ch 28 | L14.2 |
| Langfuse; tracing | Ch 29 | L14.4 |
| OpenTelemetry; logging; metrics | Ch 29 | L14.5 |
| Token usage; latency; error monitoring | Ch 29 | L14.6 |
| Production debugging | Ch 29 | L14.7 |
| *Practical:* tests, Langfuse, tracing and monitoring in both projects | | A |

### Week 15: AI Security

| Roadmap topic | Ebook | Library |
|---|---|---|
| AI application security; OWASP Top 10 for LLM Applications | Ch 30 | L15.1 |
| Prompt injection; indirect prompt injection | Ch 30 | L15.2, L15.3 |
| Data leakage; sensitive information exposure | Ch 30 | L15.4 |
| Insecure tool usage; excessive agent permissions | Ch 30 | L15.5 |
| Input validation; output validation | Ch 30 | L15.6 |
| Access control; secure document retrieval | Ch 30 | L15.7 |
| AI security testing | Ch 30 | L15.8 |
| *Practical:* find vulnerabilities; controls; injection tests; secure tools and documents | | A |

### Week 16: Performance and Cost Optimization

| Roadmap topic | Ebook | Library |
|---|---|---|
| LLM latency; streaming; cost monitoring | Ch 31 | L16.1 |
| Token optimization; prompt optimization | Ch 31 | L16.2 |
| Caching; semantic caching | Ch 31 | L16.3 |
| Model selection; model routing; smaller versus larger models | Ch 31 | L16.4 |
| Batching; rate limits; parallel execution | Ch 31 | L16.5 |
| Retrieval optimization | Ch 31 | L16.6 |
| Reliability and scalability | Ch 31 | L16.7 |
| *Practical:* optimize Project 1; measure before and after; document | | A |

### Week 17: Docker and CI/CD

| Roadmap topic | Ebook | Library |
|---|---|---|
| Docker fundamentals; containers and images; networking; volumes | Ch 32 | L17.1 |
| Dockerfiles; production containerization | Ch 32 | L17.2, L17.3 |
| Docker Compose | Ch 32 | L17.4 |
| Environment variables; secrets management | Ch 32 | L17.5 |
| CI/CD fundamentals; GitLab CI/CD | Ch 33 | L17.6 |
| Automated testing; build and deployment pipelines | Ch 33 | L17.7 |
| *Practical:* containerize both projects; Compose; GitLab pipelines | | A |

### Week 18: AWS for AI Engineers

| Roadmap topic | Ebook | Library |
|---|---|---|
| Cloud fundamentals; AWS architecture | Ch 34 | L18.1 |
| IAM | Ch 34 | L18.2 |
| Networking fundamentals; security groups | Ch 34 | L18.3 |
| EC2; S3; ECR | Ch 34 | L18.4 |
| Load balancing; environment management; deployment architecture | Ch 34 | L18.5 |
| Cloud cost management | Ch 34 | L18.6 |
| *Practical:* deploy on AWS; S3 documents; backend services; access and security | | A |

### Week 19: Kubernetes

| Roadmap topic | Ebook | Library |
|---|---|---|
| Kubernetes fundamentals and architecture | Ch 35 | L19.1 |
| Pods; Deployments; Services | Ch 35 | L19.2 |
| ConfigMaps; Secrets | Ch 35 | L19.3 |
| Persistent volumes | Ch 35 | L19.4 |
| Ingress | Ch 35 | L19.5 |
| Scaling; health checks; resource limits | Ch 35 | L19.6 |
| Rolling updates; deploying AI applications | Ch 35 | L19.7 |
| *Practical:* deploy a project; scaling and health checks | | A |

### Week 20: MLOps and Model Serving

| Roadmap topic | Ebook | Library |
|---|---|---|
| What MLOps is; ML lifecycle; reproducibility | Ch 36 | L20.1 |
| Experiment tracking; MLflow | Ch 36 | L20.2 |
| Model versioning; model registries | Ch 36 | L20.3 |
| Model deployment; model serving; deployment strategies | Ch 36, Ch 37 | L20.4 |
| Model monitoring; model drift | Ch 36 | L20.5 |
| GPU inference fundamentals | Ch 37 | L20.6 |
| vLLM; self-hosted models | Ch 37 | L20.7 |
| Hosted APIs versus self-hosted inference | Ch 37 | L20.8 |
| *Practical:* MLflow experiment; deploy a model; vLLM; comparison | | A |

### Week 21: Final Architecture and Project Planning

| Roadmap topic | Ebook | Library |
|---|---|---|
| Product requirements | Ch 38 | L21.1 |
| Architecture; system design | Ch 38 | L21.2 |
| Database schema; API contracts | Ch 38 | L21.3 |
| Technology choices | Ch 38 | L21.4 |
| Development milestones; testing strategy; deployment strategy | Ch 38 | L21.5 |
| Integration of LLMs, RAG, agents, tool calling, MCP, APIs, database, authentication, monitoring, evaluation, security, Docker, cloud | Ch 38 | P3 guide |

### Week 22: Final Project Implementation

| Area | Where |
|---|---|
| Backend; database; authentication | P3 M01 |
| RAG pipeline | P3 M02, M04 |
| AI components | P3 M03, M04 |
| Integrations | P3 M05 |
| Agent workflows | P3 M06 |
| Frontend | P3 M07 |
| Testing | P3 M08 (started in Week 22, completed in Week 23) |
| Execution theory | Ch 39, L22.1 |

### Week 23: Production Readiness

| Area | Where |
|---|---|
| Security improvements; evaluation | P3 M09 |
| Observability; performance and cost optimization | P3 M10 |
| Docker; deployment | P3 M11 |
| Documentation | P3 M12 |
| Error handling; reliability improvements | L23.1, L23.2, Ch 39 |

### Week 24: Portfolio and Career Preparation

| Roadmap topic | Ebook | Library |
|---|---|---|
| GitHub portfolio | Ch 40 | L24.1 |
| Technical documentation; professional READMEs | Ch 40 | L24.2 |
| Architecture diagrams | Ch 40 | L24.3 |
| CV positioning; LinkedIn positioning | Ch 40 | L24.4 |
| International remote job applications | Ch 40 | L24.5 |
| Technical interviews; AI and LLM engineer interview questions | Ch 40 | L24.6, `08-INTERVIEW-PREPARATION/01-09` |
| System design interviews | Ch 38, Ch 40 | `08-INTERVIEW-PREPARATION/10` |
| Practical coding interviews | Ch 40 | `08-INTERVIEW-PREPARATION/11` |
| Explaining AI projects to recruiters | Ch 40 | L24.7, `08-INTERVIEW-PREPARATION/12` |
| Negotiating international remote opportunities | Ch 40 | L24.8 |
| Final skills assessment | - | `FINAL-SKILLS-ASSESSMENT.md` |

## 3. Ebook Chapters

Required theory topics from the ebook specification and the chapters that cover them: AI fundamentals (1), machine learning (5-7), deep learning and neural networks (8-9), NLP (10), transformers (11), LLMs (12), LLM application architecture (13-15), embeddings (16), vector databases (17), RAG (18), advanced RAG (19-20), AI agents (21-22, 26), LangGraph concepts (23), multi-agent systems (24), MCP (25), evaluation (27), testing (28), observability (29), security (30), performance (31), Docker and CI/CD (32-33), cloud and AWS (34), Kubernetes (35), MLOps (36), model serving (37), AI system design (38), production AI engineering principles (39), professional practice (40).

| # | Chapter | Part | Week | Status |
|---|---|---|---|---|
| - | Title page and table of contents (generated) | Front | - | **Done** (generated by the build) |
| - | Copyright and notices | Front | - | **Done** |
| - | Introduction: How to Use This Book | Front | - | **Done** |
| - | Part introductions (6) | I-VI | - | Part I **Done**; others planned (with each phase) |
| 1 | The AI Engineering Landscape | I | 1 | **Done** |
| 2 | Python for Professional AI Development | I | 1 | **Done** |
| 3 | Numerical Computing and Data Manipulation | I | 1 | **Done** |
| 4 | The Mathematics Behind Machine Learning | I | 2 | **Done** |
| 5 | How Machines Learn: Machine Learning Fundamentals | I | 2 | **Done** |
| 6 | Classical Machine Learning Algorithms | I | 2 | **Done** |
| 7 | Features, Evaluation and Model Selection | I | 2 | **Done** |
| 8 | Neural Networks from First Principles | I | 3 | Planned |
| 9 | Training Deep Neural Networks in Practice | I | 3 | Planned |
| 10 | Natural Language Processing Foundations | I | 4 | Planned |
| 11 | Attention and the Transformer Architecture | I | 4 | Planned |
| 12 | Large Language Models | I | 4 | Planned |
| 13 | Building Applications on LLM APIs | II | 5 | Planned |
| 14 | Prompt Engineering | II | 5 | Planned |
| 15 | Structured Outputs, Function Calling and Tool Use | II | 5 | Planned |
| 16 | Embeddings and Semantic Similarity | II | 6 | Planned |
| 17 | Vector Search and Vector Databases | II | 6 | Planned |
| 18 | Retrieval-Augmented Generation | II | 7 | Planned |
| 19 | Advanced Retrieval Techniques | II | 8 | Planned |
| 20 | Designing an Enterprise Knowledge Assistant | II | 8 | Planned |
| 21 | From Language Models to Agents | III | 9 | Planned |
| 22 | Memory, State and Human Oversight | III | 9 | Planned |
| 23 | Graph-Based Agent Orchestration with LangGraph | III | 10 | Planned |
| 24 | Multi-Agent Systems | III | 10 | Planned |
| 25 | The Model Context Protocol | III | 11 | Planned |
| 26 | Designing Autonomous Business Agents | III | 12 | Planned |
| 27 | Evaluating LLM and RAG Systems | IV | 13 | Planned |
| 28 | Testing AI Applications | IV | 14 | Planned |
| 29 | Observability and Monitoring | IV | 14 | Planned |
| 30 | Securing AI Applications | IV | 15 | Planned |
| 31 | Performance, Cost and Reliability | IV | 16 | Planned |
| 32 | Containers and Docker | V | 17 | Planned |
| 33 | Continuous Integration and Continuous Delivery | V | 17 | Planned |
| 34 | Cloud Computing with AWS | V | 18 | Planned |
| 35 | Kubernetes | V | 19 | Planned |
| 36 | MLOps and the Machine Learning Lifecycle | V | 20 | Planned |
| 37 | Model Serving and Self-Hosted LLMs | V | 20 | Planned |
| 38 | AI System Design | VI | 21 | Planned |
| 39 | From Prototype to Production | VI | 22-23 | Planned |
| 40 | Professional Practice for AI Engineers | VI | 24 | Planned |
| - | Conclusion | Back | - | Planned (batch 8) |
| - | Glossary | Back | - | In progress: 357 terms (Chapters 1-7), generated from `references/glossary.toml`; finalized in batch 8 |
| - | References and official documentation | Back | - | Planned (batch 8) |

## 4. Per-Week Required Elements

Every written week must contain the 20 elements required for each week. This is how they map to files (see the [style guide](01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/10-TEMPLATES/STYLE-GUIDE.md)):

| Required element | File |
|---|---|
| 1 Learning objectives · 2 Prerequisites | Week README and each lesson |
| 3 Theoretical explanations · 4 Definitions · 5 Step-by-step explanations | Ebook chapters (full theory); lesson concept recap and walkthrough |
| 6 Practical examples · 7 Code examples · 8 Code explanations | Lessons and `code/` |
| 9 Common mistakes · 10 Best practices · 11 Real-world use cases | Each lesson |
| 12 Practical exercises | `exercises.md` |
| 13 Separate exercise solutions | `07-EXERCISE-SOLUTIONS/WEEK-XX/` |
| 14 Mini-projects | `mini-project.md` (or project milestones in project weeks) |
| 15 Weekly assignments | `assignment.md` |
| 16 Knowledge-check questions | End of each lesson; answers in solutions folder |
| 17 Interview questions | `interview-questions.md` |
| 18 Final weekly assessment | `assessment.md`; answers in solutions folder |
| 19 Skills checklist | Week README (identical to PROGRESS-TRACKER) |
| 20 Recommended resources | Week README and lessons |

## 5. Final Quality Review Checks (Batch 9)

- [ ] Every topic in section 2 has its chapter and library file written
- [ ] `curriculum.py status` reports 100% of planned files written, with no placeholders left
- [ ] Internal link check: 0 broken links
- [ ] External link check: all links reachable (or documented exceptions)
- [ ] All Python code blocks of lessons pass a syntax check; lesson code in `code/` runs with the pinned versions
- [ ] Terminology matches the style guide across library and ebook
- [ ] Every bold-defined term of the ebook is in the glossary
- [ ] Ebook contains no exercises, solutions, long listings, schedules, checklists or interview banks
- [ ] EPUBCheck: 0 errors, 0 warnings
- [ ] Kindle readability: tables at most 4 columns, diagrams at most 60 characters wide, no horizontal scrolling
- [ ] ZIP package of the learning documentation created
- [ ] QUALITY-REPORT.md written, with remaining limitations
