# Chapter 2: Python for Professional AI Development

Python is the working language of artificial intelligence. Research papers publish Python code, model providers publish Python SDKs first, and nearly every library you will use in this book, from NumPy to PyTorch to LangGraph, is used from Python. You may already write Python professionally. This chapter is not a language tutorial. It explains the parts of Python that matter specifically when you build AI systems, and the reasons behind the professional practices that separate maintainable AI code from the fragile scripts and notebooks that fill the internet.

You will learn why Python dominates AI despite being a slow language, how its execution model affects the performance of your code, how environments and dependencies work and why they cause so many problems in AI projects, how to structure a project, why type hints and data validation are especially valuable when working with models, which language features appear in every AI codebase, and how to use notebooks without letting them damage your engineering discipline.

## 2.1 Why Python Is the Language of AI

Python is not fast. A simple loop in pure Python is often a hundred times slower than the same loop in C, Java or Rust. Yet the fastest AI systems in the world are controlled from Python. The explanation is that Python is used as a **glue language**: the heavy computation happens in optimized native code written in C, C++, Fortran, Rust or CUDA (the programming platform for NVIDIA GPUs), and Python orchestrates it.

When you multiply two large matrices with NumPy or train a network with PyTorch, Python spends a few microseconds deciding what to do, and then hands the work to native code that runs at full speed on the CPU or GPU. The cost of Python itself becomes negligible, as long as you hand over large chunks of work at once. This is the single most important performance idea in AI programming, and Chapter 3 develops it in detail under the name of **vectorization**.

Several other reasons explain Python's position. Its syntax is readable, which matters in a field where researchers, data scientists and engineers share code. Its ecosystem is unmatched: numerical computing, data manipulation, visualization, classical ML, deep learning, NLP, model serving and LLM tooling all have mature Python libraries. And network effects reinforce the choice: because everyone publishes Python, everyone uses Python.

Other languages still matter. TypeScript is common for AI application frontends and some backends, and most providers offer TypeScript SDKs. Performance-critical infrastructure, such as inference servers and tokenizers, is often written in C++ or Rust. But the model-facing work of an AI engineer happens overwhelmingly in Python.

## 2.2 How Python Runs Your Code, and Why It Matters

### Everything is an object

The standard Python implementation, **CPython**, compiles your source code to bytecode and executes it in an interpreter. Every value is a full object on the heap: even the integer `3` carries a type pointer, a reference count and its value. A Python list of a million numbers is a million separate objects plus an array of pointers to them.

This design makes Python flexible, but it has a cost. Adding two numbers in a Python loop requires looking up types, dispatching to the right addition method and creating a new object for the result, for every single element. Native code adding two arrays of numbers just runs a tight loop over contiguous memory. This is why the same computation can be two orders of magnitude faster with NumPy than with a Python loop.

### The Global Interpreter Lock and concurrency

CPython has a **Global Interpreter Lock (GIL)**: a lock that allows only one thread at a time to execute Python bytecode. Two consequences matter in practice.

First, Python threads do not speed up **CPU-bound** work written in pure Python, because only one thread runs Python code at a time. Native libraries such as NumPy and PyTorch release the GIL during their heavy computations, so they can still use several cores.

Second, threads work well for **I/O-bound** work, such as waiting for network responses, because a thread waiting for I/O releases the GIL and lets others run.

Recent Python versions are changing this picture. Python 3.13 introduced an experimental **free-threaded** build without the GIL, and Python 3.14 made that build officially supported, although it is not yet the default and not every library supports it. For the work in this book, the classic model is the one to understand.

Python offers three models for doing several things at once:

| Model | Good for | Example in AI work |
|---|---|---|
| Threads | I/O-bound work in simple programs | Downloading files in parallel |
| Processes | CPU-bound pure-Python work | Preprocessing a large dataset on several cores |
| Asyncio | Many concurrent I/O operations | Sending hundreds of LLM API requests concurrently |

