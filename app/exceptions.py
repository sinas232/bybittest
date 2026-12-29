"""Application exceptions."""


class AppError(Exception):
    """Base application error."""


class AdminNotAuthorized(AppError):
    """The caller is not a known administrator."""


class NotConfigured(AppError):
    """Required configuration is missing."""


class NotConnected(AppError):
    """The authorized account is not connected."""
