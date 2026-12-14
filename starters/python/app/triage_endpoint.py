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
    # TODO LAB 1:
    #   1. Call run_tool_loop with max_tokens=2048, system=LAB_SYSTEM_PROMPT, the email
    #      as the user message, and output_config using TRIAGE_RESPONSE_SCHEMA
    #      (same shape as Exercise B, different schema).
    #   2. Raise a TriageError if message.stop_reason is "refusal" or "max_tokens".
    #   3. raw = text_of(message). Validate the five shared fields with parse_triage(raw).
    #      Read "suggested_reply" from json.loads(raw) and check it is a str.
    #   4. Take the order from YOUR tool call log, not from the model's text:
    #        next((c for c in tool_calls if c["name"] == "lookup_order" and not c["is_error"]), None)
    #   5. Return {**triage.model_dump(), "order_status": ..., "suggested_reply": ..., "order": ...}.
    raise TriageError("TODO LAB 1: implement triage_ticket()")
