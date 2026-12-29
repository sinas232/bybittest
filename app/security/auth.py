"""Administrator authorization.

The primary admin is the numeric Telegram user id from ADMIN_ID (env).
Additional admins live in the Administrators table and must be added by an
authorized admin. Usernames are NEVER used as an authentication factor.
"""
from __future__ import annotations

from typing import Sequence

from app.config import get_settings
from app.database import crud


def env_admin_ids() -> list[int]:
    return list(get_settings().admin_ids)


def is_authorized(telegram_id: int, db=None) -> bool:
    """Return True if the id is an authorized administrator.

    Checks env config first (fast path), then the database when a session is
    provided and the env list does not cover the id.
    """
    if telegram_id <= 0:
        return False
    env_ids = env_admin_ids()
    if telegram_id in env_ids:
        return True
    if db is not None:
        try:
            return crud.is_active_admin(db, telegram_id)
        except Exception:
            return False
    return False


def record_seen(telegram_id: int, db=None) -> None:
    if db is None:
        return
    try:
        crud.record_admin_seen(db, telegram_id)
    except Exception:
        pass
