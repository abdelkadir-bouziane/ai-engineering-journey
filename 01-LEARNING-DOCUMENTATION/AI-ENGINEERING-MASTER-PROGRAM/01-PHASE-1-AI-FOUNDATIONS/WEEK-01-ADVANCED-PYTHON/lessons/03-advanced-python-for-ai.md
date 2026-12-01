# Lesson 1.3: Advanced Python Features for AI Code

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 75 minutes |
| **Prerequisites** | Lesson 1.1; comfortable with Python functions and classes |
| **Theory** | Ebook Chapter 2, sections 2.2, 2.5 and 2.7 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch02-python-for-professional-ai-development.md#27-language-features-you-will-meet-everywhere)) |
| **Code** | [`../code/lesson_03_advanced_python.py`](../code/lesson_03_advanced_python.py) (all steps in one runnable file) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Use `TypedDict`, `Literal`, `Protocol` and generic functions to make interfaces explicit and swappable.
2. Write immutable, self-validating dataclasses.
3. Build lazy data pipelines with generators and process data in batches.
4. Write context managers and decorators, including a retry decorator with exponential backoff.
5. Run many I/O-bound tasks concurrently with asyncio, with a concurrency limit and a timeout.
6. Handle heterogeneous data with structural pattern matching, and design clear exception hierarchies.

## Concept Recap

AI code is mostly glue: it moves data between files, models, APIs and databases. The language features in this lesson are the ones that make glue code safe and efficient. **Protocols** describe what an object can do, so a real LLM client and a fake one used in tests are interchangeable. **Generators** produce values lazily, which is how large files and token streams are processed. **Context managers** guarantee clean-up. **Decorators** add behavior such as retries and caching around functions. **Asyncio** lets one thread wait for many network calls at once, which is essential when every model call takes seconds. Chapter 2 explains why: LLM applications are I/O-bound, and the GIL makes threads useless for pure-Python computation but fine for waiting.

| Term | Definition |
|---|---|
| **Protocol** | A type defined by the methods an object has, not by its class (structural typing) |
| **Generator** | A function that yields values one at a time and pauses in between |
| **Context manager** | An object used with `with` that sets up and always cleans up |
| **Decorator** | A function that takes a function and returns a wrapped version of it |
| **Coroutine** | An `async def` function; it pauses at each `await` |
| **Exponential backoff** | Waiting longer after each failed attempt (for example 1 s, 2 s, 4 s) before retrying |

## Setup

Use the week's environment (see [code/README.md](../code/README.md)):

```bash
cd "<your copy of>/WEEK-01-ADVANCED-PYTHON/code"
uv sync
uv run python lesson_03_advanced_python.py   # runs every step of this lesson
```

Each step below is a part of that file. Type the steps into your own file (for example `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/lessons/lesson_03.py`) as you go, and run it after each step.

## Step 1: Types That Document Intent

```python
from typing import Literal, Protocol, TypedDict

Role = Literal["system", "user", "assistant"]


class Message(TypedDict):
    role: Role
    content: str


class LLMClient(Protocol):
    """Anything with this method can be used as an LLM client."""

    def complete(self, messages: list[Message]) -> str: ...


class EchoClient:
    """A fake client for tests: repeats the last user message."""

    def complete(self, messages: list[Message]) -> str:
        return f"echo: {messages[-1]['content']}"


class KeywordClassifier:
    """Another 'client': a rule-based baseline that needs no API at all."""

    def complete(self, messages: list[Message]) -> str:
        text = messages[-1]["content"].lower()
        return "billing" if "refund" in text or "invoice" in text else "other"


def classify_ticket(client: LLMClient, subject: str) -> str:
    messages: list[Message] = [
        {"role": "system", "content": "Classify the ticket. Answer with one word."},
        {"role": "user", "content": subject},
    ]
    return client.complete(messages)


def first[T](items: list[T]) -> T:
    """Generic function (Python 3.12 syntax): returns the same type it receives."""
    if not items:
        raise ValueError("empty list")
    return items[0]


for client in (EchoClient(), KeywordClassifier()):
    print(type(client).__name__, "->", classify_ticket(client, "Refund for double charge"))
print(first(["chat", "email"]), first([3.5, 1.0]))
```

**Expected output**

```text
EchoClient -> echo: Refund for double charge
KeywordClassifier -> billing
chat 3.5
```

**How it works**

