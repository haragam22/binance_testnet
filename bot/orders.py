

import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot.orders")




def _log_request(order_type: str, **params) -> None:
    logger.debug(f"[REQUEST] {order_type} order | params: {params}")


def _log_response(response: dict) -> None:
    logger.debug(f"[RESPONSE] {response}")


def _normalise(response: dict) -> dict:
    """Extract only the fields we care to display."""
    return {
        "orderId":     response.get("orderId"),
        "symbol":      response.get("symbol"),
        "status":      response.get("status"),
        "side":        response.get("side"),
        "type":        response.get("type"),
        "origQty":     response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "avgPrice":    response.get("avgPrice"),
        "price":       response.get("price"),
        "stopPrice":   response.get("stopPrice"),
        "timeInForce": response.get("timeInForce"),
        "updateTime":  response.get("updateTime"),
    }


def _handle_exception(order_type: str, exc: Exception) -> None:
    if isinstance(exc, BinanceAPIException):
        logger.error(
            f"[API ERROR] {order_type} order failed — "
            f"code={exc.code}, message={exc.message}"
        )
    elif isinstance(exc, BinanceRequestException):
        logger.error(f"[NETWORK ERROR] {order_type} order failed — {exc}")
    else:
        logger.error(f"[UNEXPECTED ERROR] {order_type} order failed — {exc}")
    raise exc




def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> dict:
    """Place a MARKET order on Binance Futures Testnet."""
    _log_request("MARKET", symbol=symbol, side=side, quantity=quantity)
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
    except (BinanceAPIException, BinanceRequestException, Exception) as exc:
        _handle_exception("MARKET", exc)

    _log_response(response)
    logger.info(f"MARKET order placed | orderId={response.get('orderId')} | status={response.get('status')}")
    return _normalise(response)


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict:
    """Place a LIMIT (GTC) order on Binance Futures Testnet."""
    _log_request("LIMIT", symbol=symbol, side=side, quantity=quantity, price=price)
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce="GTC",
        )
    except (BinanceAPIException, BinanceRequestException, Exception) as exc:
        _handle_exception("LIMIT", exc)

    _log_response(response)
    logger.info(f"LIMIT order placed | orderId={response.get('orderId')} | status={response.get('status')}")
    return _normalise(response)


def place_stop_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict:
    """Place a STOP_LIMIT order on Binance Futures Testnet."""
    _log_request(
        "STOP_LIMIT",
        symbol=symbol, side=side,
        quantity=quantity, price=price, stop_price=stop_price,
    )
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="STOP",          # Futures stop-limit type
            quantity=quantity,
            price=price,
            stopPrice=stop_price,
            timeInForce="GTC",
        )
    except (BinanceAPIException, BinanceRequestException, Exception) as exc:
        _handle_exception("STOP_LIMIT", exc)

    _log_response(response)
    logger.info(f"STOP_LIMIT order placed | orderId={response.get('orderId')} | status={response.get('status')}")
    return _normalise(response)
