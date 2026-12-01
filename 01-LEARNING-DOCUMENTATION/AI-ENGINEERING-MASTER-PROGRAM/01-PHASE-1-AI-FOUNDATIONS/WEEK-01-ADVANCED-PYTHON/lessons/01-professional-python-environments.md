# Lesson 1.1: Professional Python Environments and Dependency Management

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 45 minutes |
| **Prerequisites** | [00-FOUNDATIONS](../../../00-FOUNDATIONS/README.md) completed (uv installed) |
| **Theory** | Ebook Chapter 2, sections 2.3 and 2.4 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch02-python-for-professional-ai-development.md#23-environments-and-dependency-management)) |
| **Code** | Commands only; run them in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/` |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Create a Python project with uv and explain every file it generates.
2. Add, remove and upgrade runtime and development dependencies, and explain what the lockfile records.
3. Recreate an identical environment on another machine or in CI with one command.
4. Work with the classic `venv` + `pip` + `requirements.txt` workflow, which you will meet in older projects.
5. Run single-file scripts with inline dependencies for quick experiments.

## Concept Recap

A **virtual environment** is an isolated folder of installed packages tied to one Python interpreter. Each project gets its own, so projects cannot break each other. A project declares what it needs in **pyproject.toml** with version ranges (`pandas>=3.0`), and a **lockfile** records the exact version of every package in the dependency tree, so the environment can be rebuilt identically. **uv** manages all of this: Python versions, environments, dependency resolution, locking and running commands. Chapter 2 explains why this matters so much in AI projects: they have many large dependencies with compiled code, and a silently changed dependency can change results rather than crash.

| Term | Definition |
|---|---|
| **Resolution** | Finding one version of every package that satisfies all declared ranges at once |
| **Lockfile** (`uv.lock`) | Exact versions and hashes of the whole resolved tree, for all platforms |
| **Sync** | Making the virtual environment match the lockfile exactly (installing and removing packages) |
| **Dependency group** | A named set of extra dependencies, such as `dev` for test and lint tools |
| **Build backend** | The tool that turns the project into an installable package (`uv_build` here) |

## Setup

Open a terminal in your labs folder:

```bash
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS"
mkdir -p week-01 && cd week-01
uv --version
```

## Step 1: Why Not Just `pip install`?

On recent Linux distributions, the system Python refuses to install packages:

```bash
python3 -m pip install requests
```

**Expected output** (Ubuntu)

```text
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
```

**How it works**

- The operating system itself uses Python. Installing random packages into it could break system tools, so distributions mark it as *externally managed* (a Python standard, PEP 668).
- This is not a problem to work around: it is the reminder of a rule you should follow anyway. **Every project gets its own environment.**

See which Python interpreters uv can use:

```bash
uv python list --only-installed
```

You should see the Python 3.13 installed during setup, and probably your system Python (3.14 on Ubuntu 26.04).

## Step 2: Create a Project

```bash
uv init --python 3.13 ticket-lab
cd ticket-lab
```

**Expected output**

```text
Initialized project `ticket-lab` at `.../week-01/ticket-lab`
```

uv created these files (and a Git repository):

```text
ticket-lab/
├── .gitignore
├── .python-version         ← "3.13": the Python version for this project
├── README.md
├── pyproject.toml          ← project metadata and dependencies
└── src/
    └── ticket_lab/
        └── __init__.py     ← the package, in a src layout
```

Open `pyproject.toml`:

```toml
[project]
name = "ticket-lab"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
authors = [
    { name = "Your Name", email = "you@example.com" }
]
requires-python = ">=3.13"
dependencies = []

[project.scripts]
ticket-lab = "ticket_lab:main"

