import logging
from dataclasses import dataclass
from typing import Any, Optional

from .client import BinanceFuturesClient


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None


def _num_to_str(value: float) -> str:
    # Keep numeric strings stable and avoid scientific notation in payloads.
    as_fixed = format(value, "f")
    if "." in as_fixed:
        return as_fixed.rstrip("0").rstrip(".")
    return as_fixed


def build_order_payload(request: OrderRequest) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "symbol": request.symbol,
        "side": request.side,
        "type": request.order_type,
        "quantity": _num_to_str(request.quantity),
        "newOrderRespType": "RESULT",
    }

    if request.order_type == "LIMIT":
        limit_price = request.price if request.price is not None else 0
        payload["price"] = _num_to_str(limit_price)
        payload["timeInForce"] = "GTC"

    return payload


def place_order(
    client: BinanceFuturesClient,
    request: OrderRequest,
    dry_run: bool = False,
) -> dict[str, Any]:
    logger = logging.getLogger("OrderService")
    payload = build_order_payload(request)

    if dry_run:
        logger.info("Dry-run order payload: %s", payload)
        return {
            "symbol": request.symbol,
            "side": request.side,
            "type": request.order_type,
            "orderId": "DRY_RUN",
            "status": "SIMULATED",
            "executedQty": "0",
            "avgPrice": "0",
        }

    return client.place_order(payload)
