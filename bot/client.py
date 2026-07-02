"""Wrapper around the python-binance client for the Futures Testnet."""

import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.config import Config
from bot.exceptions import BinanceClientError
from bot.logger import get_logger

logger = get_logger(__name__)


class BinanceClient:
    """Single entry point for talking to the Binance Futures Testnet."""

    def __init__(self, config: Config) -> None:
        logger.info("Initializing Binance Futures Testnet client")
        try:
            
            self._client = Client(config.api_key, config.api_secret, demo=True)
            logger.info("Binance client initialized successfully")
        except (BinanceAPIException, BinanceRequestException, requests.exceptions.RequestException) as error:
            logger.error("Failed to initialize Binance client: %s", error)
            raise BinanceClientError("Could not initialize Binance client") from error

    def ping(self) -> bool:
        """Check that the Binance API is reachable."""
        logger.info("Pinging Binance Futures Testnet")
        try:
            self._client.futures_ping()
            logger.info("Ping successful: Binance Futures Testnet is reachable")
            return True
        except (BinanceAPIException, BinanceRequestException, requests.exceptions.RequestException) as error:
            logger.error("Ping failed: %s", error)
            raise BinanceClientError("Unable to reach Binance Futures Testnet") from error

    def get_server_time(self) -> int:
        """Return the current Binance server time in milliseconds."""
        logger.info("Requesting server time from Binance")
        try:
            response = self._client.futures_time()
            return response["serverTime"]
        except (BinanceAPIException, BinanceRequestException, requests.exceptions.RequestException) as error:
            logger.error("Failed to fetch server time: %s", error)
            raise BinanceClientError("Could not fetch Binance server time") from error

    def get_client(self) -> Client:
        """Return the underlying python-binance client for order placement."""
        return self._client
