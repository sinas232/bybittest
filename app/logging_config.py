"""Structured logging setup (console + rotating file). Never log secrets."""
from __future__ import annotations

import logging
import logging.handlers
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

# Patterns that look like secrets; messages matching these get masked.
_SECRET_PATTERNS = [
    re.compile(r"\b\d{5,}:[A-Za-z0-9_-]{20,}\b"),       # Bot API token
    re.compile(r"\b[0-9a-f]{32}\b"),                    # Telegram API hash (64 hex? 32)
    re.compile(r"\b[0-9a-zA-Z+/=]{40,}\b"),             # session blobs / long secrets
    re.compile(r"(?i)(password|passwd|api[_-]?hash|bot[_-]?token|session[_-]?secret)\s*[=:]\s*\S+"),
]


def _mask(message: str) -> str:
    out = message
    for pattern in _SECRET_PATTERNS:
        out = pattern.sub("[REDACTED]", out)
    return out


class SecretFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            msg = record.getMessage()
        except Exception:
            return True
        # Only rewrite when a secret pattern is actually present
        if any(p.search(msg) for p in _SECRET_PATTERNS):
            record.msg = _mask(msg)
            record.args = ()
        return True


def setup_logging(level: str = "INFO", log_file: Path | None = None) -> None:
    root = logging.getLogger()
    root.setLevel(level.upper())
    for handler in list(root.handlers):
        root.removeHandler(handler)

    console = logging.StreamHandler()
    console.setLevel(level.upper())
    console.setFormatter(logging.Formatter(_LOG_FORMAT))
    console.addFilter(SecretFilter())
    root.addHandler(console)

    if log_file is None:
        log_file = PROJECT_ROOT / "logs" / "app.log"
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        file_handler.setLevel(level.upper())
        file_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
        file_handler.addFilter(SecretFilter())
        root.addHandler(file_handler)
    except Exception:
        pass  # logging must never crash the app
