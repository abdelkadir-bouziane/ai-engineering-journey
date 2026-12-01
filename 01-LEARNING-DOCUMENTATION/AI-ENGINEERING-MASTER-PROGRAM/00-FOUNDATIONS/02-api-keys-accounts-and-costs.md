# Accounts, API Keys and Costs

AI engineering uses paid services. This page lists the accounts you need, when you need them, how to protect your API keys, and how to keep the total cost of the program low.

---

## 1. Accounts You Need

| Account | Needed from | Cost | Notes |
|---|---|---|---|
| GitHub | Week 1 | Free | Your public portfolio |
| GitLab | Week 17 (create earlier if you like) | Free tier | CI/CD pipelines; check the current free CI compute quota |
| Hugging Face | Week 4 | Free | Download open models and datasets; some models require accepting a license |
| OpenAI API ([keys](https://platform.openai.com/api-keys)) | Week 4 | Prepaid credits | Separate from a ChatGPT subscription |
| Anthropic API ([Claude Developer Platform](https://platform.claude.com/settings/keys)) | Week 4 | Prepaid credits | Separate from a Claude.ai subscription |
| Langfuse ([cloud](https://cloud.langfuse.com/) or self-hosted) | Week 14 | Free tier or free self-hosting | LLM observability |
| AWS | Week 18 | Credits for new accounts, then pay-as-you-go | Create it in Week 18, not before, and set a budget alarm first |
| Google (Colab) or Kaggle | Week 3-4 (optional), Week 20 | Free tiers | GPU notebooks |

> **Note:** an API account is billed separately from the chat products. A ChatGPT or Claude.ai subscription does not include API usage.

---

## 2. Protecting API Keys

An **API key** is a password that lets anyone who has it spend your money. Leaked keys are found and abused by automated scanners within minutes of being pushed to a public repository.

1. **Store keys in a `.env` file** in the project, and load them with `pydantic-settings` or `python-dotenv` (taught in Week 1).
2. **Add `.env` to `.gitignore` before your first commit.** Commit a `.env.example` file with the variable names and empty values.
3. **Never paste a key into a notebook, a lesson file, a screenshot or a chat.** Notebooks are often committed with their outputs.
4. **Use one key per project**, so you can revoke one without breaking the others. Name keys clearly (`knowledge-assistant-dev`).
5. **Set spending limits** in each provider's console. Both OpenAI and Anthropic let you control spending; use the strictest option available.
6. **Install a secret scanner** such as [gitleaks](https://github.com/gitleaks/gitleaks) as a pre-commit hook (see [04-git-workflow-for-learning.md](04-git-workflow-for-learning.md)).
7. **If a key leaks, revoke it immediately** in the provider console, then create a new one. Deleting the commit is not enough: the key is already compromised.

Example `.env.example`:

```bash
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
DATABASE_URL=postgresql+psycopg://app:app@localhost:5432/app
```

---

## 3. Estimated Costs

These are rough estimates for the whole program, assuming you follow the cost-saving rules below. Prices change often, so check each provider's pricing page.

| Item | Rough estimate | Main assumptions |
|---|---|---|
| LLM APIs (OpenAI + Anthropic) | USD 20-60 | Small, inexpensive models during development; larger models only for final checks; evaluation runs on small datasets |
| Embedding APIs | Under USD 5 | Embedding models are cheap; local open-source embeddings are free |
| AWS (Week 18 and final project) | USD 0-40 | New-account credits may cover it; resources are deleted after each session |
| Rented GPU (Week 20) | USD 0-15 | Free notebooks when available; otherwise a few hours on a small GPU |
| Everything else | USD 0 | Free tiers, open source, local Docker and Kubernetes |
| **Total** | **about USD 30-120** | |

### Cost-saving rules

1. **Develop with local or small models.** Use Ollama for early experiments and the smallest suitable API model for development. Switch to larger models only to compare quality.
2. **Never call paid APIs in unit tests.** Mock them (Week 14 shows how). Run real calls only in explicit evaluation jobs.
3. **Cache aggressively during development.** The same prompt does not need to be paid for twice (Week 16 explains caching; a simple disk cache helps from Week 5).
4. **Keep evaluation datasets small at first** (20-50 examples), then grow them.
5. **Watch the usage dashboards** of each provider once a week.
6. **In the cloud, delete what you create** at the end of each session, and set a budget alarm before creating anything (Lesson 18.1).
7. **Stop rented GPUs** as soon as you finish. A forgotten GPU is the most common way to lose money on a learning project.

---

## 4. Free Alternatives

| Paid service | Free alternative used in the program |
|---|---|
| LLM APIs | Ollama with small open models (lower quality, fine for learning the mechanics) |
| Embedding APIs | Sentence Transformers models running locally |
| Reranking APIs | Open-source cross-encoder models |
| Managed vector databases | pgvector and Qdrant in Docker |
| LLM observability SaaS | Self-hosted Langfuse in Docker |
| Managed Kubernetes | kind (Kubernetes in Docker) |
| GPUs | Google Colab or Kaggle free tiers |
