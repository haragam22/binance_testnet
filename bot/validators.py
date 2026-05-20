

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    symbol = symbol.upper().strip()
    if not symbol.isalnum() or len(symbol) < 3:
        raise ValueError(
            f"Invalid symbol '{symbol}'. Must be alphanumeric and at least 3 chars (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.upper().strip()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper().strip()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(raw: str) -> float:
    try:
        qty = float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid quantity '{raw}'. Must be a positive number (e.g. 0.01).")
    if qty <= 0:
        raise ValueError(f"Quantity must be greater than zero, got {qty}.")
    return qty


def validate_price(raw: str, label: str = "price") -> float:
    try:
        price = float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label} '{raw}'. Must be a positive number.")
    if price <= 0:
        raise ValueError(f"{label.capitalize()} must be greater than zero, got {price}.")
    return price


def validate_stop_limit_prices(price: float, stop_price: float, side: str) -> None:
    
    if side == "BUY" and stop_price > price:
        raise ValueError(
            f"For a BUY STOP_LIMIT, stop_price ({stop_price}) should be ≤ price ({price})."
        )
    if side == "SELL" and stop_price < price:
        raise ValueError(
            f"For a SELL STOP_LIMIT, stop_price ({stop_price}) should be ≥ price ({price})."
        )
