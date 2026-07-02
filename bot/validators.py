"""Validation for order requests before they are submitted."""

from bot.exceptions import ValidationError
from bot.models import OrderRequest


def validate_order(order: OrderRequest) -> None:
    """Validate an order and raise ValidationError if anything is invalid."""
    if not order.symbol:
        raise ValidationError("Symbol must not be empty")

    if order.side not in ("BUY", "SELL"):
        raise ValidationError("Side must be BUY or SELL")

    if order.order_type not in ("MARKET", "LIMIT"):
        raise ValidationError("Order type must be MARKET or LIMIT")

    if order.quantity <= 0:
        raise ValidationError("Quantity must be greater than zero")

    if order.order_type == "LIMIT":
        if order.price is None or order.price <= 0:
            raise ValidationError("LIMIT orders require a price greater than zero")