[build-system]
requires = ["uv_build>=0.13.10,<0.14.0"]
build-backend = "uv_build"
```

**How it works**

- `[project]` is standard metadata defined by Python packaging specifications. Every modern tool (pip, uv, Poetry, build tools) reads it.
- `requires-python` declares which Python versions the project supports. `.python-version` selects the one used locally.
- `[project.scripts]` creates a command: `ticket-lab` calls the function `main` in the package `ticket_lab`.
- `[build-system]` says how to build the package. Because there is a build system, uv installs your project *into* its own environment, so `import ticket_lab` works from anywhere, including tests.
- uv takes the author from your Git configuration.

Run the generated command:

```bash
uv run ticket-lab
```

**Expected output**

```text
Hello from ticket-lab!
```

`uv run` creates the `.venv` folder on first use, installs the project, and runs the command inside the environment. You never need to activate anything.

> **Note:** uv's defaults have changed over time. Since recent versions, `uv init` creates a packaged project with a src layout, as shown here. Use `uv init --no-package` for a plain folder with a `main.py` and no build system (good for a collection of scripts), or `uv init --lib` for a library (it adds a `py.typed` marker that tells type checkers the package ships type hints). Older tutorials show the `main.py` layout as the default.

## Step 3: Add Dependencies

```bash
uv add "pandas>=3.0"
```

**Expected output** (versions may be newer for you)

```text
Installed 5 packages in 9ms
 + numpy==2.5.5
 + pandas==3.1.2
 + python-dateutil==4.0.0
 ~ ticket-lab==0.1.0 (from file:///.../ticket-lab)
 + tzdata==2026.6
```

**How it works**

`uv add` did three things in one command:

1. **Declared** the dependency in `pyproject.toml`: `dependencies = ["pandas>=3.0"]`.
2. **Resolved and locked**: it computed the whole dependency tree (pandas needs NumPy, python-dateutil and tzdata) and wrote exact versions to `uv.lock`.
3. **Synced**: it installed exactly those versions into `.venv`.

You asked for one package and got four: these are **transitive dependencies**. The lockfile pins them too, which is the whole point. Without a lockfile, a new release of NumPy could change your environment next week without any change on your side.

Open `uv.lock` to see its structure, but never edit it by hand: it is generated. **Commit it to Git**, together with `pyproject.toml` and `.python-version`.

## Step 4: Development Dependencies

Tools that you need while developing, but that production does not need, go into a **dependency group**:

```bash
uv add --dev pytest ruff
```

`pyproject.toml` now ends with:

```toml
[dependency-groups]
dev = [
    "pytest>=9.2.0",
    "ruff>=0.17.6",
]
```

**How it works**

- `uv sync` installs the `dev` group by default, so your local environment has the tools.
- In production (for example in a Docker image, Week 17), install without it: `uv sync --no-dev`. Smaller images, fewer packages to patch, smaller attack surface.
- You can define other groups, such as `docs` or `notebooks`, with `uv add --group notebooks ipykernel`.

## Step 5: Look Inside the Virtual Environment

```bash
ls .venv
cat .venv/pyvenv.cfg
```

**Expected output** (paths shortened)

```text
CACHEDIR.TAG  bin  lib  lib64  pyvenv.cfg

home = .../uv/python/cpython-3.13-linux-x86_64-gnu/bin
implementation = CPython
uv = 0.13.10
version_info = 3.13
include-system-site-packages = false
prompt = ticket-lab
```

**How it works**

- `bin/` contains a `python` executable linked to the real interpreter (`home`), the scripts of installed packages (`pytest`, `ruff`, `ticket-lab`) and `activate` scripts.
- `lib/python3.13/site-packages/` contains the installed packages.
- `include-system-site-packages = false`: packages of the system Python are invisible. Total isolation.
- There is **no `pip`** inside a uv environment. To install something, use `uv add` (recorded in the project) or, for a temporary experiment, `uv pip install` (not recorded).

Two ways to run commands in the environment:

```bash
uv run pytest               # recommended: always uses the right environment, syncs first
source .venv/bin/activate   # classic: puts .venv/bin first on PATH for this shell
pytest
deactivate
```

In VS Code, select the interpreter once per project: `Ctrl+Shift+P` > *Python: Select Interpreter* > `./.venv/bin/python`.

## Step 6: Inspect, Upgrade and Remove

```bash
uv tree --depth 1
```

**Expected output**

```text
ticket-lab v0.1.0
├── pandas v3.1.2
├── pytest v9.2.0 (group: dev)
└── ruff v0.17.6 (group: dev)
```

Useful maintenance commands:

| Goal | Command |
|---|---|
| See the full dependency tree | `uv tree` |
| Upgrade one package within its declared range | `uv lock --upgrade-package pandas` then `uv sync` |
| Upgrade everything within the declared ranges | `uv lock --upgrade` then `uv sync` |
| Check that `uv.lock` matches `pyproject.toml` | `uv lock --check` |
| Remove a runtime dependency | `uv remove pandas` |
| Remove a development dependency | `uv remove --dev ruff` |
| Change the project's Python version | `uv python pin 3.12` then `uv sync` |

If you forget `--dev` when removing a development tool, uv tells you:

```text
hint: `ruff` is in the `dev` group (try: `uv remove ruff --group dev`)
```

## Step 7: Reproduce the Environment Anywhere

On a new machine, a teammate's laptop or a CI runner, the whole setup is:

```bash
git clone <repository-url>
cd ticket-lab
uv sync --locked
```

**How it works**

- `uv sync` reads `uv.lock`, downloads Python 3.13 if needed, creates `.venv` and installs the exact locked versions.
- `--locked` makes the command **fail** if `uv.lock` is out of date with `pyproject.toml`, instead of silently updating it. Use it in CI: a pipeline should test exactly what was committed.

Some tools and platforms still expect a `requirements.txt`. Generate one from the lockfile instead of maintaining it by hand:

```bash
uv export --format requirements.txt --no-dev --no-hashes > requirements.txt
```

**Expected output** (first lines of the file)

```text
# This file was autogenerated by uv via the following command:
#    uv export --format requirements.txt --no-dev --no-hashes
-e .
numpy==2.5.5
    # via pandas
pandas==3.1.2
    # via ticket-lab
```

## Step 8: The Classic Workflow (venv + pip)

Many existing projects, tutorials and company codebases use the standard library's `venv` module and `pip`. You must be comfortable with it too:

```bash
python3.13 -m venv .venv            # create the environment
source .venv/bin/activate           # activate it
python -m pip install "pandas>=3.0" # install into it
python -m pip freeze > requirements.txt   # pin exact versions (manually)
python -m pip install -r requirements.txt # reproduce elsewhere
```

| Task | Classic | uv |
|---|---|---|
| Create an environment | `python -m venv .venv` | automatic (`uv sync`, `uv run`) |
| Install a dependency | `pip install X` (not recorded) | `uv add X` (recorded and locked) |
| Pin exact versions | `pip freeze > requirements.txt` | automatic (`uv.lock`) |
| Reproduce | `pip install -r requirements.txt` | `uv sync --locked` |
| Install a Python version | separate tool (pyenv, system packages) | `uv python install 3.13` |
| Speed | slow on large AI dependency trees | typically many times faster |

> **Tip:** always call pip as `python -m pip`. It guarantees that you use the pip of the active interpreter, not another one found first on your `PATH`.

## Step 9: Scripts with Inline Dependencies

For one-off experiments (testing an API, converting a file), creating a project is overkill. A standard format lets a single Python file declare its own dependencies in a comment block:

```bash
uv init --script fetch.py --python 3.13
uv add --script fetch.py httpx
```

`fetch.py` now starts with:

```python skip
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "httpx>=0.29.0",
# ]
# ///
```

Add your code below the block, then run it with `uv run fetch.py`. uv creates a temporary, cached environment with exactly these dependencies. This is ideal for small AI experiments you want to share: the file is self-contained and reproducible.

For a quick test without even editing the file: `uv run --with rich python -c "import rich; print('ok')"`.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Installing packages into the system Python with `sudo pip` | Broken system tools; "works on my machine" | One environment per project; never `sudo pip` |
| Not committing `uv.lock` | Teammates and CI get different versions | Commit `pyproject.toml`, `uv.lock` and `.python-version` |
| Committing `.venv/` | Huge repository, platform-specific binaries | `.venv/` in `.gitignore` (uv adds it) |
| `pip install` inside a uv project | Package missing after the next `uv sync` (sync removes unrecorded packages) | `uv add` to record it |
| VS Code using another interpreter | "Module not found" in the editor but `uv run` works | Select `./.venv/bin/python` as interpreter |
| Using a brand-new Python version for AI work | A package fails to build because no wheel exists yet | Pin a mature version (`uv python pin 3.13`) |
| Upper-bounding everything (`pandas==3.1.2` in pyproject) | Impossible resolutions when combining packages | Ranges in pyproject, exact pins in the lockfile |

## Best Practices

- One project, one environment, created by the tool, never by hand.
- Declare **ranges** in `pyproject.toml` (what is compatible) and let the **lockfile** pin exact versions (what is installed).
- Keep development tools in the `dev` group; production installs use `--no-dev`.
- Use `uv sync --locked` in CI and Docker builds.
- Upgrade dependencies deliberately (for example monthly), run the tests and evaluations, and commit the new lockfile in its own commit.
- Prefer `uv run <command>` in documentation and scripts: it works for anyone, activated or not.

## Real-World Use Cases

- **Onboarding:** a new engineer runs `uv sync` and has a working environment in seconds, instead of a day of fighting dependency conflicts.
- **Reproducing an ML result:** months later, the lockfile tells you exactly which versions produced a model, which is required to debug a quality regression.
- **Containers:** Week 17 builds Docker images with `uv sync --locked --no-dev`, using the lockfile for fast, cached, reproducible builds.
- **Security patching:** when a vulnerability is announced in a library, `uv tree` shows which of your dependencies pulls it in.

## Knowledge Check

1. **KC 1.1.1** What is the difference between the version range in `pyproject.toml` and the version in `uv.lock`? Why do you need both?
2. **KC 1.1.2** Your CI pipeline runs `uv sync --locked` and fails. What does that tell you, and how do you fix it?
3. **KC 1.1.3** Why does `uv run` not require you to activate the environment?
4. **KC 1.1.4** A colleague installed a package with `uv pip install`, and it disappeared after `uv sync`. Explain why.
5. **KC 1.1.5** When would you choose `uv init --no-package` over the default?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [uv: Working on projects](https://docs.astral.sh/uv/guides/projects/) - the official guide to the commands used in this lesson.
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) - every field explained.

> **Verification note:** all commands and outputs were run on 2026-12-01 with uv 0.13.10, Python 3.13.18, on Ubuntu 26.04.
