"""Pure validation for triage results.

No SDK import and no config, so it can be unit-tested without an API key.
"""
import json
from typing import Literal

from pydantic import BaseModel, ValidationError

Category = Literal["billing", "shipping", "refund", "technical", "account", "other"]
Priority = Literal["low", "medium", "high", "urgent"]


class TicketTriage(BaseModel):
    category: Category
    priority: Priority
    customer_name: str
    order_id: str | None
    summary: str


class TriageError(Exception):
    """Raised when Claude's answer cannot be used (refused, cut off, or wrong shape)."""


def parse_triage(raw: str) -> TicketTriage:
    """Parse and validate. Never pass unchecked model output to the rest of the app."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise TriageError("Claude did not return valid JSON.") from None
    if not isinstance(data, dict):
        raise TriageError("Claude did not return a JSON object.")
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
