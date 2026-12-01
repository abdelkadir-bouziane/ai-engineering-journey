# Lesson 1.4: Pydantic Fundamentals

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lessons 1.2 and 1.3 |
| **Theory** | Ebook Chapter 2, section 2.6 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch02-python-for-professional-ai-development.md#26-data-validation-with-dataclasses-and-pydantic)) |
| **Code** | [`../code/lesson_04_pydantic.py`](../code/lesson_04_pydantic.py) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Define Pydantic models with types and constraints, and read validation errors.
2. Normalize and cross-check data with field validators and model validators.
3. Serialize models to dictionaries and JSON, with aliases for external APIs.
4. Generate JSON Schema from a model and validate JSON produced by a language model.
5. Load typed, validated configuration and secrets with pydantic-settings.
6. Use a Pydantic model as a validation gate for messy data.

## Concept Recap

Data that crosses a boundary (HTTP requests, files, configuration, and model outputs) cannot be trusted. **Pydantic** turns type hints into runtime validation: you declare what valid data looks like, and Pydantic converts compatible values, rejects invalid ones with precise error messages, and gives you a typed object. It can also produce the **JSON Schema** of a model, which is exactly what LLM providers accept to constrain a model's output and to describe tools (Chapter 15). This makes Pydantic one of the most important libraries for AI engineers: the same class describes the expected output to the model, validates what the model actually returned, and documents the data for the rest of the system.

| Term | Definition |
|---|---|
| **Model** (Pydantic) | A class inheriting from `BaseModel` whose fields are validated on creation |
| **Lax mode** | Default mode: compatible values are converted (`"42"` becomes `42`) |
| **Strict mode** | No conversion: values must already have the right type |
| **Validator** | A method that checks or transforms a field (`field_validator`) or the whole model (`model_validator`) |
| **Serialization** | Converting a model to a dict or JSON (`model_dump`, `model_dump_json`) |
| **JSON Schema** | A standard description of the structure of JSON data |

## Setup

Pydantic and pydantic-settings are already in the week's environment (`code/pyproject.toml`). In your own project: `uv add pydantic pydantic-settings`.

## Step 1: A First Model

```python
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
```

**Expected output**

```text
ticket_id='T-10042' created_at=datetime.datetime(2026, 1, 5, 9, 30) channel='email' priority='high' first_response_minutes=12.5 satisfaction=4 tags=[]
datetime float
```

**How it works**

- Each field is a type hint, optionally with `Field(...)` constraints: a regular expression `pattern`, bounds such as `ge` (greater or equal) and `le` (less or equal).
- `model_validate` takes a dictionary, typically parsed from JSON or a CSV row. In lax mode, Pydantic converted the string date to a `datetime`, `"12.5"` to a float and `"4"` to an integer.
- Unlike in plain Python, `tags: list[str] = []` is safe in Pydantic: each instance gets its own copy of the default.

## Step 2: Reading Validation Errors

```python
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
```

**Expected output**

```text
5 errors
  ticket_id                String should match pattern '^T-\d+$'
  created_at               Input should be a valid datetime or date, input is too short
  channel                  Input should be 'email', 'chat', 'phone' or 'web_form'
  first_response_minutes   Input should be greater than or equal to 0
  satisfaction             Input should be less than or equal to 5
```

**How it works**

- Pydantic does not stop at the first problem: it reports **every** invalid field, with its location (`loc`) and a readable message. This is exactly what an API should return to its client, and FastAPI does it automatically.
- `error.errors()` returns structured dictionaries (with a machine-readable `type` too), so you can count, log or translate errors.

## Step 3: Normalizing with Validators

Real data spells the same value in many ways. A **before** validator runs before type validation and can clean the raw input. A **model** validator runs after all fields are valid and checks rules that involve several fields.

```python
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
```

**Expected output**

```text
email urgent
Value error, only resolved tickets can have a satisfaction score
```

**How it works**

- `CleanTicket` **inherits** all fields and constraints of `SupportTicket` and adds two fields.
- `@field_validator(..., mode="before")` receives the raw value, so it can fix `" E-mail "` before Pydantic checks it against the `Literal`. It must be a `@classmethod`.
- `@model_validator(mode="after")` receives the fully validated instance, so it can compare fields safely. Raising `ValueError` inside a validator produces a normal `ValidationError` with the message prefixed by `Value error,`.
- Keep validators small and deterministic. They run on every object creation.

## Step 4: Serialization and Aliases for External APIs

External APIs often use camelCase names (`ticketId`), while Python code uses snake_case. Aliases map between the two:

```python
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
```

**Expected output**

```text
{'ticketId': 'T-7', 'firstResponseMinutes': 95.0, 'satisfaction': None, 'isSlow': True}
{'ticketId': 'T-8', 'firstResponseMinutes': 10.0, 'isSlow': False}
{"ticketId":"T-8","firstResponseMinutes":10.0,"satisfaction":5,"isSlow":false}
{"ticket_id": "T-10042", "created_at": "2026-01-05T09:30:00"}
```

