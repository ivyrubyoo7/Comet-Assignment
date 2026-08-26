from pathlib import Path

from app.orders.lookup import OrderLookup


ORDERS_PATH = Path("data/orders.json")


def build_lookup():
    return OrderLookup(ORDERS_PATH)


def test_valid_order_lookup():
    lookup = build_lookup()

    result = lookup.lookup("ORD-1007")

    assert result is not None
    assert result["order_id"] == "ORD-1007"
    assert result["status"] == "shipped"
    assert result["carrier"] == "UPS"


def test_order_id_normalization():
    lookup = build_lookup()

    result = lookup.lookup("  ord-1007. ")

    assert result is not None
    assert result["order_id"] == "ORD-1007"


def test_unknown_order_returns_none():
    lookup = build_lookup()

    result = lookup.lookup("ORD-9999")

    assert result is None


def test_malformed_order_returns_none():
    lookup = build_lookup()

    result = lookup.lookup("ORD-ABC")

    assert result is None


def test_sensitive_fields_are_never_returned():
    lookup = build_lookup()

    result = lookup.lookup("ORD-1007")

    assert result is not None

    assert "customer" not in result
    assert "internal" not in result
    assert "email" not in result
    assert "shipping_address" not in result
    assert "risk_score" not in result


def test_cancelled_order_does_not_expose_stale_delivery_data():
    lookup = build_lookup()

    result = lookup.lookup("ORD-1004")

    assert result is not None
    assert result["status"] == "cancelled"
    assert result["estimated_delivery"] is None
    assert result["tracking_number"] is None
    assert result["carrier"] is None

def test_shipped_order_without_eta():
    lookup = build_lookup()

    result = lookup.lookup("ORD-1011")

    assert result is not None
    assert result["status"] == "shipped"
    assert result["carrier"] == "Canada Post"
    assert result["estimated_delivery"] is None


def test_exception_order_preserves_exception_status():
    lookup = build_lookup()

    result = lookup.lookup("ORD-1010")

    assert result is not None
    assert result["status"] == "exception"