AI applications are dominated by I/O: calling model APIs, querying databases and vector indexes, fetching documents. A request to a language model can take several seconds, during which your program is only waiting. This is why modern AI backends, including FastAPI applications and the official LLM SDKs, rely heavily on **asyncio**, which section 2.7 explains.

## 2.3 Environments and Dependency Management

### Why dependencies are hard in AI projects

AI projects depend on many large libraries, which depend on each other with strict version requirements, and some of which include compiled code built for specific Python versions, operating systems and hardware. A typical project may pull in more than a hundred packages. Two problems follow.

The first is **conflicts**. Project A needs version 1 of a library and project B needs version 2. If both are installed into the same Python, one of them breaks. The second is **reproducibility**. Code that runs today may fail next month because a dependency released a new version with different behavior. In machine learning, this is particularly dangerous, because a changed dependency can silently change results instead of raising an error.

### Virtual environments

A **virtual environment** is an isolated directory containing its own Python packages, linked to a Python interpreter. Each project gets its own environment, so projects cannot interfere with each other. Activating an environment simply puts its executables first on your `PATH`. There is nothing magical about it: it is a folder with a `bin` (or `Scripts`) directory, a `lib/.../site-packages` directory and a small configuration file pointing to the base interpreter.

The rule is simple and absolute: **never install project dependencies into your system Python**. Use one virtual environment per project.

### Packages, indexes and wheels

Python packages are published on the **Python Package Index (PyPI)**. A package is distributed either as a source distribution, which may need compilation on your machine, or as a **wheel**, a pre-built archive for a specific Python version and platform. Wheels are why installing NumPy takes seconds instead of compiling C code for minutes. When a library has no wheel for your Python version yet, the installer falls back to building from source, which often fails for libraries with complex native code. This is the practical reason for using a slightly older, well-supported Python version for AI work.

### Declaring dependencies: version specifiers

A project declares the packages it needs with **version specifiers**, such as `pandas>=2.2` or `numpy>=2,<3`. Most libraries follow **semantic versioning** in spirit: a version `MAJOR.MINOR.PATCH` increases the major number for incompatible changes, the minor number for new compatible features and the patch number for bug fixes. A declaration such as `numpy>=2,<3` therefore means "any version of NumPy 2". In practice, not every project follows semantic versioning strictly, which is one reason lockfiles exist.

### Lockfiles: from "compatible" to "exact"

A declaration such as `pandas>=2.2` describes what is *compatible*. It does not say which exact version is installed today. A **lockfile** records the exact version of every package in the dependency tree, including indirect dependencies, together with file hashes. Installing from a lockfile reproduces the same environment on another machine or in a container.

| Level | What is recorded | Reproducibility |
|---|---|---|
| No declaration | Nothing; "it works on my machine" | None |
| Requirements with ranges | Direct dependencies with allowed versions | Weak: versions drift over time |
| Pinned requirements | Exact versions of all packages (`pip freeze`) | Good, but manual and platform-specific |
| Lockfile | Exact versions, hashes, all platforms | Strong and automated |

### pyproject.toml

Modern Python projects describe themselves in a single file, **pyproject.toml**, using a standard format. It contains the project name and version, the supported Python versions, the dependencies, optional groups of development dependencies, configuration for tools such as linters and test runners, and the **build backend** that knows how to turn the project into an installable package. Older projects use `setup.py` and `requirements.txt` files, which you will still encounter.

### Tools

Several tools manage environments and dependencies. They implement the same concepts differently.

| Tool | What it does | When it fits |
|---|---|---|
| pip + venv | Standard installer and environment module | Simple scripts; understanding the basics |
| uv | Fast all-in-one tool: Python versions, environments, lockfiles | Recommended default for new projects |
| Poetry | Dependency management and packaging with a lockfile | Existing projects that already use it |
| conda | Environments with Python and non-Python packages | Complex native dependencies, some scientific stacks |

