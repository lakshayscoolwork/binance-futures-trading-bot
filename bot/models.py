"""Data models for order requests and responses."""

from pydantic import BaseModel


class OrderRequest(BaseModel):
    """Details needed to place an order on Binance Futures."""

    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None


class OrderResponse(BaseModel):
    """Result returned by Binance after placing an order."""

    order_id: int
    status: str
    executed_qty: float
    avg_price: float | None = None
