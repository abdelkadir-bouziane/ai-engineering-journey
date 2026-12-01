# Development Environment Setup

Set up your machine once, before Week 1. It takes about 90 minutes. You install everything now except the tools of later phases (AWS CLI, kind), which their weeks install.

The instructions target **Linux (Ubuntu)**, the platform this program was prepared on. Notes for macOS and Windows follow each step.

---

## 1. What You Need and When

| Tool | Version | Why | Needed from |
|---|---|---|---|
| Git | 2.40+ | Version control for all your work | Week 1 |
| uv | latest | Python versions, virtual environments, dependencies | Week 1 |
| Python | 3.13 (installed by uv) | The main language of the program | Week 1 |
| VS Code + extensions | latest | Editor, Markdown preview, notebooks | Week 1 |
| Node.js | an LTS version (22 or 24) | React frontends | Week 5 |
| Docker Engine + Compose v2 | 24+ | PostgreSQL, Qdrant, Redis, Langfuse; deployment | Week 6 (useful from Week 1) |
| Ollama | latest | Free local LLMs | Week 4 |
| GPU access | optional | Faster training, vLLM | Week 3 (optional), Week 20 |
| AWS CLI, kind, kubectl, Helm | latest | Cloud and Kubernetes | Weeks 18-19 |

You can check what is already installed with the script in this folder:

```bash
python3 "01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/00-FOUNDATIONS/code/check_environment.py"
```

It prints each tool with its version, marks missing required tools, and installs nothing.

---

## 2. Git

Git is probably installed already (`git --version`). Configure your identity once:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global pull.rebase true
```

Set up an SSH key for GitHub and GitLab if you have not already ([GitHub guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)). Your portfolio will live on GitHub, and Week 17 uses GitLab CI/CD.

---

## 3. uv and Python

**uv** is a fast Python package and project manager. It replaces `pip`, `venv`, `pip-tools`, `pyenv` and `pipx` with one tool, and it creates reproducible environments with a lockfile. Lesson 1.1 explains how it works and compares it with `pip` + `venv`, which you should also know because many projects still use them.

Install uv ([official instructions](https://docs.astral.sh/uv/getting-started/installation/)):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal, then install Python 3.13 with uv ([guide](https://docs.astral.sh/uv/guides/install-python/)):

```bash
uv --version
uv python install 3.13
uv python list --only-installed
```

**Why Python 3.13 and not the newest version?** Your system may already have a newer Python (for example 3.14). That is fine for general use, but AI libraries (PyTorch, vLLM, some tokenizers) sometimes publish packages for the newest Python version months after its release. Python 3.13 is mature and supported by the whole AI stack. uv installs it next to your system Python without touching it, and each project selects its version in `pyproject.toml`.

> **Note (macOS):** the same `curl` command works. **(Windows):** use the PowerShell command from the uv documentation, or better, do the whole program inside WSL2 (Ubuntu), which avoids many path and compiler problems with AI libraries.

---

## 4. VS Code and Extensions

Install [VS Code](https://code.visualstudio.com/download) if needed, then install these extensions (Extensions panel, `Ctrl+Shift+X`):

| Extension | Publisher | Purpose |
|---|---|---|
| Python | Microsoft | Python language support and debugging |
| Pylance | Microsoft | Fast type checking and completion |
| Jupyter | Microsoft | Run notebooks inside VS Code |
| Ruff | Astral Software | Linting and formatting |
| Markdown All in One | Yu Zhang | Better Markdown editing; `Alt+C` toggles checkboxes |
| Markdown Preview Mermaid Support | Matt Bierner | Renders architecture diagrams |
| Docker | Microsoft | Manage containers and Compose files |
| ESLint and Prettier | Microsoft / Prettier | TypeScript and React code quality (from Week 5) |

Recommended settings (`Ctrl+Shift+P` > *Preferences: Open User Settings (JSON)*):

```json
{
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true
  },
  "python.analysis.typeCheckingMode": "standard",
  "files.trimTrailingWhitespace": true
}
```

---

## 5. Node.js

You need Node.js from Week 5 for React frontends. Use an **LTS** (long-term support) version, managed with [nvm](https://github.com/nvm-sh/nvm) so that you can switch versions per project:

```bash
nvm install --lts
nvm use --lts
node --version
```

Check which versions are currently LTS on the [Node.js releases page](https://nodejs.org/en/about/previous-releases).

---

## 6. Docker

Docker runs the databases and services of the program (PostgreSQL with pgvector, Qdrant, Redis, Langfuse) without installing them on your machine, and it is how your projects are deployed.

On Ubuntu, install **Docker Engine** with the Compose plugin by following the [official guide](https://docs.docker.com/engine/install/ubuntu/), then the [post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/) so that you can run Docker without `sudo`. Verify:

```bash
docker --version
docker compose version
docker run --rm hello-world
```

> **Note:** use `docker compose` (with a space, Compose v2). The old `docker-compose` command (with a hyphen) is the deprecated v1 tool.

> **Note (macOS and Windows):** install Docker Desktop.

---

## 7. A Workspace for Your Code

All of your code goes into `03-PRACTICAL-PROJECTS/`, not into the learning library. Create the Week 1 lab folder and a first uv project to verify that everything works:

```bash
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS"
mkdir week-01 && cd week-01
uv init --python 3.13 hello-ai
cd hello-ai
uv add numpy pandas
uv run python -c "import numpy, pandas, sys; print(sys.version.split()[0], numpy.__version__, pandas.__version__)"
```

**Expected output:** a line starting with `3.13`, followed by the installed NumPy and pandas versions, for example:

```text
3.13.18 2.5.5 3.1.2
```

(Tested on 2026-12-01 with uv 0.13.10. Your patch versions may be newer.) uv created a `pyproject.toml`, a `uv.lock` lockfile, a `.venv` virtual environment, a `.python-version` file and a Git repository. Lesson 1.1 explains each of them. You can delete `hello-ai` after this check.

> **Note:** pandas 3 changed some defaults compared with pandas 2 (for example, copy-on-write behavior and a dedicated string type). Many online tutorials still show pandas 2 behavior. Lesson 1.6 points out the differences that matter.

---

## 8. Ollama (Before Week 4)

[Ollama](https://ollama.com/download/linux) runs open language models locally, for free. You use it in Week 4 and whenever you want to develop without paying for API calls.

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama --version
```

