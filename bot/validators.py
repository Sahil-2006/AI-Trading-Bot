from typing import Optional

from .exceptions import ValidationError

SUPPORTED_SIDES = {"BUY", "SELL"}
SUPPORTED_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    return symbol.strip().upper()


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> tuple[str, str, str, float, Optional[float]]:
    """Validate and normalize user inputs for order placement."""
    normalized_symbol = normalize_symbol(symbol)
    normalized_side = side.strip().upper()
    normalized_type = order_type.strip().upper()

    if not normalized_symbol:
        raise ValidationError("symbol is required")

    if normalized_side not in SUPPORTED_SIDES:
        allowed_sides = ", ".join(sorted(SUPPORTED_SIDES))
        raise ValidationError(f"side must be one of: {allowed_sides}")

    if normalized_type not in SUPPORTED_ORDER_TYPES:
        allowed_types = ", ".join(sorted(SUPPORTED_ORDER_TYPES))
        raise ValidationError(f"order type must be one of: {allowed_types}")

    if quantity <= 0:
        raise ValidationError("quantity must be greater than 0")

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        if price <= 0:
            raise ValidationError("price must be greater than 0 for LIMIT orders")
    elif price is not None:
        raise ValidationError("price should not be provided for MARKET orders")

    return normalized_symbol, normalized_side, normalized_type, quantity, price