This program uses **uv**, a tool written in Rust that replaces several older tools and is dramatically faster. It installs Python versions, creates environments, resolves dependencies, maintains a lockfile (`uv.lock`) and runs commands inside the project environment. Its speed matters more than it seems: when creating an environment takes seconds instead of minutes, you recreate environments freely, which keeps them clean.

**conda** deserves a note because many AI tutorials use it. It manages packages that are not Python libraries, such as compiled numerical libraries and GPU toolkits. This was essential when GPU libraries were difficult to install. Today, PyTorch and most AI libraries publish wheels that include what they need, so the plain Python tooling is usually sufficient.

> **In practice:** a reproducible AI project has a `pyproject.toml` with dependency ranges, a committed lockfile, a pinned Python version, and a single command that recreates the environment. Combined with a container image (Chapter 32), this removes almost all "works on my machine" problems.

## 2.4 Structuring a Python Project

### Modules, packages and imports

A **module** is a Python file. A **package** is a directory of modules that can be imported, traditionally marked by an `__init__.py` file. When you write `import mypackage.loader`, Python searches a list of locations (`sys.path`) for a package called `mypackage`. Most import problems come from code accidentally depending on the current working directory being part of that list, which is true when you run a script from the project folder but not when the code runs in a test, a container or another machine.

### The src layout

Two common layouts exist. In a **flat layout**, the package directory sits at the root of the project. In a **src layout**, it sits inside a `src/` directory.

```text
my-project/
  pyproject.toml
  uv.lock
  README.md
  src/
    my_project/
      __init__.py
      config.py
      loaders.py
      cleaning.py
  tests/
    test_cleaning.py
```

The src layout prevents a subtle class of bugs: because the package is not importable from the project root by accident, your tests are forced to import the *installed* package, exactly as users and production code will. This is why modern tools, including uv, create this layout by default.

### Applications and libraries

An **application** is something you run: an API service, a command-line tool, a training pipeline. A **library** is something other code imports. The distinction affects dependency declarations. A library declares wide version ranges so it can be combined with many other packages. An application can pin exact versions, because nothing else depends on it. Your projects in this program are mostly applications, which may contain internal libraries.

### Configuration belongs outside the code

API keys, database URLs, model names, timeouts and feature flags change between environments (your laptop, a test server, production). They should not be hard-coded. A widely adopted principle, from the *twelve-factor app* methodology, is to store configuration in the **environment**: environment variables, often loaded from a `.env` file during development. Secrets must never be committed to version control. Section 2.6 shows how Pydantic turns environment variables into a validated, typed configuration object.

### A typical AI project

Real AI projects add a few folders to this layout: `data/` for local datasets (not committed to Git), `notebooks/` for exploration, `scripts/` for one-off jobs such as data ingestion, `prompts/` or a prompts module for versioned prompt templates, and `evals/` for evaluation datasets and runners. The guiding principle is that any code which runs in production lives in the package, is imported, and is tested, while notebooks and scripts only call it.

## 2.5 Type Hints and Static Analysis

### What type hints are

**Type hints** are annotations that declare the expected types of variables, function parameters and return values:

```python
def average_rating(ratings: list[float]) -> float | None:
    if not ratings:
        return None
    return sum(ratings) / len(ratings)
```

Python itself does not enforce type hints at runtime. Calling `average_rating("hello")` still runs and fails in its own way. The value of type hints comes from **static analysis tools** such as mypy and Pyright, which read your code without running it and report inconsistencies, and from editors, which use them for completion and navigation. This approach is called **gradual typing**: you can add types progressively, and untyped code keeps working.

### Why types matter more in AI code

AI code moves data between many shapes and representations: raw files, data frames, arrays, tensors, JSON documents, model responses and database rows. Errors at these boundaries are common and often silent. A function that expects a list of strings but receives a single string may iterate over its characters and produce garbage without raising an error. Type checkers catch many of these mistakes before the code runs. Types also serve as documentation, which matters when the code is read by colleagues, by your future self, and increasingly by AI coding assistants, which produce better code in well-typed codebases.

