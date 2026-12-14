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
    # TODO B1: open shared/ticket-triage.schema.json and add the other four
    # fields with the right types: priority (Priority), customer_name (str),
    # order_id (str | None) and summary (str).


class TriageError(Exception):
    """Raised when Claude's answer cannot be used (refused, cut off, or wrong shape)."""


TRIAGE_SYSTEM_PROMPT = (
    "You triage customer support emails for SupportDesk, an online electronics shop. "
    "Read the email and fill in every field. Write the summary in English."
)


def parse_triage(raw: str) -> TicketTriage:
    """B3: parse and validate. Never pass unchecked model output to the rest of the app."""
    # TODO B3:
    #   1. data = json.loads(raw) inside try/except json.JSONDecodeError; on failure raise TriageError(...).
    #   2. Check data is a dict. Lower-case data["category"] and data["priority"]
    #      (enum capitalization is not guaranteed).
    #   3. Raise TriageError if the summary is empty.
    #   4. return TicketTriage.model_validate(data, strict=True), and turn a pydantic
    #      ValidationError into a TriageError with a clear message.
    raise TriageError("TODO B3: implement parse_triage()")


def classify_ticket(email: str) -> TicketTriage:
    """B2: ask Claude for JSON that matches the shared schema."""
    # TODO B2:
    #   1. Call claude.messages.create like in A1, with system=TRIAGE_SYSTEM_PROMPT,
    #      the email as the user message, and this extra parameter:
    #        output_config={"format": {"type": "json_schema", "schema": TICKET_TRIAGE_SCHEMA}}
    #   2. log_usage("classify_ticket", message).
    #   3. If message.stop_reason is "refusal" or "max_tokens", raise a TriageError.
    #   4. return parse_triage(text_of(message)).
    raise TriageError("TODO B2: implement classify_ticket()")
