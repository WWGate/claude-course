import json

import pytest

from app.validation import TriageError, parse_triage

VALID = {
    "category": "shipping",
    "priority": "high",
    "customer_name": "Yousef Darwish",
    "order_id": "1045",
    "summary": "Order is late again.",
}


def test_accepts_a_valid_triage_object():
    assert parse_triage(json.dumps(VALID)).model_dump() == VALID


def test_accepts_a_null_order_id():
    assert parse_triage(json.dumps({**VALID, "order_id": None})).order_id is None


def test_normalizes_enum_capitalization():
    result = parse_triage(json.dumps({**VALID, "category": "Shipping", "priority": "HIGH"}))
    assert result.category == "shipping"
    assert result.priority == "high"


def test_rejects_text_that_is_not_json():
    with pytest.raises(TriageError):
        parse_triage("Sorry, I cannot help with that.")


def test_rejects_an_unknown_category():
    with pytest.raises(TriageError, match="category"):
        parse_triage(json.dumps({**VALID, "category": "sales"}))


def test_rejects_a_missing_summary():
    without_summary = {k: v for k, v in VALID.items() if k != "summary"}
    with pytest.raises(TriageError):
        parse_triage(json.dumps(without_summary))


def test_rejects_a_numeric_order_id():
    with pytest.raises(TriageError, match="order_id"):
        parse_triage(json.dumps({**VALID, "order_id": 1045}))
