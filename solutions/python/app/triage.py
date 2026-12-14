"""EXERCISE B: structured output.

Claude must answer with JSON that matches shared/ticket-triage.schema.json.
We still parse and check it ourselves before the rest of the app trusts it.
"""
import json
from typing import Literal

from pydantic import BaseModel, ValidationError

from app import config
from app.claude_service import claude, log_usage, text_of
from app.shared import TICKET_TRIAGE_SCHEMA

Category = Literal["billing", "shipping", "refund", "technical", "account", "other"]
Priority = Literal["low", "medium", "high", "urgent"]


class TicketTriage(BaseModel):
    """B1: the typed model. One field per schema property."""

    category: Category
    priority: Priority
    customer_name: str
    order_id: str | None
    summary: str


class TriageError(Exception):
    """Raised when Claude's answer cannot be used (refused, cut off, or wrong shape)."""


TRIAGE_SYSTEM_PROMPT = (
    "You triage customer support emails for SupportDesk, an online electronics shop. "
    "Read the email and fill in every field. Write the summary in English."
)


def parse_triage(raw: str) -> TicketTriage:
    """B3: parse and validate. Never pass unchecked model output to the rest of the app."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise TriageError("Claude did not return valid JSON.") from None
    if not isinstance(data, dict):
        raise TriageError("Claude did not return a JSON object.")
    # The docs note enum values can differ in capitalization, so compare in lower case.
    for field in ("category", "priority"):
        if isinstance(data.get(field), str):
            data[field] = data[field].lower()
    if not data.get("summary"):
        raise TriageError("summary is empty.")
    try:
        return TicketTriage.model_validate(data, strict=True)
    except ValidationError as err:
        first = err.errors()[0]
        raise TriageError(f"Invalid {first['loc'][0]}: {first['msg']}") from None


def classify_ticket(email: str) -> TicketTriage:
    """B2: ask Claude for JSON that matches the shared schema."""
    message = claude.messages.create(
        model=config.MODEL,
        max_tokens=1024,
        system=TRIAGE_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": email}],
        output_config={"format": {"type": "json_schema", "schema": TICKET_TRIAGE_SCHEMA}},
    )
    log_usage("classify_ticket", message)

    # A 200 response is not always a usable answer. Check why Claude stopped.
    if message.stop_reason == "refusal":
        raise TriageError("Claude declined to process this email.")
    if message.stop_reason == "max_tokens":
        raise TriageError("The answer was cut off (max_tokens).")

    return parse_triage(text_of(message))
