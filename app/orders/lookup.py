import json
import re
from pathlib import Path


ORDER_ID_PATTERN = re.compile(r"ORD-\d+$")


SAFE_FIELDS = {
    "order_id",
    "membership_tier",
    "items",
    "placed_at",
    "status",
    "status_updated_at",
    "shipped_at",
    "delivered_at",
    "carrier",
    "tracking_number",
    "estimated_delivery",
    "customer_safe_message",
}


class OrderLookup:
    def __init__(self, orders_path: Path):
        with orders_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.orders = {
            order["order_id"]: order
            for order in data["orders"]
        }

    def lookup(self, order_id: str) -> dict | None:
        normalized_id = self._normalize_order_id(order_id)

        if not normalized_id:
            return None

        order = self.orders.get(normalized_id)

        if order is None:
            return None

        return self._sanitize(order)

    @staticmethod
    def _normalize_order_id(order_id: str) -> str | None:
        if not isinstance(order_id, str):
            return None

        normalized = order_id.strip().upper()

        normalized = normalized.rstrip(".,!?;:")

        if not ORDER_ID_PATTERN.fullmatch(normalized):
            return None

        return normalized

    @staticmethod
    def _sanitize(order: dict) -> dict:
        safe = {
            key: order[key]
            for key in SAFE_FIELDS
            if key in order
        }

        status = safe.get("status")

        if status in {"cancelled", "returned"}:
            safe["shipped_at"] = None
            safe["delivered_at"] = None
            safe["carrier"] = None
            safe["tracking_number"] = None
            safe["estimated_delivery"] = None

        return safe