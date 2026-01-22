"""
Input validation utilities.

Validate inputs before API calls and trading operations.
"""

import re
from typing import Optional


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


def validate_ticker(ticker: str) -> bool:
    """
    Validate market ticker format.

    Args:
        ticker: Market ticker

    Returns:
        True if valid

    Raises:
        ValidationError if invalid
    """
    if not ticker:
        raise ValidationError("Ticker cannot be empty")

    # Kalshi tickers are typically uppercase alphanumeric with dashes
    if not re.match(r'^[A-Z0-9-]+$', ticker):
        raise ValidationError(f"Invalid ticker format: {ticker}")

    return True


def validate_side(side: str) -> bool:
    """
    Validate order side.

    Args:
        side: Order side

    Returns:
        True if valid

    Raises:
        ValidationError if invalid
    """
    if side not in ["yes", "no"]:
        raise ValidationError(f"Invalid side: {side}. Must be 'yes' or 'no'")

    return True


def validate_action(action: str) -> bool:
    """
    Validate order action.

    Args:
        action: Order action

    Returns:
        True if valid

    Raises:
        ValidationError if invalid
    """
    if action not in ["buy", "sell"]:
        raise ValidationError(f"Invalid action: {action}. Must be 'buy' or 'sell'")

    return True


def validate_quantity(quantity: int, min_qty: int = 1, max_qty: Optional[int] = None) -> bool:
    """
    Validate order quantity.

    Args:
        quantity: Number of contracts
        min_qty: Minimum quantity
        max_qty: Maximum quantity (optional)

    Returns:
        True if valid

    Raises:
        ValidationError if invalid
    """
    if quantity < min_qty:
        raise ValidationError(f"Quantity {quantity} below minimum {min_qty}")

    if max_qty and quantity > max_qty:
        raise ValidationError(f"Quantity {quantity} exceeds maximum {max_qty}")

    return True


def validate_price(price: float, min_price: float = 0.01, max_price: float = 0.99) -> bool:
    """
    Validate price (as decimal).

    Args:
        price: Price as decimal (e.g., 0.65)
        min_price: Minimum price
        max_price: Maximum price

    Returns:
        True if valid

    Raises:
        ValidationError if invalid
    """
    if price < min_price or price > max_price:
        raise ValidationError(
            f"Price {price} out of range [{min_price}, {max_price}]"
        )

    return True


def validate_order_params(
    ticker: str,
    action: str,
    side: str,
    quantity: int,
    price: Optional[float] = None
) -> bool:
    """
    Validate all order parameters.

    Args:
        ticker: Market ticker
        action: "buy" or "sell"
        side: "yes" or "no"
        quantity: Number of contracts
        price: Optional limit price

    Returns:
        True if all valid

    Raises:
        ValidationError if any invalid
    """
    validate_ticker(ticker)
    validate_action(action)
    validate_side(side)
    validate_quantity(quantity)

    if price is not None:
        validate_price(price)

    return True
