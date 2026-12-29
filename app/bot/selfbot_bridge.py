"""Bridge: management bot → the authorized group self-bot (same process).

The management bot does NOT log the user in interactively. The account is
authorized once via `python -m app.selfbot` (which stores the encrypted
session in the database). From then on this module restores the session
and starts the background runner.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Optional

from app.selfbot.runner import SelfbotRunner

logger = logging.getLogger(__name__)

_runner: Optional[SelfbotRunner] = None
_task: Optional[asyncio.Task] = None


def get_runner() -> Optional[SelfbotRunner]:
    return _runner


def is_running() -> bool:
    return _runner is not None and _task is not None and not _task.done()


def catalogue_snapshot() -> str:
    from app.selfbot.commands import stats
    s = stats()
    return (f"📊 کاتالوگ: {s['total']} دستور\n"
            f"✅ ایمن: {s['safe']} | 🛡 پوینده: {s['gated']} | ⛔ حذف‌شده: {s['excluded']}\n"
            "تمام دستورات: مستند عمومی AroxSelf — پست ۶۳ تا آخرین پست")


async def start_selfbot() -> bool:
    """Restore the session and start the runner in the background.

    Returns True if the self-bot started (or is already running).
    """
    global _runner, _task
    if _runner is not None:
        return True
    try:
        from app.database.session import get_session
        from app.database import crud
        with get_session() as db:
            acc = crud.get_account(db)
            has_session = bool(acc and acc.encrypted_session)
        if not has_session:
            logger.info("no session stored — run `python -m app.selfbot` once to authorize the account")
            return False
        runner = SelfbotRunner(fa=True)
        ok = await runner.setup()
        if not ok:
            return False
        _runner = runner
        _task = asyncio.create_task(runner.run())
        return True
    except Exception:
        logger.exception("selfbot setup failed")
        return False


async def stop_selfbot() -> None:
    global _runner, _task
    if _task is not None:
        _task.cancel()
        try:
            await _task
        except asyncio.CancelledError:
            pass
        except Exception:
            pass
    _task = None
    if _runner is not None and _runner.client is not None:
        try:
            await _runner.account_client.disconnect()
        except Exception:
            pass
    _runner = None


async def run_selfbot_command(text: str) -> str:
    """Execute a command via the runner and return its result text (already sent to the group)."""
    runner = _runner
    if runner is None:
        return ("⚠️ خودبات فعال نیست."
                "\nبرای فعال‌سازی: `python -m app.selfbot` را اجرا کنید تا حساب احراز شود،"
                " سپس مجدداً راه‌اندازی کنید.")
    try:
        return await runner.execute(text, event=None)
    except Exception as e:
        logger.exception("run_selfbot_command failed: %s", e)
        return f"⚠️ خطا در اجرای دستور: {e}"
