"""Solutions to Exercises 1.3.1 to 1.3.3."""

from __future__ import annotations

import asyncio
import functools
import logging
import time
from collections.abc import Callable, Iterator, Sequence
from typing import ParamSpec, Protocol, TypeVar

logger = logging.getLogger(__name__)
P = ParamSpec("P")
R = TypeVar("R")
T = TypeVar("T")


# Exercise 1.3.1 ---------------------------------------------------------------
def timed(func: Callable[P, R]) -> Callable[P, R]:
    """Log how long each call takes, at DEBUG level, keeping the function's metadata."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.debug("%s took %.1f ms", func.__qualname__, elapsed_ms)

    return wrapper


# Exercise 1.3.2 ---------------------------------------------------------------
class AsyncLLMClient(Protocol):
    async def classify(self, text: str) -> str: ...


async def classify_many(
    texts: Sequence[str], client: AsyncLLMClient, max_concurrency: int = 5
) -> list[str]:
    """Classify all texts concurrently, never more than `max_concurrency` at a time.

    Results are returned in the same order as `texts`.
    """
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be at least 1")
    semaphore = asyncio.Semaphore(max_concurrency)

    async def one(text: str) -> str:
        async with semaphore:
            return await client.classify(text)

    return list(await asyncio.gather(*(one(t) for t in texts)))


class FakeAsyncClient:
    """Test double that records the maximum number of concurrent calls."""

    def __init__(self, latency: float = 0.05) -> None:
        self.latency = latency
        self.in_flight = 0
        self.max_in_flight = 0

    async def classify(self, text: str) -> str:
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            await asyncio.sleep(self.latency)
            return "billing" if "refund" in text.lower() else "other"
        finally:
            self.in_flight -= 1


# Exercise 1.3.3 ---------------------------------------------------------------
def sliding_windows(items: Sequence[T], size: int, overlap: int) -> Iterator[list[T]]:
    """Yield windows of `size` items, consecutive windows sharing `overlap` items.

    The last window always ends at the last item, so nothing is lost. This is
    exactly how fixed-size chunking with overlap works in RAG pipelines (Week 7).
    """
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and smaller than size")
    if not items:
        return
    step = size - overlap
    start = 0
    while True:
        end = min(start + size, len(items))
        yield list(items[start:end])
        if end == len(items):
            return
        start += step
