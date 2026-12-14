from app.orders import lookup_order


def test_finds_an_order_by_its_number():
    assert lookup_order("1042")["status"] == "shipped"


def test_ignores_a_leading_hash_and_spaces():
    assert lookup_order(" #1042 ")["order_id"] == "1042"


def test_returns_none_for_an_unknown_order():
    assert lookup_order("9999") is None
