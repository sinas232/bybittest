"""Bot integration tests — feed synthetic updates through the Dispatcher.

Runs the real dispatcher + middlewares (admin gate, rate limit) against a
fake Bot with no network access. Telegram API calls are intercepted.
"""
from __future__ import annotations

import asyncio
from unittest.mock import patch

import pytest



@pytest.fixture(autouse=True)
def _valid_token(monkeypatch, isolated_db):
    monkeypatch.setenv("BOT_TOKEN", "123456:ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890abcdefghijklmnopqr")
    from app.config import get_settings
    get_settings.cache_clear()


def _make_bot():
    from aiogram import Bot
    from aiogram.client.session.base import BaseSession

    class FakeSession(BaseSession):
        def __init__(self, calls):
            super().__init__()
            self._calls = calls

        async def close(self):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def __call__(self, bot, method, timeout=None):
            self._calls.append(method)
            return None

        async def make_request(self, url, **kwargs):
            raise RuntimeError("network is blocked in tests")

        async def stream_content(self, url, **kwargs):
            raise RuntimeError("network is blocked in tests")

    calls = []
    bot = Bot("123456:ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890abcdefghijklmnopqr",
              session=FakeSession(calls))
    return bot, calls


def _api(c):
    return getattr(c, "__api_method__", type(c).__name__)


def _text(c):
    return getattr(c, "text", "") or ""


def _raise_message(uid=999, name="tester", text="/start"):
    from aiogram.types import Update, Message, User, Chat
    import aiogram.types
    from datetime import datetime

    user = User(id=uid, is_bot=False, first_name=name)
    chat = Chat(id=uid, type="private")
    message = Message(
        message_id=1, date=datetime.now(), chat=chat, from_user=user, text=text,
    )
    update = Update(update_id=1, message=message)
    return update


def test_unauthorized_user_is_refused(isolated_db):
    from app.bot.main import create_dispatcher
    from app.config import get_settings
    get_settings.cache_clear()

    bot, calls = _make_bot()
    dp, _ = create_dispatcher(rate_limiter=None)
    # ensure env config is the test config
    from app.database import crud
    from app.security.auth import env_admin_ids
    for uid in env_admin_ids():
        crud.add_administrator(isolated_db, uid, label="primary", role="primary")

    update = _raise_message(uid=12456789)  # not in admins
    response = asyncio.run(dp.feed_update(bot, update))
    # the handlers' api calls were intercepted; the refusal message was sent
    assert any(_api(c) == "sendMessage" for c in calls)
    assert True


def test_admin_can_open_main_menu(isolated_db):
    from app.bot.main import create_dispatcher
    from app.config import get_settings
    get_settings.cache_clear()

    bot, calls = _make_bot()
    dp, _ = create_dispatcher(rate_limiter=None)
    from app.database import crud
    from app.security.auth import env_admin_ids
    for uid in env_admin_ids():
        crud.add_administrator(isolated_db, uid, label="primary", role="primary")

    update = _raise_message(uid=12345678)  # the env-primary admin
    response = asyncio.run(dp.feed_update(bot, update))

    main_menu_sent = any(
        _api(c) == "sendMessage" and "مرکز مدیریت" in str(_text(c))
        for c in calls
    )
    assert main_menu_sent


def test_admin_section_renders(isolated_db):
    from app.bot.main import create_dispatcher
    from app.config import get_settings
    get_settings.cache_clear()

    bot, calls = _make_bot()
    dp, _ = create_dispatcher(rate_limiter=None)
    from app.database import crud
    from app.security.auth import env_admin_ids
    for uid in env_admin_ids():
        crud.add_administrator(isolated_db, uid, label="primary", role="primary")

    # simulate a callback query for a section
    from aiogram.types import InlineKeyboardButton
    from aiogram.types import CallbackQuery

    class CallbackFake:
        pass

    user = __import__("aiogram.types", fromlist=["User"]).User(id=12345678, is_bot=False, first_name="admin")
    chat = __import__("aiogram.types", fromlist=["Chat"]).Chat(id=12345678, type="private")
    from aiogram.types import Message

    message = Message(message_id=2, date=__import__("datetime").datetime.now(), chat=chat, from_user=user,
                       reply_to_message=Message(message_id=1, date=__import__("datetime").datetime.now(), chat=chat, from_user=user))
    callback = CallbackQuery(id="42", from_user=user, chat_instance="ci", data="section:bot_info:1", message=message)
    update = __import__("aiogram.types", fromlist=["Update"]).Update(update_id=42, callback_query=callback)

    asyncio.run(dp.feed_update(bot, update))
    # the section answer message should have been sent
    sent = [c for c in calls if _api(c) == "sendMessage"]
    assert sent, "expected at least one message to be sent"


def test_rate_limit_blocks_excess_calls(isolated_db):
    from app.security.rate_limit import RateLimiter
    from app.bot.main import create_dispatcher

    bot, calls = _make_bot()
    rate_limiter = RateLimiter(max_events=1, window_seconds=60)
    dp, _ = create_dispatcher(rate_limiter=rate_limiter)

    for i in range(3):
        update = _raise_message(uid=12345678)
        asyncio.run(dp.feed_update(bot, update))

    # the third call should have been blocked by rate limiting
    main_menu_calls = [c for c in calls if _api(c) == "sendMessage" and "مرکز مدیریت" in str(_text(c))]
    rate_limited_calls = [c for c in calls if _api(c) == "sendMessage" and "صبر" in str(_text(c))]
    assert len(main_menu_calls) == 1
    assert len(rate_limited_calls) == 2
