"""Configuration loaded from environment variables.

Configuration lives outside the code: the same package runs on a laptop, in CI
and in production with different settings. Lesson 1.4 replaces this hand-written
loader with pydantic-settings.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR"]
_LEVELS: dict[str, LogLevel] = {
    "DEBUG": "DEBUG",
    "INFO": "INFO",
    "WARNING": "WARNING",
    "ERROR": "ERROR",
}
ENV_PREFIX = "TICKET_INSIGHTS_"


@dataclass(frozen=True, slots=True)
class Settings:
    log_level: LogLevel = "INFO"
    satisfaction_threshold: int = 4  # a score >= threshold counts as "satisfied"


def load_settings(environ: dict[str, str] | None = None) -> Settings:
    """Build Settings from environment variables, failing fast on invalid values."""
    env = os.environ if environ is None else environ
    raw_level = env.get(f"{ENV_PREFIX}LOG_LEVEL", "INFO").upper()
    level = _LEVELS.get(raw_level)
    if level is None:
        raise ValueError(f"{ENV_PREFIX}LOG_LEVEL must be one of {list(_LEVELS)}, got {raw_level!r}")
    raw_threshold = env.get(f"{ENV_PREFIX}SATISFACTION_THRESHOLD", "4")
    try:
        threshold = int(raw_threshold)
    except ValueError as error:
        raise ValueError(f"{ENV_PREFIX}SATISFACTION_THRESHOLD must be an integer") from error
    if not 1 <= threshold <= 5:
        raise ValueError(f"{ENV_PREFIX}SATISFACTION_THRESHOLD must be between 1 and 5")
    return Settings(log_level=level, satisfaction_threshold=threshold)
