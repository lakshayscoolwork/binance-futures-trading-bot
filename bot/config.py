"""Loads application configuration from environment variables."""

import os

from dotenv import load_dotenv

from bot.exceptions import ConfigurationError


class Config:
    """Holds the settings needed for the application."""

    def __init__(self) -> None:
        load_dotenv()

        self.api_key: str = self._get_required("BINANCE_API_KEY")
        self.api_secret: str = self._get_required("BINANCE_API_SECRET")

    @staticmethod
    def _get_required(name: str) -> str:
        """Return a required environment variable."""
        value = os.getenv(name)

        if value is None or not value.strip():
            raise ConfigurationError(
                f"Missing required environment variable: {name}"
            )

        return value.strip()