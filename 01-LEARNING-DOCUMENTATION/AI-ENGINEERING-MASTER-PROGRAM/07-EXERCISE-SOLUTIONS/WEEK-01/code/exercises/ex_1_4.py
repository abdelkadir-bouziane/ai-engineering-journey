"""Solutions to Exercises 1.4.1 to 1.4.3."""

from __future__ import annotations

from typing import Literal, Self

from pydantic import BaseModel, Field, ValidationError, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# Exercise 1.4.1 ---------------------------------------------------------------
class RefundRequest(BaseModel):
    ticket_id: str = Field(pattern=r"^T-\d+$")
    amount: float = Field(gt=0, le=10_000)
    currency: Literal["EUR", "USD"]
    reason: str = Field(min_length=10)
    manager_approved: bool = False

    @model_validator(mode="after")
    def large_refunds_need_approval(self) -> Self:
        if self.amount > 500 and not self.manager_approved:
            raise ValueError("refunds above 500 require manager approval")
        return self


# Exercise 1.4.2 ---------------------------------------------------------------
class TicketTriage(BaseModel):
    """Triage decision for a support ticket."""

    category: Literal["billing", "technical", "account", "shipping", "other"]
    priority: Literal["low", "medium", "high", "urgent"]
    summary: str = Field(max_length=120, description="One-sentence summary for the agent")
    needs_human: bool = Field(description="True if an agent must review before replying")
    language: str = Field(pattern=r"^[a-z]{2}$", description="ISO 639-1 code, e.g. 'en', 'fr'")
    confidence: float = Field(ge=0, le=1, description="Model confidence between 0 and 1")


def check_replies(replies: list[str]) -> list[str]:
    """Return 'valid' or the list of failing fields for each JSON reply."""
    results = []
    for reply in replies:
        try:
            TicketTriage.model_validate_json(reply)
            results.append("valid")
        except ValidationError as error:
            fields = sorted({str(d["loc"][0]) for d in error.errors() if d["loc"]})
            results.append("invalid: " + ", ".join(fields))
    return results


# Exercise 1.4.3 ---------------------------------------------------------------
class LLMSettings(BaseModel):
    model: str = "small-model"
    temperature: float = Field(default=0.0, ge=0, le=2)


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_nested_delimiter="__")

    environment: Literal["dev", "staging", "prod"] = "dev"
    llm: LLMSettings = LLMSettings()
