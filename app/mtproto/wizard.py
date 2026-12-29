"""Terminal-based connection wizard.

Secure by design: the phone number, login code and 2FA password are entered
directly on the operator's terminal (never via the management bot, never via
an untrusted third party, never logged).
"""
from __future__ import annotations

import asyncio
import getpass
import logging
import sys

from app.config import get_settings
from app.mtproto.client import TelegramAccountClient, mask_phone

logger = logging.getLogger(__name__)

_PROMPT_CODE = "Telegram login code: "
_PROMPT_PASSWORD = "Two-step verification password (input hidden): "


def _read_code() -> str:
    return input(_PROMPT_CODE).strip()


def _read_password() -> str:
    try:
        return getpass.getpass(_PROMPT_PASSWORD).strip()
    except Exception:
        # non-interactive fallback: read without echo is best-effort
        return input(_PROMPT_PASSWORD).strip()


async def run_wizard(phone: str | None = None, api_id: int | None = None,
                     api_hash: str | None = None, session_secret: str | None = None) -> bool:
    settings = get_settings()
    api_id = api_id or settings.telegram_api_id
    api_hash = api_hash or settings.telegram_api_hash
    if not api_id or not api_hash:
        print("✗ Missing TELEGRAM_API_ID / TELEGRAM_API_HASH in .env")
        return False
    phone = phone or settings.telegram_phone
    if not phone:
        phone = input("Phone number (international format, e.g. +980000000000): ").strip()
    if not phone:
        print("✗ Phone number is required")
        return False

    secret = session_secret or settings.session_secret
    if not secret:
        print("✗ Missing SESSION_SECRET in .env")
        return False

    client = TelegramAccountClient(api_id, api_hash, phone, secret)
    try:
        success, message = await client.start(_read_code, _read_password)
    except Exception as e:
        logger.warning("wizard failed: %s", e)
        print(f"✗ Connection failed: {e}")
        return False
    if not success:
        print(f"✗ Connection failed: {message}")
        return False

    ciphertext = client.save_to_db(name="main", phone_masked=mask_phone(phone),
                                  two_step=True if message == "authorized" else False)
    print("✓ Connected successfully")
    print(f"  Phone: {mask_phone(phone)}")
    print("  Session saved (encrypted) to database.")
    return True


def run_wizard_sync(phone: str | None = None) -> bool:
    return asyncio.run(run_wizard(phone))


if __name__ == "__main__":
    ok = run_wizard_sync(sys.argv[1] if len(sys.argv) > 1 else None)
    sys.exit(0 if ok else 1)
