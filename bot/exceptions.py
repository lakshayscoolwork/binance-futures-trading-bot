"""Custom exceptions used across the trading bot."""


class BotError(Exception):
    """Base class for all errors raised by the bot."""


class ConfigurationError(BotError):
    """Raised when configuration is missing or invalid."""


class ValidationError(BotError):
    """Raised when user input fails validation."""


class BinanceClientError(BotError):
    """Raised when a request to Binance fails."""


class OrderError(BotError):
    """Raised when an order cannot be placed."""
