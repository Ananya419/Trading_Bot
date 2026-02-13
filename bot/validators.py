"""
Input validators for trading bot parameters.
Provides clear error messages for invalid inputs.
"""

import re
from typing import Optional

# Supported values
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")
SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,20}USDT$")


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """Validate and normalize the trading symbol."""
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be an uppercase pair ending in USDT (e.g., BTCUSDT, ETHUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate the order side (BUY or SELL)."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """Validate the order type."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate the order quantity."""
    if quantity is None or quantity <= 0:
        raise ValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number."
        )
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validate the price — required for LIMIT and STOP_LIMIT orders."""
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None or price <= 0:
            raise ValidationError(
                f"Price is required for {order_type} orders and must be a positive number. Got: {price}"
            )
    return price


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """Validate the stop price — required for STOP_LIMIT orders."""
    if order_type == "STOP_LIMIT":
        if stop_price is None or stop_price <= 0:
            raise ValidationError(
                f"Stop price is required for STOP_LIMIT orders and must be a positive number. Got: {stop_price}"
            )
    return stop_price


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Validate all order parameters and return a clean, normalized dict.

    Raises:
        ValidationError: If any parameter is invalid.

    Returns:
        Dict with validated and normalized parameters.
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type.strip().upper()),
        "stop_price": validate_stop_price(stop_price, order_type.strip().upper()),
    }
    return validated
