"""The "business system" behind the MCP server: orders, tickets and an audit log.

Plain code with no AI and no MCP in it, so it is easy to test and to secure.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, TypedDict

SHARED_DIR = Path(__file__).resolve().parents[2] / "shared"
DATA_DIR = Path(__file__).resolve().parent / "data"
TICKETS_FILE = DATA_DIR / "created-tickets.json"
AUDIT_FILE = DATA_DIR / "audit.log"

Category = Literal["billing", "shipping", "refund", "technical", "account", "other"]
Priority = Literal["low", "medium", "high", "urgent"]
TicketStatus = Literal["open", "refund_auto_approved", "pending_human_approval"]

# The business rule lives in code, not in a prompt: refunds above this need a person.
REFUND_APPROVAL_LIMIT = 100


class Order(TypedDict):
    order_id: str
    customer_name: str
    status: str
    items: list[str]
    total: float
    currency: str
    carrier: str | None
    estimated_delivery: str | None


class Ticket(TypedDict):
    ticket_id: str
    created_at: str
    order_id: str | None
    category: Category
    priority: Priority
    summary: str
    status: TicketStatus
    refund_amount: float | None


class BusinessRuleError(Exception):
    """A request the business rules reject. Not a bug: the caller gets a clear message."""


ORDERS: list[Order] = json.loads((SHARED_DIR / "orders.json").read_text(encoding="utf-8"))


def get_order(order_id: str) -> Order | None:
    digits = re.sub(r"\D", "", order_id)
    return next((order for order in ORDERS if order["order_id"] == digits), None)


def list_tickets() -> list[Ticket]:
    return json.loads(TICKETS_FILE.read_text(encoding="utf-8")) if TICKETS_FILE.exists() else []


def create_ticket(order_id: str | None, category: Category, priority: Priority, summary: str) -> Ticket:
    status: TicketStatus = "open"
    refund_amount: float | None = None
    found_id: str | None = None

    if order_id:
        order = get_order(order_id)
        if order is None:
            raise BusinessRuleError(f"Order {order_id} was not found.")
        found_id = order["order_id"]

        if category == "refund":
            if order["status"] == "refunded":
                raise BusinessRuleError(f"Order {found_id} has already been refunded.")
            # The amount comes from OUR order record, never from the model or the customer.
            refund_amount = order["total"]
            status = "pending_human_approval" if refund_amount > REFUND_APPROVAL_LIMIT else "refund_auto_approved"
    elif category == "refund":
        raise BusinessRuleError("A refund ticket needs an order number.")

    tickets = list_tickets()
    ticket: Ticket = {
        "ticket_id": f"TCK-{len(tickets) + 1:04d}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "order_id": found_id,
        "category": category,
        "priority": priority,
        "summary": summary[:500],
        "status": status,
        "refund_amount": refund_amount,
    }
    DATA_DIR.mkdir(exist_ok=True)
    TICKETS_FILE.write_text(json.dumps([*tickets, ticket], indent=2), encoding="utf-8")
    return ticket


def audit(tool: str, tool_input: dict, outcome: str) -> None:
    """Every tool call is written down: who asked for what, and what happened."""
    DATA_DIR.mkdir(exist_ok=True)
    line = json.dumps({"at": datetime.now(timezone.utc).isoformat(), "tool": tool, "input": tool_input, "outcome": outcome})
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    # stdout belongs to the MCP protocol on a stdio server. Logs go to stderr.
    print(f"[audit] {line}", file=sys.stderr, flush=True)