### The constructs you will use most

Modern Python (3.10 and later) offers a concise syntax:

| Construct | Meaning |
|---|---|
| `list[str]`, `dict[str, int]` | Built-in generic collections |
| `Optional[int]` | A value that may be missing; modern code uses the shorter union syntax shown in `average_rating` above |
| `Literal["low", "high"]` | One of a fixed set of values |
| `TypedDict` | A dictionary with known keys and value types |
| `Protocol` | Any object that has certain methods (structural typing) |
| `Callable[[str], int]` | A function taking a string and returning an integer |

**Protocols** deserve a special mention. A protocol describes what an object can do rather than what class it inherits from. For example, you can define a protocol `LLMClient` with a method `complete(prompt: str) -> str`, and any class with that method satisfies it, including a fake client used in tests. This style of design makes it easy to swap a real model for a mock, or one provider for another, and you will use it throughout the projects.

Python 3.12 added a dedicated syntax for generic functions and classes, such as `def first[T](items: list[T]) -> T`, which you will meet in newer codebases.

> **Note:** type hints for numerical arrays are limited. Tools can check that a value is a NumPy array, and even its element type, but generally not its shape. Shape bugs, such as mixing up rows and columns, remain a frequent source of errors in AI code, which is why the lessons check shapes explicitly with assertions.

## 2.6 Data Validation with Dataclasses and Pydantic

### Validate at the boundaries

Every system receives data from outside: HTTP requests, files, databases, environment variables, and in AI systems, the outputs of models. None of it can be trusted to have the expected structure. A robust design validates data **once, at the boundary**, and converts it into well-typed objects. Inside the system, code can then rely on those objects without defensive checks everywhere. This principle is often summarized as **parse, don't validate**: instead of checking data and keeping it in an untyped form, transform it into a type that can only hold valid data.

### Dataclasses

Python's standard **dataclasses** generate the boilerplate of simple classes: the constructor, a readable representation, comparison and, optionally, immutability. They are excellent for internal data structures. They do not validate anything: a dataclass field declared as `int` will happily store a string.

### Pydantic

**Pydantic** is the most widely used data validation library in Python, and a central piece of the AI ecosystem. A Pydantic model looks like a dataclass, but it validates and converts data when an instance is created:

```python
from typing import Literal
from pydantic import BaseModel, Field

class Ticket(BaseModel):
    id: int
    priority: Literal["low", "medium", "high"]
    rating: float | None = Field(default=None, ge=1, le=5)

Ticket.model_validate(
    {"id": "42", "priority": "high", "rating": 4}
)
# Ticket(id=42, priority='high', rating=4.0)
```

The string `"42"` was converted to the integer 42, because Pydantic, by default, performs safe conversions in **lax mode**. An invalid priority or a rating of 7 would raise a `ValidationError` that lists every problem, with its location. A **strict mode** disables conversions when you need exact types.

Pydantic matters for AI engineers for four reasons. It validates API requests and responses in FastAPI, the backend framework of this program. It loads configuration from environment variables through its companion package, **pydantic-settings**. It **serializes** objects to dictionaries and JSON. And it generates **JSON Schema**, a standard description of the structure of JSON data. JSON Schema is exactly what LLM providers use to constrain models to produce structured output and to describe the tools a model can call (Chapter 15). In practice, you define a Pydantic model once, and use it to tell the model what to produce, to validate what the model actually produced, and to pass the result safely to the rest of your system.

| Feature | Dataclass | Pydantic model |
|---|---|---|
| Generates constructor and representation | Yes | Yes |
| Validates types at runtime | No | Yes |
| Converts compatible values | No | Yes (lax mode) |
| JSON serialization and JSON Schema | No | Yes |
| Speed | Fastest | Fast (validation core written in Rust) |
| Best for | Internal structures | Data crossing a boundary |

