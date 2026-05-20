import logging
import os

from binance.client import Client
from binance.exceptions import BinanceAPIException

logger = logging.getLogger("trading_bot.client")


def get_client() -> Client:
    
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        raise EnvironmentError(
            "BINANCE_API_KEY and BINANCE_API_SECRET must be set in your .env file."
        )

    logger.debug("Creating Binance Futures Testnet client …")

    client = Client(api_key, api_secret, testnet=True)

    
    client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"

    logger.info("Binance Futures Testnet client ready.")
    return client


def ping_client(client: Client) -> bool:
    """Returns True if the testnet is reachable."""
    try:
        client.futures_ping()
        logger.debug("Testnet ping successful.")
        return True
    except BinanceAPIException as exc:
        logger.error(f"Testnet ping failed: {exc}")
        return False
