"""Pure order lookup. No SDK import and no config, so it can be unit-tested
without an API key."""
import json
import re
from pathlib import Path
from typing import TypedDict


class Order(TypedDict):
    order_id: str
    customer_name: str
    status: str
    items: list[str]
    total: float
    currency: str
    carrier: str | None
    estimated_delivery: str | None


_ORDERS_PATH = Path(__file__).resolve().parents[3] / "shared" / "orders.json"
ORDERS: list[Order] = json.loads(_ORDERS_PATH.read_text(encoding="utf-8"))


def lookup_order(order_id: str) -> Order | None:
    digits = re.sub(r"\D", "", order_id)
    return next((order for order in ORDERS if order["order_id"] == digits), None)
