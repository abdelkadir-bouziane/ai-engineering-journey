"""Domain types. Plain, immutable data: no I/O and no business logic here."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

Channel = Literal["email", "chat", "phone", "web_form"]
Priority = Literal["low", "medium", "high", "urgent"]


@dataclass(frozen=True, slots=True)
class Ticket:
    ticket_id: str
    created_at: datetime
    channel: Channel
    category: str
    priority: Priority
    first_response_minutes: float
    satisfaction: int | None  # None when the customer did not answer the survey
