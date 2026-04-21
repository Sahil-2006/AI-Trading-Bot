class BotError(Exception):
    """Base exception for the trading bot."""


class ConfigError(BotError):
    """Raised for missing or invalid application configuration."""


class ValidationError(BotError):
    """Raised for invalid user input."""


class ApiError(BotError):
    """Raised when Binance API returns an error response."""


class NetworkError(BotError):
    """Raised for transport-layer communication issues."""