- `Literal["system", "user", "assistant"]` restricts the allowed values. A type checker reports `{"role": "admin", ...}` as an error. LLM APIs use exactly this message structure.
- `TypedDict` types a plain dictionary. It is ideal for JSON-like data that you exchange with APIs, where you do not want a class.
- `LLMClient` is a `Protocol`. Neither `EchoClient` nor `KeywordClassifier` inherits from it, yet both satisfy it because they have a `complete` method with the right signature. `classify_ticket` works with any of them. In Week 5 you will add real OpenAI and Anthropic clients behind the same protocol, and your tests will keep using the fake one.
- The rule-based `KeywordClassifier` is a reminder from Chapter 1: always compare your AI solution with a simple baseline.
- `first[T]` declares a type variable `T`: if you pass a `list[str]`, the type checker knows the result is a `str`.

## Step 2: Immutable, Self-Validating Dataclasses

```python
from dataclasses import FrozenInstanceError, dataclass, field, replace


@dataclass(frozen=True, slots=True)
class PromptConfig:
    model: str
    temperature: float = 0.0
    max_tokens: int = 512
    stop: tuple[str, ...] = ()
    tags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError(f"temperature must be in [0, 2], got {self.temperature}")
        if self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive")


base = PromptConfig(model="small-model")
creative = replace(base, temperature=0.9, tags=["brainstorm"])
print(base)
print(creative)

try:
    base.temperature = 1.5  # type: ignore[misc]
except FrozenInstanceError as error:
    print("cannot modify:", error)

try:
    PromptConfig(model="small-model", temperature=3.0)
except ValueError as error:
    print("rejected:", error)
```

**Expected output**

```text
PromptConfig(model='small-model', temperature=0.0, max_tokens=512, stop=(), tags=[])
PromptConfig(model='small-model', temperature=0.9, max_tokens=512, stop=(), tags=['brainstorm'])
cannot modify: cannot assign to field 'temperature'
rejected: temperature must be in [0, 2], got 3.0
```

**How it works**

- `frozen=True` prevents modification after creation. A configuration object that cannot change is safe to share between functions and threads.
- `replace` creates a modified copy, which is how you change a frozen object.
- `field(default_factory=list)` is required for mutable defaults. Writing `tags: list[str] = []` would share one list between all instances, a classic Python bug, and dataclasses refuse it.
- `__post_init__` runs after the generated constructor, which makes it the right place for validation. Lesson 1.4 shows how Pydantic does this declaratively.

## Step 3: Lazy Pipelines with Generators

```python
import csv
import sys
from collections.abc import Iterable, Iterator
from itertools import batched, islice
from pathlib import Path


def read_rows(path: Path) -> Iterator[dict[str, str]]:
    """Yield CSV rows one at a time: the file is never fully loaded in memory."""
    with path.open(newline="", encoding="utf-8") as file:
        yield from csv.DictReader(file)


def urgent_only(rows: Iterable[dict[str, str]]) -> Iterator[dict[str, str]]:
    return (row for row in rows if row["priority"] == "urgent")


def subjects(rows: Iterable[dict[str, str]]) -> Iterator[str]:
    for row in rows:
        yield row["subject"].strip()


pipeline = subjects(urgent_only(read_rows(Path("data/support_tickets.csv"))))
print("nothing has been read yet:", type(pipeline).__name__)
for batch in islice(batched(pipeline, 4), 2):  # the first two batches of 4 subjects
    print(batch)

numbers_list = [n * n for n in range(1_000_000)]
numbers_gen = (n * n for n in range(1_000_000))
print(f"list: {sys.getsizeof(numbers_list):,} bytes, generator: {sys.getsizeof(numbers_gen)} bytes")
```

**Expected output**

```text
nothing has been read yet: generator
('Wrong item received', 'Change delivery address', 'Cannot update credit card', 'App crashes on startup')
('App crashes on startup', 'Export to CSV fails', 'Export to CSV fails', 'Export to CSV fails')
list: 8,448,728 bytes, generator: 200 bytes
```

**How it works**

- Each function in the pipeline is a generator. Creating `pipeline` reads **nothing**: work happens only when values are requested, one row at a time. This is called **lazy evaluation**.
- `yield from` delegates to another iterator. Because the `with` block lives inside the generator, the file stays open while rows are consumed and is closed when the generator finishes.
- `itertools.batched` (Python 3.12+) groups items into tuples of a fixed size. You will use batching constantly: embedding APIs and models process inputs in batches.
- The list of a million squares takes megabytes; the generator takes a couple of hundred bytes regardless of length, because it stores only its current state.
- A generator can be consumed **only once**. Iterating over `pipeline` again yields nothing.