## 2.7 Language Features You Will Meet Everywhere

Four Python features appear constantly in AI code, often in ways that surprise developers coming from other languages.

### Generators and lazy evaluation

A **generator** is a function that produces values one at a time with `yield`, pausing between values. Generators let you process data that does not fit in memory, such as a large file read line by line, and they model **streams** naturally. When a language model streams its answer token by token (Chapter 13), the SDK typically exposes the stream as an iterator that you consume in a loop, and your own server can forward each piece to the browser as it arrives.

```python
def read_batches(path: Path, size: int
                 ) -> Iterator[list[str]]:
    batch: list[str] = []
    with path.open() as f:
        for line in f:
            batch.append(line.rstrip("\n"))
            if len(batch) == size:
                yield batch
                batch = []
    if batch:
        yield batch
```

Batching, as in this example, is everywhere in AI work: models are much more efficient when they process many inputs at once.

### Context managers

A **context manager** sets something up and guarantees that it is cleaned up, using the `with` statement. Files, database connections, HTTP clients, locks and timers are all managed this way. In PyTorch, `with torch.no_grad():` temporarily disables gradient tracking during evaluation. You can write your own context managers with the `contextlib.contextmanager` decorator, for example to time a block of code or to temporarily change a configuration.

### Decorators

A **decorator** is a function that wraps another function to add behavior, applied with the `@` syntax. AI code uses decorators for retries with backoff when an API call fails, for caching results (`functools.cache` and `functools.lru_cache`), for timing and logging, for registering tools that a model may call, and in frameworks such as FastAPI to declare routes. Understanding that a decorator is simply a function returning a function removes most of the mystery from these frameworks.

### Asynchronous programming

**Asyncio** lets one thread handle many I/O operations concurrently. A function defined with `async def` is a **coroutine**. When it reaches an `await` on a slow operation, such as a network request, it yields control to the **event loop**, which runs other coroutines until the result is ready.

```python
async def classify_all(texts: list[str]) -> list[str]:
    tasks = [classify(text) for text in texts]
    return await asyncio.gather(*tasks)
```

If `classify` calls a language model and each call takes two seconds, classifying a hundred texts sequentially takes over three minutes, while running them concurrently takes a few seconds, limited mainly by the provider's rate limits. This pattern appears in batch processing, evaluation pipelines and agent tools. Async code has its own discipline: never call a blocking function (such as a synchronous HTTP client or a slow computation) inside a coroutine, because it blocks the whole event loop.

## 2.8 Writing Clean, Maintainable AI Code

AI code has a reputation for being messy. Part of this reputation comes from its research origins, where code is written once to produce a result and then abandoned. Production AI code must be maintained for years by teams, and the usual principles of software engineering apply, with a few specific emphases.

**Separate I/O from logic.** Functions that read files, call APIs or write to databases should be thin. The transformations in between should be **pure functions**: given the same inputs, they return the same outputs and have no side effects. Pure functions are easy to test, easy to reuse and easy to reason about. A data cleaning pipeline written as a chain of pure functions, each taking a data frame and returning a new one, can be tested piece by piece.

**Make configuration explicit.** Model names, temperatures, chunk sizes and thresholds are configuration, not constants buried in functions. Group them in a typed configuration object, so that an experiment or a deployment can change them without code changes, and so that you can record exactly which configuration produced which result.

**Handle errors deliberately.** Catch specific exceptions, add context to the error message, and decide explicitly what should happen: retry, fall back to another strategy, skip the item and record it, or stop. A bare `except:` that silently ignores errors is especially harmful in data pipelines, where it turns a visible crash into silently missing data.

**Log instead of print.** The `logging` module lets you control verbosity, add timestamps and context, and send records to files or monitoring systems. In AI systems, logs (and the traces of Chapter 29) are often the only way to understand why a model produced a strange answer.