**How it works**

- `alias_generator=to_camel` gives every field a camelCase alias. `validate_by_alias` accepts `ticketId` in input, `validate_by_name` also accepts `ticket_id` (convenient in Python code), and `serialize_by_alias` writes aliases on output.
- `@computed_field` adds a derived value to the serialized output, computed from other fields.
- `model_dump()` returns a dictionary of Python objects; `model_dump(mode="json")` returns only JSON-compatible values (the `datetime` became a string); `model_dump_json()` returns a JSON string directly, faster than `json.dumps(model.model_dump())`.
- `include` and `exclude` select fields, for example to avoid returning internal fields from an API.

> **Note:** older code uses `populate_by_name=True` instead of `validate_by_name=True`. Pydantic 2.11 introduced the `validate_by_name`, `validate_by_alias` and `serialize_by_alias` settings, which are clearer. Both still work in current versions.

## Step 5: JSON Schema and Validating Model Output

This step previews Week 5. You will ask a language model to triage a ticket and to answer in a precise JSON format. The format is described by a Pydantic model:

```python
class TicketTriage(BaseModel):
    """Triage decision for a support ticket."""

    category: Literal["billing", "technical", "account", "shipping", "other"]
    priority: Priority
    summary: str = Field(max_length=120, description="One-sentence summary for the agent")
    needs_human: bool = Field(description="True if an agent must review before replying")


schema = TicketTriage.model_json_schema()
print(json.dumps(schema, indent=2))
```

**Expected output**

```text
{
  "description": "Triage decision for a support ticket.",
  "properties": {
    "category": {
      "enum": [
        "billing",
        "technical",
        "account",
        "shipping",
        "other"
      ],
      "title": "Category",
      "type": "string"
    },
    "priority": {
      "enum": [
        "low",
        "medium",
        "high",
        "urgent"
      ],
      "title": "Priority",
      "type": "string"
    },
    "summary": {
      "description": "One-sentence summary for the agent",
      "maxLength": 120,
      "title": "Summary",
      "type": "string"
    },
    "needs_human": {
      "description": "True if an agent must review before replying",
      "title": "Needs Human",
      "type": "boolean"
    }
  },
  "required": [
    "category",
    "priority",
    "summary",
    "needs_human"
  ],
  "title": "TicketTriage",
  "type": "object"
}
```

Now validate two JSON strings, as a model might return them:

```python
good_reply = '{"category": "billing", "priority": "high", "summary": "Customer charged twice.", "needs_human": false}'
bad_reply = '{"category": "payments", "priority": "urgent!!", "summary": "Charged twice"}'

triage = TicketTriage.model_validate_json(good_reply)
print("valid:", triage.category, triage.priority, triage.needs_human)

try:
    TicketTriage.model_validate_json(bad_reply)
except ValidationError as error:
    problems = [f"{d['loc'][0]}: {d['type']}" for d in error.errors()]
    print("invalid model output ->", problems)
```

**Expected output**

```text
valid: billing high False
invalid model output -> ['category: literal_error', 'priority: literal_error', 'needs_human: missing']
```

**How it works**

- `model_json_schema()` produces a standard JSON Schema: field types, allowed values (`enum`), constraints (`maxLength`), required fields, and the descriptions you wrote. Descriptions are not decoration: the model reads them to understand what each field means.
- Providers can constrain generation to a schema (Chapter 15). Even then, **always validate** what comes back: a schema guarantees structure, not correctness, and not every model or mode enforces it.
- `model_validate_json` parses and validates in one fast step. On failure, the structured errors can be sent back to the model in a retry ("your previous answer had an invalid `priority`"), a pattern you will implement in Week 5.

## Step 6: Strict Mode

```python
class StrictScore(BaseModel):
    model_config = ConfigDict(strict=True)
    ticket_id: str
    satisfaction: int


print(StrictScore(ticket_id="T-1", satisfaction=4))
try:
    StrictScore.model_validate({"ticket_id": "T-1", "satisfaction": "4"})
except ValidationError as error:
    print(error.errors()[0]["msg"])
```

**Expected output**

```text
ticket_id='T-1' satisfaction=4
Input should be a valid integer
```

**How it works**

- In strict mode, `"4"` is rejected for an `int` field. Use it inside your own system, where a string instead of a number indicates a bug that should be visible.
- Keep lax mode at external boundaries (CSV files, forms, query strings), where numbers legitimately arrive as text. Strictness can also be set per field with `Field(strict=True)`.

## Step 7: Configuration with pydantic-settings

```python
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
```

**Expected output**

```text
model_name='small-model' temperature=0.3 max_concurrent_requests=4 openai_api_key=SecretStr('**********')
real key only when needed: sk-tes...
startup failed: ('temperature',) float_parsing
```

**How it works**

