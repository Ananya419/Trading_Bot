"""
Order placement logic.
Provides a high-level interface for placing different order types.
"""

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceFuturesClient
from bot.validators import validate_order_params, ValidationError

logger = logging.getLogger("trading_bot.orders")


class OrderManager:
    """
    High-level order management layer.
    Validates inputs, delegates to the client, and formats responses.
    """

    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize OrderManager with a BinanceFuturesClient.

        Args:
            client: An authenticated BinanceFuturesClient instance.
        """
        self.client = client

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """
        Place a MARKET order.

        Args:
            symbol: Trading pair (e.g., BTCUSDT).
            side: BUY or SELL.
            quantity: Amount to trade.

        Returns:
            Formatted order response dict.
        """
        validated = validate_order_params(symbol, side, "MARKET", quantity)

        logger.info("Placing MARKET order: %s %s %s", validated["side"], validated["quantity"], validated["symbol"])

        response = self.client.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type="MARKET",
            quantity=validated["quantity"],
        )

        return self.format_order_response(response)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a LIMIT order.

        Args:
            symbol: Trading pair.
            side: BUY or SELL.
            quantity: Amount to trade.
            price: Limit price.
            time_in_force: Time in force (default: GTC).

        Returns:
            Formatted order response dict.
        """
        validated = validate_order_params(symbol, side, "LIMIT", quantity, price=price)

        logger.info(
            "Placing LIMIT order: %s %s %s @ %s",
            validated["side"], validated["quantity"], validated["symbol"], validated["price"],
        )

        response = self.client.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type="LIMIT",
            quantity=validated["quantity"],
            price=validated["price"],
            time_in_force=time_in_force,
        )

        return self.format_order_response(response)

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a STOP (Stop-Limit) order.

        Binance Futures uses "STOP" type for stop-limit orders.

        Args:
            symbol: Trading pair.
            side: BUY or SELL.
            quantity: Amount to trade.
            price: Limit price to execute at when stop is triggered.
            stop_price: Price that triggers the stop order.
            time_in_force: Time in force (default: GTC).

        Returns:
            Formatted order response dict.
        """
        validated = validate_order_params(
            symbol, side, "STOP_LIMIT", quantity, price=price, stop_price=stop_price
        )

        logger.info(
            "Placing STOP_LIMIT order: %s %s %s @ price=%s, stopPrice=%s",
            validated["side"], validated["quantity"], validated["symbol"],
            validated["price"], validated["stop_price"],
        )

        response = self.client.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type="STOP",  # Binance Futures API uses "STOP" for stop-limit
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
            time_in_force=time_in_force,
        )

        return self.format_order_response(response)

    @staticmethod
    def format_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and format key fields from the API order response.

        Args:
            response: Raw API response dict.

        Returns:
            Formatted dict with essential order details.
        """
        formatted = {
            "orderId": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "quantity": response.get("origQty"),
            "executedQty": response.get("executedQty"),
            "price": response.get("price"),
            "avgPrice": response.get("avgPrice", "N/A"),
            "stopPrice": response.get("stopPrice", "N/A"),
            "timeInForce": response.get("timeInForce", "N/A"),
            "updateTime": response.get("updateTime"),
        }

        logger.info("Order response formatted: %s", formatted)
        return formatted
