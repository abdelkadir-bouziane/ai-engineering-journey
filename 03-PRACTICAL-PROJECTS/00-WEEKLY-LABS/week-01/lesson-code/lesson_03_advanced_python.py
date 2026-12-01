"""Runnable code of 03-advanced-python-for-ai.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_03_advanced_python.py
"""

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
