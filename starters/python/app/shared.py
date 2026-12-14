"""Loads the language-neutral files from /shared. Every stack reads these same files."""
import json
from pathlib import Path
from typing import TypedDict

SHARED_DIR = Path(__file__).resolve().parents[3] / "shared"


def _load(name: str):
    return json.loads((SHARED_DIR / name).read_text(encoding="utf-8"))


class Order(TypedDict):
    order_id: str
    customer_name: str
    status: str
    items: list[str]
    total: float
    currency: str
    carrier: str | None
    estimated_delivery: str | None


TICKET_TRIAGE_SCHEMA: dict = _load("ticket-triage.schema.json")
TRIAGE_RESPONSE_SCHEMA: dict = _load("triage-response.schema.json")
TOOL_DEFINITIONS: list[dict] = _load("tools.json")
ORDERS: list[Order] = _load("orders.json")
TICKETS: list[dict] = _load("tickets.json")