## Step 4: Context Managers

```python
import os
import time
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from typing import Self


@contextmanager
def timer(label: str, results: dict[str, float]) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        results[label] = time.perf_counter() - start


class TemporaryEnv:
    """Set environment variables inside a `with` block, then restore them."""

    def __init__(self, **values: str) -> None:
        self.values = values
        self.saved: dict[str, str | None] = {}

    def __enter__(self) -> Self:
        for key, value in self.values.items():
            self.saved[key] = os.environ.get(key)
            os.environ[key] = value
        return self

    def __exit__(self, *exc_info: object) -> None:
        for key, old in self.saved.items():
            if old is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = old


durations: dict[str, float] = {}
with timer("sleep", durations):
    time.sleep(0.2)
print(f"sleep took {durations['sleep']:.1f}s")

with TemporaryEnv(MODEL_NAME="test-model"):
    print("inside:", os.environ["MODEL_NAME"])
print("after:", os.environ.get("MODEL_NAME"))

with suppress(FileNotFoundError):
    Path("does-not-exist.txt").unlink()
print("missing file ignored on purpose")
```

**Expected output**

```text
sleep took 0.2s
inside: test-model
after: None
missing file ignored on purpose
```

**How it works**

- The `@contextmanager` decorator turns a generator into a context manager: code before `yield` is the setup, code after it (in `finally`) is the clean-up, which runs even if the block raises an exception.
- A class-based context manager implements `__enter__` and `__exit__`. `TemporaryEnv` is a useful testing tool: it lets a test run with specific configuration and guarantees that the real environment is restored.
- `contextlib.suppress` ignores one specific exception, explicitly. It is the honest version of `try: ... except: pass`, limited to the exception you name.

## Step 5: Decorators for Retries, Timing and Caching

```python
import functools
import random
from collections.abc import Callable
from typing import Any


class TransientAPIError(Exception):
    """An error worth retrying, such as a rate limit or a timeout."""


def retry(attempts: int = 3, base_delay: float = 0.01) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except TransientAPIError as error:
                    if attempt == attempts:
                        raise
                    delay = base_delay * 2 ** (attempt - 1) * (1 + random.random() * 0.1)
                    print(f"  attempt {attempt} failed ({error}); retrying in {delay:.3f}s")
                    time.sleep(delay)
            raise AssertionError("unreachable")

        return wrapper

    return decorator


calls = {"count": 0}


@retry(attempts=3)
def flaky_model_call(prompt: str) -> str:
    """Fails twice, then succeeds: simulates a temporarily overloaded API."""
    calls["count"] += 1
    if calls["count"] < 3:
        raise TransientAPIError("503 overloaded")
    return f"answer to {prompt!r}"


random.seed(0)
print(flaky_model_call("hello"))
print("function name kept by functools.wraps:", flaky_model_call.__name__)


@functools.cache
def expensive_embedding(text: str) -> tuple[float, ...]:
    calls["count"] += 1
    return tuple(float(ord(c)) for c in text[:3])


calls["count"] = 0
for text in ["refund", "refund", "login", "refund"]:
    expensive_embedding(text)
print("computed", calls["count"], "times for 4 requests;", expensive_embedding.cache_info())
```

**Expected output**

```text
  attempt 1 failed (503 overloaded); retrying in 0.011s
  attempt 2 failed (503 overloaded); retrying in 0.022s
answer to 'hello'
function name kept by functools.wraps: flaky_model_call
computed 2 times for 4 requests; CacheInfo(hits=2, misses=2, maxsize=None, currsize=2)
```

**How it works**

- `retry` is a **decorator factory**: `retry(attempts=3)` returns the actual decorator, which wraps the function. Three levels of functions look intimidating, but each level does one thing: configure, receive the function, wrap the call.
- The delay doubles after each failure (**exponential backoff**) with a little randomness (**jitter**), so that many clients that failed at the same time do not retry at exactly the same moment. LLM SDKs implement this for rate-limit errors; Week 5 configures it.
- Only `TransientAPIError` is retried. Retrying a permanent error (an invalid API key, a malformed request) wastes time and money.
- `functools.wraps` copies the name and docstring of the original function onto the wrapper, which keeps logs, tracebacks and documentation readable.
- `functools.cache` memoizes results: identical inputs are computed once. Caching identical model calls is a real cost optimization (Week 16), but only for deterministic results.