- `BaseSettings` reads each field from an environment variable (`TICKETS_TEMPERATURE` for `temperature`), then from the `.env` file, then falls back to the default. Values are validated like any Pydantic model, so invalid configuration fails at startup with a precise message.
- `SecretStr` hides the value in `print`, logs and tracebacks (`'**********'`). You must call `get_secret_value()` explicitly where the key is actually used. Leaked API keys in logs are a common incident.
- This replaces the 30 lines of hand-written `config.py` from Lesson 1.2 with a declaration.

## Step 8: A Validation Gate for Messy Data

Pydantic can also tell you exactly what is wrong with a messy file. Here, the raw export from the data folder is validated row by row:

```python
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
```

**Expected output**

```text
valid rows: 1442
   413  created_at: datetime_from_date_parsing
    75  satisfaction: int_parsing
    62  first_response_minutes: float_type
    46  priority: literal_error
    19  first_response_minutes: greater_than_equal
    14  satisfaction: less_than_equal
```

**How it works**

- Every row goes through the same model, and every problem is counted by field and type. In a few lines, you get a **data-quality report**: which columns are broken, and how often.
- Read the report from top to bottom:
  - `created_at: datetime_from_date_parsing` (413): about 20% of the export writes dates as `2026/01/05 10:12`. Pydantic accepts standard ISO 8601 dates (`2026-01-05 10:12:00`), not this format. This is a **format** problem, not missing data: a before-validator or pandas (Lesson 1.7) can parse both formats.
  - `satisfaction: int_parsing` (75): the placeholder `not rated` is not a number. `less_than_equal` (14): impossible scores of `9`.
  - `first_response_minutes: float_type` (62): empty cells, which became `None`, for a field that does not allow `None`. `greater_than_equal` (19): negative durations, a data-entry error.
  - `priority: literal_error` (46): missing priorities. Uppercase spellings such as `URGENT` were fixed by the validator, like all the channel variants: there is no `channel` line in the report.
- This approach **rejects** rows: here, more than a quarter of the data. Rejecting is right when bad data is dangerous, but expensive when most problems are fixable. Lesson 1.7 shows the complementary approach with pandas: repairing values column by column where possible, and documenting every decision.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Using a dataclass at an API boundary | Wrong types flow silently into the system | Use a Pydantic model for any external data |
| Forgetting `@classmethod` under `@field_validator` | Error at class definition | Always stack `@field_validator(...)` then `@classmethod` |
| Catching `ValidationError` and continuing without recording it | Invalid data disappears without a trace | Log or count every error (Step 8) |
| Trusting LLM output because a schema was given | Crashes or wrong values downstream | Always `model_validate_json` the reply, and handle failures |
| Printing settings that contain plain-string secrets | API keys in logs | `SecretStr` for every secret |
| Mixing up `model_dump()` and `model_dump(mode="json")` | `TypeError: Object of type datetime is not JSON serializable` | Use `mode="json"` or `model_dump_json()` for JSON output |
| Pydantic v1 syntax from old tutorials (`.dict()`, `@validator`, `class Config`) | Deprecation warnings or errors | v2 names: `model_dump`, `field_validator`, `model_config = ConfigDict(...)` |

## Best Practices

- Validate once, at the boundary, and pass typed models inside the system.
- Put constraints in the model (`Field(ge=..., pattern=...)`) rather than in scattered `if` statements.
- Write `description=` for fields that a language model will fill.
- Keep lax mode at external boundaries and strict mode inside.
- One `Settings` class per application, created once at startup, with `SecretStr` for secrets.

## Real-World Use Cases

- **FastAPI** (Week 5 onward) uses Pydantic models for every request and response body, and generates the API documentation from them.
- **Structured outputs and tool calling** (Week 5): the model's output format and the tools' parameters are Pydantic models converted to JSON Schema.
- **Agents** (Weeks 9-12): tool arguments chosen by the model are validated with Pydantic before any action runs, an essential safety layer.
- **Evaluation datasets** (Week 13): each test case is a model, so a malformed dataset fails loudly.

## Knowledge Check

1. **KC 1.4.1** What is the difference between a `mode="before"` field validator and a `mode="after"` model validator? Give a use case for each.
2. **KC 1.4.2** Why should you still validate a model's JSON output even if you provided a JSON Schema to the provider?
3. **KC 1.4.3** When would you choose strict mode, and when lax mode?
4. **KC 1.4.4** What does `SecretStr` protect against, and what does it not protect against?
5. **KC 1.4.5** Why are field descriptions important in a model used for structured LLM output?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [Pydantic documentation: Models](https://pydantic.dev/docs/validation/latest/concepts/models/) - the core concepts in depth.
- [Pydantic documentation: Validators](https://pydantic.dev/docs/validation/latest/concepts/validators/) - all validator modes.
- [pydantic-settings](https://pydantic.dev/docs/validation/latest/concepts/pydantic_settings/) - sources, priorities, nested settings.

> **Verification note:** every code block was executed on 2026-12-01 with Pydantic 2.14.4 and pydantic-settings 2.16.3; the outputs shown are the real outputs.
