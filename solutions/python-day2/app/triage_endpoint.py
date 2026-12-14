"""LAB 1: the triage endpoint.

Exercise A (service) + Exercise B (structured output) + Exercise C (tools)
in one request: Claude may look up the order, then must answer in JSON.
"""
import json

from app.claude_service import text_of
from app.shared import TRIAGE_RESPONSE_SCHEMA
from app.tools import run_tool_loop
from app.triage import TriageError, parse_triage

LAB_SYSTEM_PROMPT = (
    "You triage customer support emails for SupportDesk, an online electronics shop. "
    "If the email mentions an order number, call lookup_order before answering. "
    "Then fill in every field. Write the summary in English and the suggested reply "
    "in the customer's language. Never invent order details: use only tool results."
)


def triage_ticket(email: str) -> dict:
    message, tool_calls = run_tool_loop(
        max_tokens=2048,
        system=LAB_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": email}],
        output_config={"format": {"type": "json_schema", "schema": TRIAGE_RESPONSE_SCHEMA}},
    )

    if message.stop_reason == "refusal":
        raise TriageError("Claude declined to process this email.")
    if message.stop_reason == "max_tokens":
        raise TriageError("The answer was cut off (max_tokens).")

    raw = text_of(message)
    triage = parse_triage(raw)  # validates the five shared fields
    suggested_reply = json.loads(raw).get("suggested_reply")
    if not isinstance(suggested_reply, str):
        raise TriageError("suggested_reply must be a string.")

    # Facts come from OUR system, not from the model's text: take the order
    # from the tool call we executed ourselves.
    found = next((call for call in tool_calls if call["name"] == "lookup_order" and not call["is_error"]), None)
    order = found["result"] if found else None

    return {
        **triage.model_dump(),
        "order_status": order["status"] if order else None,
        "suggested_reply": suggested_reply,
        "order": order,
    }