Download a model only when Week 4 tells you which one; small models (a few billion parameters) run acceptably on a laptop CPU with 16 GB of RAM, and larger ones need a GPU.

---

## 9. GPU Access

Most of the program runs on a normal laptop CPU. A GPU makes some lessons faster and is required for one.

| Week | Task | Without a GPU |
|---|---|---|
| 3 | Training small networks (Fashion-MNIST) | Works on CPU in minutes |
| 4 | Fine-tuning a small transformer | Works on CPU with a reduced dataset; a free cloud GPU is faster |
| 20 | Serving an LLM with vLLM | Needs an NVIDIA GPU: use a cloud notebook or rent one for a few hours |

**If you do not have an NVIDIA GPU** (for example a laptop with Intel or AMD integrated graphics), use one of these:

| Option | Cost | Notes |
|---|---|---|
| [Google Colab](https://colab.research.google.com/) | Free tier; paid plans | Free GPUs are available but not guaranteed and sessions are time-limited |
| [Kaggle Notebooks](https://www.kaggle.com/code) | Free | Weekly GPU quota; requires phone verification |
| Rented cloud GPU (RunPod, Lambda, Vast.ai, Modal and others) | Pay per hour | Best for Week 20; small GPUs usually cost from a few tens of cents to a few dollars per hour. Always stop the machine when you finish |

Lesson 3.6 shows how to write code that uses a GPU when one is available and falls back to the CPU otherwise.

---

## 10. Final Check

Run the check script again:

```bash
python3 "01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/00-FOUNDATIONS/code/check_environment.py"
```

All required tools should be marked `OK`. Optional tools can stay missing until their week.

## Troubleshooting

| Problem | Fix |
|---|---|
| `uv: command not found` after installing | Open a new terminal, or run `source $HOME/.local/bin/env` |
| `permission denied` with Docker | Finish the Docker post-installation steps, then log out and in again |
| A package fails to build on Python 3.14 | Use Python 3.13 for the project: `uv python pin 3.13`, then `uv sync` |
| VS Code uses the wrong Python | `Ctrl+Shift+P` > *Python: Select Interpreter* > choose the project's `.venv` |
| Port 5432 already in use | A local PostgreSQL is running; stop it or map the container to another port (for example `5433:5432`) |
