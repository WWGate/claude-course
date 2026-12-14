"""EXERCISE B: structured output.

Claude must answer with JSON that matches shared/ticket-triage.schema.json.
We still parse and check it ourselves before the rest of the app trusts it.
"""
from app import config
from app.claude_service import claude, log_usage, text_of
from app.shared import TICKET_TRIAGE_SCHEMA

# Validation moved to validation.py so it can be tested without an API key.
from app.validation import TicketTriage, TriageError, parse_triage  # noqa: E402,F401

TRIAGE_SYSTEM_PROMPT = (
    "You triage customer support emails for SupportDesk, an online electronics shop. "
    "Read the email and fill in every field. Write the summary in English."
)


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
