# Resources

A short, curated list of external resources. Use it when you want a second explanation of a topic, the official reference for an API, or a deeper treatment. **You do not need to read all of this.** The ebook and the library are designed to be complete on their own. Each week README lists the two or three resources that matter most for that week.

How the list was built:

- **Official documentation first.** For any library or API, the official docs are the source of truth. Tutorials age quickly; docs are updated.
- **Few items, each with a reason.** Every entry says why it is worth your time.
- **Links verified on 1 December 2026.** Documentation sites move often (several have moved recently, as noted below). If a link breaks, search for the page title on the official site.

Legend: **[Docs]** official documentation · **[Free]** free course, book or article · **[Paid]** paid book or course · **[Paper]** research paper · **[Repo]** GitHub repository

---

## Use Throughout the Program

| Resource | Why it is useful |
|---|---|
| [AI Engineering, Chip Huyen (O'Reilly, 2025)](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) **[Paid]** | The best single book on building applications with foundation models: evaluation, prompting, RAG, agents, fine-tuning, inference optimization. Its companion repository [chiphuyen/aie-book](https://github.com/chiphuyen/aie-book) **[Repo]** has free summaries and resources. |
| [Designing Machine Learning Systems, Chip Huyen (O'Reilly)](https://www.oreilly.com/library/view/designing-machine-learning/9781098107956/) **[Paid]** | The classic on ML systems in production: data, features, deployment, monitoring, drift. Most useful in Phase 5. |
| [Building Effective Agents (Anthropic)](https://www.anthropic.com/research/building-effective-agents) **[Free]** | A short, practical essay on workflows versus agents, and on the simple patterns that work. Read it twice: in Week 9 and in Week 21. |
| [Patterns for Building LLM-based Systems and Products (Eugene Yan)](https://eugeneyan.com/writing/llm-patterns/) **[Free]** | A clear map of the main patterns (evals, RAG, caching, guardrails, feedback) with references. |
| [What We Learned from a Year of Building with LLMs](https://applied-llms.org/) **[Free]** | Hard-won practical lessons from practitioners, organized into tactical, operational and strategic advice. |
| [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1) **[Free]** | A free, hands-on course on transformers, tokenizers, fine-tuning and the Hugging Face ecosystem. |

---

## Phase 1: Foundations

### Python and data (Week 1)

| Resource | Why it is useful |
|---|---|
| [Python documentation](https://docs.python.org/3/) and the [typing module](https://docs.python.org/3/library/typing.html) **[Docs]** | The reference for the language and for type hints. |
| [uv documentation](https://docs.astral.sh/uv/) and [Ruff](https://docs.astral.sh/ruff/) **[Docs]** | The package manager and the linter/formatter used in all projects. |
| [Python Packaging User Guide](https://packaging.python.org/en/latest/) **[Docs]** | The official explanation of `pyproject.toml`, packages and distributions. |
| [Pydantic documentation](https://pydantic.dev/docs/validation/latest/get-started/) **[Docs]** | Validation and settings. (The docs moved from `docs.pydantic.dev` to `pydantic.dev`; old links redirect.) |
| [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html) **[Docs]** | Official introduction to arrays, shapes, broadcasting and vectorization. |
| [pandas User Guide](https://pandas.pydata.org/docs/user_guide/index.html) **[Docs]** | The reference for every pandas operation. |
| [Python for Data Analysis, 3rd edition (Wes McKinney)](https://wesmckinney.com/book/) **[Free]** | Written by the creator of pandas; free to read online. The best deep reference for pandas. |
| [Matplotlib](https://matplotlib.org/stable/users/index.html) and [seaborn tutorial](https://seaborn.pydata.org/tutorial.html) **[Docs]** | Plotting references used in the lessons. |

### Mathematics (Weeks 2-3)

| Resource | Why it is useful |
|---|---|
| [3Blue1Brown: Linear Algebra](https://www.3blue1brown.com/?topic=linear-algebra), [Calculus](https://www.3blue1brown.com/?topic=calculus) and [Neural Networks](https://www.3blue1brown.com/?topic=neural-networks) **[Free]** | Visual intuition that makes the formulas in Chapter 4 and Chapter 8 obvious. The neural network series is the best introduction to backpropagation that exists. |
| [Mathematics for Machine Learning (Deisenroth, Faisal, Ong)](https://mml-book.github.io/) **[Free]** | A free book for when you want the rigorous version of Chapter 4. Use it as a reference, not cover to cover. |

### Machine learning (Week 2)

| Resource | Why it is useful |
|---|---|
| [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html) **[Docs]** | Excellent documentation that also explains the algorithms, not only the API. |
| [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) **[Free]** | Short, well-designed modules on the fundamentals; good for a second explanation. |
| [An Introduction to Statistical Learning (ISL, with Python)](https://www.statlearning.com/) **[Free]** | The best book on the statistical intuition behind ML: bias, variance, regularization, resampling. Free PDF. |
| [Hands-On Machine Learning notebooks (Aurélien Géron)](https://github.com/ageron/handson-ml3) **[Repo]** | Notebooks from one of the most practical ML books; useful for extra worked examples. |

### Deep learning (Week 3)

| Resource | Why it is useful |
|---|---|
| [PyTorch: Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) and the [PyTorch documentation](https://docs.pytorch.org/docs/stable/index.html) **[Docs]** | The official tutorials and reference. (PyTorch docs moved from `pytorch.org/docs` to `docs.pytorch.org`; old links redirect.) |
| [Neural Networks: Zero to Hero (Andrej Karpathy)](https://karpathy.ai/zero-to-hero.html) **[Free]** | Builds backpropagation, language models and a GPT from scratch in code. The single most valuable video course for this program; continue it in Week 4. |
| [Dive into Deep Learning](https://d2l.ai/) **[Free]** | A free interactive book with theory and PyTorch code side by side. |
| [Practical Deep Learning for Coders (fast.ai)](https://course.fast.ai/) **[Free]** | A top-down, practical course; a good complement if you prefer starting from working models. |
| [Deep Learning (Goodfellow, Bengio, Courville)](https://www.deeplearningbook.org/) **[Free]** | The reference textbook. Use it to look up a concept in depth, not to read cover to cover. |

### NLP, transformers and LLMs (Week 4)

| Resource | Why it is useful |
|---|---|
| [The Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/) **[Free]** | The clearest visual explanation of attention and the transformer. Read it with Chapter 11. |
| [Attention Is All You Need (Vaswani et al., 2017)](https://arxiv.org/abs/1706.03762) **[Paper]** | The original transformer paper. After Chapter 11, it becomes readable. |
| [BERT (Devlin et al., 2018)](https://arxiv.org/abs/1810.04805), [GPT-3 (Brown et al., 2020)](https://arxiv.org/abs/2005.14165) and [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155) **[Paper]** | The three papers behind encoder models, in-context learning and instruction tuning. Read the abstracts and introductions. |
| [Hugging Face Transformers](https://huggingface.co/docs/transformers/index) and [Tokenizers](https://huggingface.co/docs/tokenizers/index) **[Docs]** | Reference for the libraries used in Week 4. |
| [Build a Large Language Model (From Scratch), Sebastian Raschka](https://github.com/rasbt/LLMs-from-scratch) **[Repo]** | The code of a book that builds a GPT-style model step by step; excellent for deepening Week 4. |
| [Speech and Language Processing (Jurafsky and Martin)](https://web.stanford.edu/~jurafsky/slp3/) **[Free]** | The standard NLP textbook, free online. Reference for tokenization, embeddings and language models. |

---

## Phase 2: LLM Applications and RAG

| Resource | Why it is useful |
|---|---|
| [OpenAI API documentation](https://developers.openai.com/api/docs) **[Docs]** | Text generation, [structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), [function calling](https://developers.openai.com/api/docs/guides/function-calling) and [streaming](https://developers.openai.com/api/docs/guides/streaming-responses). (Docs moved from `platform.openai.com/docs` to `developers.openai.com`; old links redirect.) |
| [Claude Developer Platform documentation](https://platform.claude.com/docs/en/home) **[Docs]** | Anthropic's docs: models, [tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview), [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [prompt engineering](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview). (Moved from `docs.anthropic.com`.) |
| [OpenAI Cookbook](https://developers.openai.com/cookbook) and [Claude Cookbooks](https://github.com/anthropics/claude-cookbooks) **[Repo]** | Official worked examples for common patterns (RAG, tool use, evaluation, caching). |
| [FastAPI documentation](https://fastapi.tiangolo.com/) **[Docs]** | Reference for the backend of every project. |
| [Prompt Engineering Guide](https://www.promptingguide.ai/) **[Free]** | A broad overview of prompting techniques with references to the original papers. |
| [Ollama](https://ollama.com/) **[Docs]** | Run open models locally for free development and testing. |
| [pgvector](https://github.com/pgvector/pgvector) **[Repo]** | The README is the documentation: vector types, distance operators, HNSW and IVFFlat indexes, filtering. |
| [PostgreSQL full-text search](https://www.postgresql.org/docs/current/textsearch.html) **[Docs]** | Keyword search inside PostgreSQL, used for hybrid search. |
| [Qdrant documentation](https://qdrant.tech/documentation/) **[Docs]** | Reference for the dedicated vector database used in Week 6. |
| [Sentence Transformers](https://sbert.net/) **[Docs]** | Open-source embedding models and cross-encoder rerankers. |
| [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) **[Free]** | Compare embedding models by task and language before choosing one. |
| [Retrieval-Augmented Generation (Lewis et al., 2020)](https://arxiv.org/abs/2005.11401) and [RAG survey (Gao et al., 2023)](https://arxiv.org/abs/2312.10997) **[Paper]** | The original RAG paper and a broad survey of RAG techniques. |
| [Lost in the Middle (Liu et al., 2023)](https://arxiv.org/abs/2307.03172) and [HyDE (Gao et al., 2022)](https://arxiv.org/abs/2212.10496) **[Paper]** | Why the position of context matters, and hypothetical document embeddings for query expansion. |
| [Contextual Retrieval (Anthropic)](https://www.anthropic.com/research/contextual-retrieval) **[Free]** | A practical technique that improves retrieval by adding context to chunks; used in Week 8. |
| [HNSW (Malkov and Yashunin, 2016)](https://arxiv.org/abs/1603.09320) **[Paper]** | The graph algorithm behind most vector indexes. |
| [LangChain documentation](https://docs.langchain.com/oss/python/langchain/overview) and [LlamaIndex documentation](https://developers.llamaindex.ai/python/framework/) **[Docs]** | The two RAG frameworks taught in Week 7. (Both moved to new documentation sites; older tutorials may link to the old ones.) |
| [Inside Airbnb data](https://insideairbnb.com/get-the-data/) **[Free]** | Real, messy public data used in the Week 1 assignment. |

---

## Phase 3: AI Agents

| Resource | Why it is useful |
|---|---|
| [ReAct (Yao et al., 2022)](https://arxiv.org/abs/2210.03629) **[Paper]** | The reasoning-and-acting pattern behind most tool-using agents. |
| [LLM Powered Autonomous Agents (Lilian Weng)](https://lilianweng.github.io/posts/2023-06-23-agent/) **[Free]** | A clear overview of planning, memory and tool use in agents. |
| [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview) **[Docs]** | Reference for Week 10, especially [persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts). |
| [Introduction to LangGraph (LangChain Academy)](https://academy.langchain.com/courses/intro-to-langgraph) **[Free]** | The official free course, from the LangGraph team. |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) and [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) **[Docs]** | Two alternative agent frameworks compared in Lesson 9.6. |
| [Model Context Protocol](https://modelcontextprotocol.io/) and its [specification](https://modelcontextprotocol.io/specification/latest) **[Docs]** | The official site and the protocol specification. The current specification version at the time of writing is **2026-07-28**; Week 11 explains what changed compared with earlier versions. |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) and [MCP Inspector](https://github.com/modelcontextprotocol/inspector) **[Repo]** | The SDK used to build servers and clients, and the tool used to test them. |

---

## Phase 4: Production-Ready AI

| Resource | Why it is useful |
|---|---|
| [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) and [Creating an LLM-as-a-Judge](https://hamel.dev/blog/posts/llm-judge/) (Hamel Husain) **[Free]** | The most practical writing on evaluation-driven development. Essential for Week 13. |
| [Judging LLM-as-a-Judge (Zheng et al., 2023)](https://arxiv.org/abs/2306.05685) **[Paper]** | The research on judge biases (position, verbosity, self-preference). |
| [Ragas documentation](https://docs.ragas.io/en/stable/) **[Docs]** | The RAG evaluation library used in Week 13. |
| [promptfoo](https://www.promptfoo.dev/docs/intro/) **[Docs]** | Open-source prompt testing, evaluation and red teaming. |
| [pytest](https://docs.pytest.org/en/stable/) and [Playwright](https://playwright.dev/docs/intro) **[Docs]** | Testing references for Week 14. |
| [Langfuse documentation](https://langfuse.com/docs) **[Docs]** | Open-source LLM observability: tracing, prompts, scores and evaluations. |
| [OpenTelemetry for Python](https://opentelemetry.io/docs/languages/python/) and [GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) **[Docs]** | The industry standard for traces and metrics, and the conventions for LLM spans. |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) **[Free]** | The reference list of risks used in Week 15. |
| [Prompt injection series (Simon Willison)](https://simonwillison.net/series/prompt-injection/) **[Free]** | The best ongoing writing on prompt injection and why it is hard to solve. |
| [MITRE ATLAS](https://atlas.mitre.org/) **[Free]** | A knowledge base of real attack techniques against AI systems. |
| [garak](https://github.com/NVIDIA/garak) **[Repo]** and [Presidio](https://microsoft.github.io/presidio/) **[Docs]** | An LLM vulnerability scanner, and a toolkit to detect and redact personal data. |
| Prompt caching: [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) and [OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching) **[Docs]** | How each provider caches prompt prefixes, and how to structure prompts to benefit. |
| [Latency optimization (OpenAI)](https://developers.openai.com/api/docs/guides/latency-optimization) **[Docs]** | A concise list of principles that apply to any provider. |

---

## Phase 5: Infrastructure and MLOps

| Resource | Why it is useful |
|---|---|
| [Docker documentation](https://docs.docker.com/get-started/) and [build best practices](https://docs.docker.com/build/building/best-practices/) **[Docs]** | Reference for Dockerfiles and image design. |
| [Docker Compose](https://docs.docker.com/compose/) **[Docs]** | Multi-container applications. |
| [Using uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/) **[Docs]** | The official guide to fast, cached Python images with uv. |
| [GitLab CI/CD](https://docs.gitlab.com/ci/) and [GitHub Actions](https://docs.github.com/en/actions) **[Docs]** | Pipelines for your projects (GitLab) and your public portfolio (GitHub). |
| [AWS documentation](https://docs.aws.amazon.com/) and [IAM security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) **[Docs]** | Reference for Week 18. Read the IAM best practices before creating anything. |
| [AWS Free Tier](https://aws.amazon.com/free/) **[Docs]** | Check the current free tier and credit terms before Week 18; AWS changed its free tier model in mid-2025. |
| [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) **[Docs]** | The six pillars used to review cloud architectures. |
| [AWS Skill Builder](https://skillbuilder.aws/) **[Free]** | Official AWS training, with many free courses. |
| [Kubernetes documentation](https://kubernetes.io/docs/home/) and [Kubernetes Basics tutorial](https://kubernetes.io/docs/tutorials/kubernetes-basics/) **[Docs]** | The official reference and interactive introduction. |
| [kind](https://kind.sigs.k8s.io/), [Helm](https://helm.sh/docs/) and [Gateway API](https://gateway-api.sigs.k8s.io/) **[Docs]** | Local clusters, packaging and the modern way to expose services. |
| [Ingress NGINX retirement announcement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) **[Docs]** | Why Week 19 teaches the Gateway API: the popular Ingress NGINX controller is retired. |
| [MLflow documentation](https://mlflow.org/docs/latest/) **[Docs]** | Experiment tracking, model registry and serving. |
| [vLLM documentation](https://docs.vllm.ai/en/latest/) and [PagedAttention paper (Kwon et al., 2023)](https://arxiv.org/abs/2309.06180) **[Docs] [Paper]** | The high-throughput LLM server and the memory technique that makes it fast. |
| [Made With ML (Goku Mohandas)](https://madewithml.com/) **[Free]** | A free, production-focused MLOps course with a complete reference project. |
| [Data Distribution Shifts and Monitoring (Chip Huyen)](https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html) **[Free]** | The clearest explanation of drift and how to monitor it. |
| [Evidently documentation](https://docs.evidentlyai.com/) **[Docs]** | Open-source data and model monitoring. |

---

## Phase 6: System Design and Career

| Resource | Why it is useful |
|---|---|
| [System Design Primer](https://github.com/donnemartin/system-design-primer) **[Repo]** | General system design fundamentals for the non-AI parts of design interviews. |
| [Machine Learning Interviews Book (Chip Huyen)](https://huyenchip.com/ml-interviews-book/) **[Free]** | How ML interviews work and what they test; free online. |
| [C4 model](https://c4model.com/) **[Free]** | A simple, widely used way to draw software architecture at the right level of detail. |
| [Mermaid](https://mermaid.js.org/) and [Excalidraw](https://excalidraw.com/) **[Docs]** | Diagrams as code (renders on GitHub) and hand-drawn style diagrams. |

---

## Tools for This Program

| Resource | Why it is useful |
|---|---|
| [VS Code Markdown support](https://code.visualstudio.com/docs/languages/markdown) **[Docs]** | Preview and navigate the library. |
| [Jupyter](https://jupyter.org/) **[Docs]** | Notebooks for exploration. |
| [Send to Kindle](https://www.amazon.com/sendtokindle) **[Docs]** | Send the EPUB to your Kindle from the browser. |
| [Calibre](https://calibre-ebook.com/) **[Docs]** | Convert the EPUB for USB transfer to a Kindle, and manage ebooks. |
| [EPUBCheck](https://www.w3.org/publishing/epubcheck/) **[Docs]** | The official EPUB validator used to check the ebook. |

## Learning Platforms (Optional)

| Resource | Why it is useful |
|---|---|
| [DeepLearning.AI courses](https://www.deeplearning.ai/courses) **[Free/Paid]** | Many short courses made with tool vendors (LangChain, vector databases, evaluation). Useful for quick introductions; prefer official docs for depth. |
| [Kaggle Learn](https://www.kaggle.com/learn) **[Free]** | Short practical micro-courses and datasets for extra ML practice. |
