import argparse
import logging
import os
import sys
from typing import Any

from bot.client import BinanceFuturesClient
from bot.exceptions import ApiError, ConfigError, NetworkError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import OrderRequest, place_order
from bot.validators import validate_order_inputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Place MARKET/LIMIT orders on Binance " "Futures Testnet (USDT-M)."
        )
    )
    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair, e.g. BTCUSDT",
    )
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        help="MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity",
    )
    parser.add_argument(
        "--price",
        type=float,
        help="Price (required for LIMIT)",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance API key",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance API secret",
    )
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures base URL",
    )
    parser.add_argument(
        "--recv-window",
        type=int,
        default=5000,
        help="Binance recvWindow",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="HTTP timeout in seconds",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Log file path",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print simulated response without calling Binance",
    )
    return parser.parse_args()


def print_order_summary(request: OrderRequest) -> None:
    print("Order request summary")
    print(f"  symbol      : {request.symbol}")
    print(f"  side        : {request.side}")
    print(f"  order type  : {request.order_type}")
    print(f"  quantity    : {request.quantity}")
    price_display = request.price if request.price is not None else "-"
    print(f"  price       : {price_display}")


def print_order_response(response: dict[str, Any]) -> None:
    print("Order response details")
    print(f"  orderId     : {response.get('orderId', 'N/A')}")
    print(f"  status      : {response.get('status', 'N/A')}")
    print(f"  executedQty : {response.get('executedQty', 'N/A')}")
    print(f"  avgPrice    : {response.get('avgPrice', 'N/A')}")


def main() -> int:
    args = parse_args()
    setup_logging(args.log_file)
    logger = logging.getLogger("CLI")

    try:
        symbol, side, order_type, quantity, price = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        request = OrderRequest(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
        print_order_summary(request)

        if not args.dry_run and (not args.api_key or not args.api_secret):
            raise ConfigError(
                "API credentials missing. Set BINANCE_API_KEY/"
                "BINANCE_API_SECRET or pass --api-key/--api-secret."
            )

        client = BinanceFuturesClient(
            api_key=args.api_key or "DRY_RUN",
            api_secret=args.api_secret or "DRY_RUN",
            base_url=args.base_url,
            recv_window=args.recv_window,
            timeout=args.timeout,
        )
        response = place_order(
            client=client,
            request=request,
            dry_run=args.dry_run,
        )

        print_order_response(response)
        print("Success: order request processed.")
        logger.info("Order command completed successfully")
        return 0

    except ValidationError as exc:
        print(f"Failure: validation error: {exc}")
        logger.exception("Validation failed")
    except ConfigError as exc:
        print(f"Failure: configuration error: {exc}")
        logger.exception("Configuration failed")
    except ApiError as exc:
        print(f"Failure: API error: {exc}")
        logger.exception("Binance API returned an error")
    except NetworkError as exc:
        print(f"Failure: network error: {exc}")
        logger.exception("Network error occurred")
    except Exception as exc:  # pragma: no cover
        print(f"Failure: unexpected error: {exc}")
        logger.exception("Unexpected error")

    return 1


if __name__ == "__main__":
    sys.exit(main())