**Test what can be tested.** Data transformations, prompt construction, parsing of model outputs and business rules are deterministic and should have unit tests. The **pytest** framework makes this pleasant with plain `assert` statements, **fixtures** that prepare test data, and **parametrization** that runs the same test on many inputs. The probabilistic parts are measured with evaluation instead (Chapter 27).

**Make results reproducible.** Randomness is everywhere in ML: data shuffling, initialization of model weights, sampling. Fix the random seeds and record library versions, so that a result can be reproduced and a change can be attributed to its cause.

**Use automated formatting and linting.** A formatter removes all debates about style. A linter finds bugs and bad patterns. This program uses **Ruff**, which does both very quickly.

A few code smells are typical of AI code and worth recognizing:

| Smell | Why it hurts | Better practice |
|---|---|---|
| Logic that only exists in a notebook | Cannot be tested, reused or deployed | Move it into the package; import it in the notebook |
| Magic numbers (`0.7`, `512`, `"gpt-x"`) | Hidden decisions, hard to change | Named configuration values |
| Global mutable state | Results depend on execution order | Pass data explicitly |
| Copy-pasted preprocessing | Training and production diverge | One shared function used everywhere |
| Silently swallowed errors | Missing data without any trace | Specific handling, logging, counts |

## 2.9 Notebooks: Powerful and Dangerous

**Jupyter notebooks** are documents that mix code, its output, charts and text. A notebook is connected to a **kernel**, a running Python process that executes cells and keeps their results in memory. Notebooks are wonderful for exploration: you load data once, then try ideas quickly, see charts immediately and document what you found.

Their strength is also their danger. Because the kernel keeps state between cells, cells can be executed in any order, edited after execution and deleted while their variables live on. The result you see may depend on a cell that no longer exists or that ran before you changed it. This **hidden state** makes notebook results hard to reproduce. Notebooks are also stored as JSON files that include outputs, which produces unreadable diffs in version control, and outputs can accidentally contain secrets or personal data.

Professional teams use notebooks within clear limits:

- **Use notebooks to explore, communicate and prototype; use modules for anything reused or deployed.** When a function becomes useful, move it into the package and import it in the notebook.
- **Restart the kernel and run all cells** before trusting a result or sharing a notebook. If it fails, the notebook was relying on hidden state.
- **Strip outputs before committing**, with a tool such as `nbstripout`, unless the outputs are the point of the notebook.
- **Reload edited modules automatically** with the `autoreload` extension, so that changes to your package are visible in the notebook without restarting.
- **Keep secrets out**: load them from the environment, never type them into cells.

| Use a notebook for | Use a module or script for |
|---|---|
| Exploring a new dataset | Data pipelines that run regularly |
| Trying prompts and comparing outputs | Prompt templates used by the application |
| Visualizing evaluation results | The evaluation runner itself |
| Explaining an analysis to others | Anything that needs tests or runs in production |

## Key Takeaways

- Python dominates AI because it is an excellent glue language over fast native code; performance comes from handing large chunks of work to libraries, not from Python loops.
- The GIL prevents threads from speeding up pure-Python computation; AI applications are I/O-bound, which is why asyncio and concurrent requests are central to LLM backends.
- Use one virtual environment per project, declare dependencies in `pyproject.toml`, commit a lockfile and pin the Python version; uv does all of this quickly.
- Use a src layout, keep configuration in the environment, and keep production logic in importable, tested modules.
- Type hints and static analysis catch boundary errors early; protocols make it easy to swap real and fake implementations.
- Validate data once at system boundaries; Pydantic validates, converts, serializes and generates the JSON Schema used for LLM structured outputs and tools.
- Generators, context managers, decorators and async/await appear in every AI codebase; know what each one does.
- Clean AI code separates I/O from logic, makes configuration explicit, handles errors deliberately, logs, tests deterministic parts and fixes random seeds.
- Notebooks are for exploration and communication; restart and run all before trusting results, and move reusable code into modules.
