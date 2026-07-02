"""Tests for order validation rules."""

import pytest

from bot.exceptions import ValidationError
from bot.models import OrderRequest
from bot.validators import validate_order


def _order(**overrides) -> OrderRequest:
    """Build a valid MARKET order, overriding fields as needed."""
    fields = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 0.01,
        "price": None,
    }
    fields.update(overrides)
    return OrderRequest(**fields)


def test_valid_market_order_passes():
    validate_order(_order())


def test_valid_limit_order_passes():
    validate_order(_order(order_type="LIMIT", price=65000.0))


def test_empty_symbol_rejected():
    with pytest.raises(ValidationError):
        validate_order(_order(symbol=""))


def test_invalid_side_rejected():
    with pytest.raises(ValidationError):
        validate_order(_order(side="HODL"))


def test_invalid_order_type_rejected():
    with pytest.raises(ValidationError):
        validate_order(_order(order_type="STOP"))


def test_non_positive_quantity_rejected():
    with pytest.raises(ValidationError):
        validate_order(_order(quantity=0))


def test_limit_order_without_price_rejected():
    with pytest.raises(ValidationError):
        validate_order(_order(order_type="LIMIT", price=None))
