"""Business logic for placing orders on Binance Futures."""

import time

import requests
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import BinanceClient
from bot.exceptions import OrderError
from bot.logger import get_logger
from bot.models import OrderRequest, OrderResponse

logger = get_logger(__name__)


def _format_request(order: OrderRequest) -> str:
    """Render an order as a production-style REQUEST block for the logs."""
    lines = [
        "",
        "REQUEST",
        "-------",
        f"Symbol   : {order.symbol}",
        f"Side     : {order.side}",
        f"Type     : {order.order_type}",
        f"Quantity : {order.quantity}",
    ]
    if order.order_type == "LIMIT":
        lines.append(f"Price    : {order.price}")
    return "\n".join(lines)


def _format_response(response: OrderResponse, elapsed_ms: float) -> str:
    """Render an order result as a RESPONSE block, including execution time."""
    avg_price = response.avg_price if response.avg_price is not None else "-"
    lines = [
        "",
        "RESPONSE",
        "--------",
        f"Order ID       : {response.order_id}",
        f"Status         : {response.status}",
        f"Executed Qty   : {response.executed_qty}",
        f"Average Price  : {avg_price}",
        f"Execution Time : {elapsed_ms:.0f} ms",
    ]
    return "\n".join(lines)


class OrderService:
    """Places orders by translating an OrderRequest into a Binance call."""

    def __init__(self, client: BinanceClient) -> None:
        self._client = client.get_client()

    def place_order(self, order: OrderRequest) -> OrderResponse:
        """Place a MARKET or LIMIT order and return the parsed response."""
        logger.info("%s", _format_request(order))
        start = time.perf_counter()
        try:
            if order.order_type == "MARKET":
                response = self._client.futures_create_order(
                    symbol=order.symbol,
                    side=order.side,
                    type="MARKET",
                    quantity=order.quantity,
                )
            elif order.order_type == "LIMIT":
                response = self._client.futures_create_order(
                    symbol=order.symbol,
                    side=order.side,
                    type="LIMIT",
                    quantity=order.quantity,
                    price=order.price,
                    timeInForce="GTC",
                )
            else:
                raise OrderError("Unsupported order type")
        except (BinanceAPIException, BinanceRequestException, requests.exceptions.RequestException) as error:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.error(
                "Order failed for %s %s %s after %.0f ms: %s",
                order.side,
                order.order_type,
                order.symbol,
                elapsed_ms,
                error,
            )
            raise OrderError(f"Failed to place order: {error}") from error

        elapsed_ms = (time.perf_counter() - start) * 1000
        try:
            parsed = self._to_response(response)
        except (KeyError, ValueError, TypeError) as error:
            logger.error("Could not parse order response: %s", error)
            raise OrderError(f"Unexpected order response: {error}") from error
        logger.info("%s", _format_response(parsed, elapsed_ms))
        return parsed

    @staticmethod
    def _to_response(response: dict) -> OrderResponse:
        """Convert a raw Binance response into an OrderResponse."""
        avg_price = response.get("avgPrice")
        return OrderResponse(
            order_id=response["orderId"],
            status=response["status"],
            executed_qty=float(response["executedQty"]),
            avg_price=float(avg_price) if avg_price else None,
        )
