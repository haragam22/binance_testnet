


import argparse
import sys

from dotenv import load_dotenv

from bot.client import get_client, ping_client
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_limit_prices,
    validate_symbol,
)


DIVIDER = "─" * 52


def _header(title: str) -> None:
    print(f"\n{DIVIDER}")
    print(f"  {title}")
    print(DIVIDER)


def print_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None) -> None:
    _header("ORDER REQUEST SUMMARY")
    print(f"  {'Symbol':<14}: {symbol}")
    print(f"  {'Side':<14}: {side}")
    print(f"  {'Order Type':<14}: {order_type}")
    print(f"  {'Quantity':<14}: {quantity}")
    if price is not None:
        print(f"  {'Limit Price':<14}: {price}")
    if stop_price is not None:
        print(f"  {'Stop Price':<14}: {stop_price}")
    print(DIVIDER)


def print_order_response(response: dict) -> None:
    _header("ORDER RESPONSE")
    for key, value in response.items():
        if value not in (None, "", "0", "0.00000000"):
            print(f"  {key:<14}: {value}")
    print(DIVIDER)




def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="🤖  Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  # Market buy
  python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.01

  # Limit sell
  python cli.py --symbol ETHUSDT --side SELL --order-type LIMIT --quantity 0.1 --price 3200

  # Stop-Limit buy  (triggers at 61000, limit at 62000)
  python cli.py --symbol BTCUSDT --side BUY --order-type STOP_LIMIT --quantity 0.01 --price 62000 --stop-price 61000
        """,
    )
    parser.add_argument(
        "--symbol", required=True,
        help="Trading pair, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side", required=True,
        choices=["BUY", "SELL"],
        help="Order side",
    )
    parser.add_argument(
        "--order-type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "STOP_LIMIT"],
        help="Order type",
    )
    parser.add_argument(
        "--quantity", required=True,
        help="Order quantity (e.g. 0.01)",
    )
    parser.add_argument(
        "--price", required=False, default=None,
        help="Limit price — required for LIMIT and STOP_LIMIT orders",
    )
    parser.add_argument(
        "--stop-price", required=False, default=None, dest="stop_price",
        help="Trigger/stop price — required for STOP_LIMIT orders",
    )
    return parser




def main() -> None:
    load_dotenv()
    logger = setup_logging()

    parser = build_parser()
    args = parser.parse_args()

    
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)

        price      = None
        stop_price = None

        if order_type in ("LIMIT", "STOP_LIMIT"):
            if not args.price:
                parser.error(f"--price is required for {order_type} orders.")
            price = validate_price(args.price, label="price")

        if order_type == "STOP_LIMIT":
            if not args.stop_price:
                parser.error("--stop-price is required for STOP_LIMIT orders.")
            stop_price = validate_price(args.stop_price, label="stop-price")
            validate_stop_limit_prices(price, stop_price, side)

    except ValueError as exc:
        logger.error(f"Validation error: {exc}")
        print(f"\n  [VALIDATION ERROR] {exc}\n")
        sys.exit(1)

    print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    try:
        client = get_client()
    except EnvironmentError as exc:
        logger.error(str(exc))
        print(f"\n  [CONFIG ERROR] {exc}\n")
        sys.exit(1)

    if not ping_client(client):
        print("\n  [ERROR] Cannot reach Binance Futures Testnet. Check your internet connection.\n")
        sys.exit(1)

    
    try:
        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)
        else:  # STOP_LIMIT
            response = place_stop_limit_order(client, symbol, side, quantity, price, stop_price)

        print_order_response(response)
        print(f"\n  ✅  Order placed successfully!  orderId = {response['orderId']}\n")
        logger.info(f"Order placed successfully. orderId={response['orderId']}")

    except Exception as exc:
        print(f"\n  ❌  Order failed: {exc}\n")
        # Error already logged inside orders.py
        sys.exit(1)


if __name__ == "__main__":
    main()
