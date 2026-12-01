# Git Workflow for Learning

You already use Git professionally. This page only defines the conventions for this program, so that your work is safe, your history is useful, and your repositories are ready to become a portfolio.

---

## 1. Repositories

| Repository | Contains | Visibility |
|---|---|---|
| `ai-engineering-journey` (this whole folder, optional) | Learning documentation, tracker, labs, career notes | **Private** (it will contain personal notes and job applications) |
| `enterprise-knowledge-assistant` | Major Project 1 (`03-PRACTICAL-PROJECTS/01-...`) | Private while building, **public** when presentable |
| `autonomous-business-agent` | Major Project 2 | Same |
| `final-integrated-ai-project` (name it after your product) | Final project | Same |

If you version the whole journey folder, exclude the three project folders from it (add them to its `.gitignore`), because each project has its own repository.

## 2. A `.gitignore` for AI Projects

Start every Python project with at least:

```text
# Python
__pycache__/
*.py[cod]
.venv/
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/

# Secrets
.env
.env.*
!.env.example

# Data and models (never commit large or private data)
data/raw/
data/processed/
*.parquet
*.pt
*.pth
*.safetensors
*.onnx
mlruns/

# Notebooks
.ipynb_checkpoints/

# Node
node_modules/
dist/

# OS and editors
.DS_Store
.idea/
```

**Data and model files do not belong in Git.** Commit a small script or a `data/README.md` that explains how to download the data instead. Week 20 introduces tools for versioning data and models.

## 3. Commits

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), a widely used format that makes history readable and can generate changelogs:

```text
feat(retrieval): add hybrid search with reciprocal rank fusion
fix(auth): reject expired refresh tokens
test(rag): add golden dataset regression test
docs(adr): record decision to use pgvector
refactor(llm): extract provider interface
chore(deps): upgrade fastapi
```

Commit small, working steps. A commit history that shows how a project was built is a strong signal for reviewers of your portfolio.

## 4. Branches and Tags for Projects

- `main` always works.
- One branch per milestone or feature (`m04-ingestion`), merged into `main` with a merge request or pull request, even if you are alone. Writing a short description of each merge request is good practice for professional work and gives you material for interviews.
- Tag each finished milestone: `git tag -a m04 -m "Milestone 4: ingestion pipeline"`.

## 5. Pre-commit Hooks

[pre-commit](https://pre-commit.com/) runs checks automatically before each commit. A good starting configuration for this program (`.pre-commit-config.yaml`):

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.6         # latest tag on 2026-12-01; `pre-commit autoupdate` refreshes it
    hooks:
      - id: ruff-check   # older configurations use the legacy id `ruff`
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.30.1         # latest tag on 2026-12-01
    hooks:
      - id: gitleaks
```

Install it once per repository:

```bash
uv tool install pre-commit
pre-commit install
pre-commit autoupdate   # updates every hook to its latest tag
```

`pre-commit autoupdate` replaces the version tags above with the newest ones, so the example stays valid even after new releases.

## 6. GitHub and GitLab Together

Your portfolio is on GitHub, and Week 17 teaches GitLab CI/CD. Two simple options:

1. **Host on GitLab, mirror to GitHub:** GitLab can push-mirror a repository to GitHub automatically.
2. **Host on GitHub, and use GitHub Actions** for the public repositories. Week 17 shows both GitLab CI/CD and the GitHub Actions equivalent.

Choose one per project, and document the choice in the project README.