## Step 6: Concurrency with asyncio

```python
import asyncio


async def fake_llm_call(prompt: str, latency: float = 0.2) -> str:
    await asyncio.sleep(latency)  # stands for waiting on the network
    return f"label for {prompt}"


async def sequential(prompts: list[str]) -> list[str]:
    return [await fake_llm_call(p) for p in prompts]


async def concurrent(prompts: list[str]) -> list[str]:
    return await asyncio.gather(*(fake_llm_call(p) for p in prompts))


async def limited(prompts: list[str], max_in_flight: int) -> list[str]:
    semaphore = asyncio.Semaphore(max_in_flight)

    async def guarded(prompt: str) -> str:
        async with semaphore:
            return await fake_llm_call(prompt)

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(guarded(p)) for p in prompts]
    return [task.result() for task in tasks]


async def with_timeout() -> str:
    try:
        async with asyncio.timeout(0.1):
            return await fake_llm_call("slow request", latency=1.0)
    except TimeoutError:
        return "timed out after 0.1s: fall back to a default answer"


async def main() -> None:
    prompts = [f"ticket {i}" for i in range(5)]
    for name, run in [
        ("sequential", sequential(prompts)),
        ("gather", concurrent(prompts)),
        ("semaphore(2)", limited(prompts, 2)),
    ]:
        start = time.perf_counter()
        results = await run
        print(f"{name:<13} {len(results)} results in {time.perf_counter() - start:.1f}s")
    print(await with_timeout())


asyncio.run(main())
```

**Expected output**

```text
sequential    5 results in 1.0s
gather        5 results in 0.2s
semaphore(2)  5 results in 0.6s
timed out after 0.1s: fall back to a default answer
```

**How it works**

- `await` pauses the coroutine and gives control back to the event loop, which runs other coroutines meanwhile. Five calls of 0.2 seconds take 1 second sequentially and about 0.2 seconds with `asyncio.gather`.
- Real APIs have **rate limits**. A semaphore caps the number of requests in flight: with 2 slots, five requests run in three waves, about 0.6 seconds. In production you tune this number to the provider's limits.
- `asyncio.TaskGroup` (Python 3.11+) runs tasks concurrently and, if one fails, cancels the others and raises the error. It is the safer modern alternative to `gather` for related tasks.
- `asyncio.timeout` cancels an operation that takes too long. Every network call in production needs a timeout; a request that hangs forever is worse than one that fails.
- `asyncio.run(main())` starts the event loop. Call it once, at the top of a program. Inside a FastAPI application, the framework already runs the loop for you.

## Step 7: Pattern Matching on Heterogeneous Responses

LLM APIs return different shapes: plain text, a request to call a tool, or an error. Structural pattern matching handles them clearly:

```python
def handle(response: dict[str, Any]) -> str:
    match response:
        case {"type": "text", "content": str(content)}:
            return f"show to user: {content}"
        case {"type": "tool_call", "name": str(name), "arguments": {"ticket_id": str(tid)}}:
            return f"call tool {name} for ticket {tid}"
        case {"type": "error", "code": 429 | 503 as code}:
            return f"transient error {code}: retry later"
        case {"type": "error", "code": int(code)}:
            return f"permanent error {code}: report it"
        case _:
            return "unknown response: log it and fail safely"


for response in [
    {"type": "text", "content": "Your refund was issued."},
    {"type": "tool_call", "name": "get_ticket", "arguments": {"ticket_id": "T-10042"}},
    {"type": "error", "code": 429},
    {"type": "error", "code": 401},
    {"type": "something_new"},
]:
    print(handle(response))
```

**Expected output**

```text
show to user: Your refund was issued.
call tool get_ticket for ticket T-10042
transient error 429: retry later
permanent error 401: report it
unknown response: log it and fail safely
```

**How it works**

- Each `case` checks the **structure** of the dictionary and extracts values at the same time (`str(content)` matches a string and binds it to `content`).
- `429 | 503 as code` matches either value and binds it.
- The final `case _` handles anything unexpected. Model outputs and external APIs evolve; always have a safe default branch.

## Step 8: Exceptions That Explain Themselves

