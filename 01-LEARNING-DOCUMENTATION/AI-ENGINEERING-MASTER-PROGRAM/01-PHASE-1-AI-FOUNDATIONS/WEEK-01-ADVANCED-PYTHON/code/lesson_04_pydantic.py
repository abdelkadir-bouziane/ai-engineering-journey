"""Runnable code of 04-pydantic-fundamentals.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_04_pydantic.py
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

Channel = Literal["email", "chat", "phone", "web_form"]
Priority = Literal["low", "medium", "high", "urgent"]


class SupportTicket(BaseModel):
    ticket_id: str = Field(pattern=r"^T-\d+$")
    created_at: datetime
    channel: Channel
    priority: Priority
    first_response_minutes: float = Field(ge=0)
    satisfaction: int | None = Field(default=None, ge=1, le=5)
    tags: list[str] = []


ticket = SupportTicket.model_validate(
    {
        "ticket_id": "T-10042",
        "created_at": "2026-01-05 09:30:00",
        "channel": "email",
        "priority": "high",
        "first_response_minutes": "12.5",
        "satisfaction": "4",
    }
)
print(ticket)
print(type(ticket.created_at).__name__, type(ticket.first_response_minutes).__name__)

bad = {
    "ticket_id": "10042",
    "created_at": "yesterday",
    "channel": "fax",
    "priority": "high",
    "first_response_minutes": -3,
    "satisfaction": 9,
}
try:
    SupportTicket.model_validate(bad)
except ValidationError as error:
    print(f"{error.error_count()} errors")
    for detail in error.errors():
        print(f"  {detail['loc'][0]:<24} {detail['msg']}")

from typing import Self

from pydantic import field_validator, model_validator

CHANNEL_SYNONYMS = {"e-mail": "email", "phone call": "phone", "web form": "web_form",
                    "web-form": "web_form", "webform": "web_form"}


class CleanTicket(SupportTicket):
    status: Literal["resolved", "open", "pending"]
    resolution_hours: float | None = None

    @field_validator("channel", "priority", mode="before")
    @classmethod
    def normalize_label(cls, value: object) -> object:
        if isinstance(value, str):
            text = value.strip().lower()
            return CHANNEL_SYNONYMS.get(text, text)
        return value

    @model_validator(mode="after")
    def check_status_consistency(self) -> Self:
        if self.status == "resolved" and self.resolution_hours is None:
            raise ValueError("a resolved ticket needs resolution_hours")
        if self.status != "resolved" and self.satisfaction is not None:
            raise ValueError("only resolved tickets can have a satisfaction score")
        return self


ok = CleanTicket.model_validate(
    {"ticket_id": "T-1", "created_at": "2026-01-05T09:30", "channel": " E-mail ",
     "priority": "URGENT", "first_response_minutes": 5, "status": "resolved",
     "resolution_hours": 2.5}
)
print(ok.channel, ok.priority)

try:
    CleanTicket.model_validate(
        {"ticket_id": "T-2", "created_at": "2026-01-05T09:30", "channel": "chat",
         "priority": "low", "first_response_minutes": 5, "status": "open", "satisfaction": 5}
    )
except ValidationError as error:
    print(error.errors()[0]["msg"])

import json

from pydantic import ConfigDict, computed_field
from pydantic.alias_generators import to_camel


class TicketSummary(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True,
                              validate_by_alias=True, serialize_by_alias=True)

    ticket_id: str
    first_response_minutes: float
    satisfaction: int | None = None

    @computed_field
    @property
    def is_slow(self) -> bool:
        return self.first_response_minutes > 60


from_api = TicketSummary.model_validate({"ticketId": "T-7", "firstResponseMinutes": 95})
from_code = TicketSummary(ticket_id="T-8", first_response_minutes=10, satisfaction=5)

print(from_api.model_dump())
print(from_code.model_dump(exclude={"satisfaction"}))
print(from_code.model_dump_json())
print(json.dumps(ticket.model_dump(mode="json", include={"ticket_id", "created_at"})))

class TicketTriage(BaseModel):
    """Triage decision for a support ticket."""

    category: Literal["billing", "technical", "account", "shipping", "other"]
    priority: Priority
    summary: str = Field(max_length=120, description="One-sentence summary for the agent")
    needs_human: bool = Field(description="True if an agent must review before replying")


schema = TicketTriage.model_json_schema()
print(json.dumps(schema, indent=2))

good_reply = '{"category": "billing", "priority": "high", "summary": "Customer charged twice.", "needs_human": false}'
bad_reply = '{"category": "payments", "priority": "urgent!!", "summary": "Charged twice"}'

triage = TicketTriage.model_validate_json(good_reply)
print("valid:", triage.category, triage.priority, triage.needs_human)

try:
    TicketTriage.model_validate_json(bad_reply)
except ValidationError as error:
    problems = [f"{d['loc'][0]}: {d['type']}" for d in error.errors()]
    print("invalid model output ->", problems)

class StrictScore(BaseModel):
    model_config = ConfigDict(strict=True)
    ticket_id: str
    satisfaction: int


print(StrictScore(ticket_id="T-1", satisfaction=4))
try:
    StrictScore.model_validate({"ticket_id": "T-1", "satisfaction": "4"})
except ValidationError as error:
    print(error.errors()[0]["msg"])

import os

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TICKETS_", env_file=".env", extra="ignore")

    model_name: str = "small-model"
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_concurrent_requests: int = 4
    openai_api_key: SecretStr | None = None


os.environ.update({"TICKETS_TEMPERATURE": "0.3", "TICKETS_OPENAI_API_KEY": "sk-test-123"})
settings = AppSettings()
print(settings)
print("real key only when needed:", settings.openai_api_key.get_secret_value()[:6] + "...")

os.environ["TICKETS_TEMPERATURE"] = "hot"
try:
    AppSettings()
except ValidationError as error:
    print("startup failed:", error.errors()[0]["loc"], error.errors()[0]["type"])
finally:
    for key in ("TICKETS_TEMPERATURE", "TICKETS_OPENAI_API_KEY"):
        os.environ.pop(key)

import csv
from collections import Counter
from pathlib import Path

HEADER_MAP = {"Ticket ID": "ticket_id", "Created At": "created_at", "Channel ": "channel",
              "Priority": "priority", "First Response (min)": "first_response_minutes",
              "Satisfaction (1-5)": "satisfaction", "Status": "status",
              "Resolution (hours)": "resolution_hours"}


def empty_to_none(row: dict[str, str]) -> dict[str, str | None]:
    return {HEADER_MAP[k]: (v.strip() or None) for k, v in row.items() if k in HEADER_MAP}


valid: list[CleanTicket] = []
problems: Counter[str] = Counter()
with Path("data/support_tickets_raw.csv").open(newline="", encoding="utf-8") as file:
    for row in csv.DictReader(file):
        try:
            valid.append(CleanTicket.model_validate(empty_to_none(row)))
        except ValidationError as error:
            for detail in error.errors():
                field_name = detail["loc"][0] if detail["loc"] else "model"
                problems[f"{field_name}: {detail['type']}"] += 1

print(f"valid rows: {len(valid)}")
for problem, count in problems.most_common():
    print(f"  {count:>4}  {problem}")