```python
class TicketError(Exception):
    """Base class for all errors of the ticket pipeline."""


class InvalidTicketError(TicketError):
    def __init__(self, ticket_id: str, reason: str) -> None:
        super().__init__(f"ticket {ticket_id}: {reason}")
        self.ticket_id = ticket_id


def parse_score(ticket_id: str, raw: str) -> int:
    try:
        score = int(raw)
    except ValueError as error:
        raise InvalidTicketError(ticket_id, f"score {raw!r} is not a number") from error
    if not 1 <= score <= 5:
        raise InvalidTicketError(ticket_id, f"score {score} outside 1-5")
    return score


for raw in ["4", "not rated", "9"]:
    try:
        print("parsed", parse_score("T-1", raw))
    except TicketError as error:
        error.add_note("hint: clean the satisfaction column first (Lesson 1.7)")
        print(f"{type(error).__name__}: {error} | cause: {type(error.__cause__).__name__}")
        print("  notes:", error.__notes__)
```

**Expected output**

```text
parsed 4
InvalidTicketError: ticket T-1: score 'not rated' is not a number | cause: ValueError
  notes: ['hint: clean the satisfaction column first (Lesson 1.7)']
InvalidTicketError: ticket T-1: score 9 outside 1-5 | cause: NoneType
  notes: ['hint: clean the satisfaction column first (Lesson 1.7)']
```

**How it works**

- A **base exception** for your package (`TicketError`) lets callers catch all your errors with one `except`, without catching unrelated bugs.
- Specific subclasses carry structured data (`ticket_id`), useful for logging and reporting.
- `raise ... from error` keeps the original exception as `__cause__`, so tracebacks show both what failed and why.
- `add_note` (Python 3.11+) attaches extra context to an exception as it travels up the stack; notes are printed in tracebacks.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Mutable default argument (`def f(items=[])`) | Values leak between calls | Use `None` and create the list inside, or `field(default_factory=list)` |
| Iterating over a generator twice | The second loop does nothing | Recreate the generator, or materialize it with `list()` if it fits in memory |
| Forgetting `functools.wraps` | Logs and tracebacks show `wrapper` everywhere | Always decorate the inner function with `@functools.wraps(func)` |
| Retrying every exception | Wasted calls and money on permanent errors | Retry only transient errors, with backoff and a maximum |
| Calling blocking code in a coroutine (`time.sleep`, `requests.get`) | The whole event loop freezes; no concurrency | Use async libraries (`asyncio.sleep`, `httpx.AsyncClient`) or run blocking code in a thread |
| Unlimited `gather` over thousands of API calls | Rate-limit errors, banned keys | Limit concurrency with a semaphore |
| `functools.cache` on functions with random or time-dependent results | Stale or wrong results | Cache only deterministic functions |

## Best Practices

- Program against protocols for external services (LLMs, databases, APIs), so that fakes can replace them in tests.
- Make configuration and value objects immutable.
- Prefer generators for large or streaming data; batch for model calls.
- Every network call: timeout, limited retries for transient errors, and a concurrency limit.
- Define one base exception per package, and chain exceptions with `from`.

## Real-World Use Cases

- **Provider abstraction:** a `Protocol` for LLM clients lets a product switch between OpenAI, Anthropic and a local model through configuration (Week 5 and Week 16).
- **Batch embedding:** a generator reads documents, `batched` groups them by 100, and an async function embeds batches concurrently under a semaphore (Week 6).
- **Resilient agents:** tool calls in agents (Weeks 9-10) are wrapped in retry and timeout logic, and responses are dispatched with pattern matching.

## Knowledge Check

1. **KC 1.3.1** Why can `EchoClient` be passed to `classify_ticket` without inheriting from `LLMClient`? What does this make easy?
2. **KC 1.3.2** What is printed if you loop over `pipeline` a second time in Step 3, and why?
3. **KC 1.3.3** Why does the retry decorator add jitter to the delay?
4. **KC 1.3.4** Five async calls of 0.2 seconds with a semaphore of 2 take about 0.6 seconds. Explain the number.
5. **KC 1.3.5** Why is `time.sleep(1)` inside an `async def` function a bug, even though it "works"?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [typing: Protocols and structural subtyping](https://typing.python.org/en/latest/spec/protocol.html) - the specification of protocols, with examples.
- [asyncio: Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html) - TaskGroup, timeouts, gather and cancellation.
- [functools](https://docs.python.org/3/library/functools.html) - `wraps`, `cache`, `lru_cache`, `partial`.

> **Verification note:** every code block was executed on 2026-12-01 with Python 3.13.18; the outputs shown are the real outputs.
