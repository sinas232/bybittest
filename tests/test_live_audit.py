"""Live-audit engine tests use a fake MTProto client; no Telegram traffic."""
from __future__ import annotations

import asyncio
from datetime import datetime
from types import SimpleNamespace

from sqlalchemy import select

from app.audit.service import AuditService, command_text_for
from app.database import crud
from app.database.base import AuditProbe, AuditRun, AuditTarget


def _message(mid: int, text: str, *, edited=False, reply_to=None):
    return SimpleNamespace(
        id=mid,
        message=text,
        text=text,
        entities=[],
        buttons=[],
        media=None,
        reactions=None,
        sender_id=10,
        chat_id=99,
        date=datetime(2026, 1, 1),
        edit_date=datetime(2026, 1, 1, 0, 0, 1) if edited else None,
        reply_to_msg_id=reply_to,
    )


class FakeClient:
    def __init__(self):
        self.sent = _message(100, "panel")
        self.polls = 0

    async def send_message(self, peer, text):
        self.sent = _message(100, text)
        return self.sent

    async def get_messages(self, peer, **kwargs):
        if "ids" in kwargs:
            self.polls += 1
            if self.polls >= 2:
                return _message(100, "پنل واقعی", edited=True)
            return self.sent
        if self.polls >= 2:
            return [_message(101, "جزئیات", reply_to=100)]
        return []


class FakeAccount:
    def __init__(self):
        self.client = FakeClient()

    async def disconnect(self):
        pass


def test_peer_resolution_is_cached_to_avoid_flood_wait(isolated_db):
    class Client:
        def __init__(self):
            self.calls = 0

        async def get_entity(self, ref):
            self.calls += 1
            return SimpleNamespace(id=int(ref), title="lab")

    account = SimpleNamespace(client=Client())
    service = AuditService(account)
    service.client = account.client
    first = asyncio.run(service.resolve_peer("123"))
    second = asyncio.run(service.resolve_peer("123"))
    assert first is second
    assert account.client.calls == 1


def test_target_rejects_read_only_documentation_channel(isolated_db):
    service = AuditService(FakeAccount())
    service.client = service.account.client

    async def resolve(_ref):
        return SimpleNamespace(
            id=1065759622, title="AroxSelf", broadcast=True, megagroup=False,
        )

    service.resolve_peer = resolve
    import pytest
    with pytest.raises(ValueError, match="کانال فقط‌خواندنی"):
        asyncio.run(service.set_target("https://t.me/AroxSelf"))


def test_target_accepts_writable_group(isolated_db):
    service = AuditService(FakeAccount())
    service.client = service.account.client

    async def resolve(_ref):
        # type name includes Chat, matching a basic Telegram group.
        class Chat:
            id = 99
            title = "lab"
            broadcast = False
            megagroup = False
        return Chat()

    service.resolve_peer = resolve
    info = asyncio.run(service.set_target("-10099"))
    assert info.peer_id == 99
    target = isolated_db.execute(
        select(AuditTarget).where(AuditTarget.is_active.is_(True))
    ).scalar_one()
    assert target.title == "lab"


def test_command_text_for_never_guesses_required_arguments(isolated_db):
    bot = crud.get_or_create_bot(isolated_db, "auditbot")
    safe = crud.upsert_command(
        isolated_db, bot.id, "ping", name="ping", original_syntax="ping",
        safety_class="SAFE", arguments_json="[]",
    )
    required = crud.upsert_command(
        isolated_db, bot.id, "say", name="say", original_syntax="say <text>",
        safety_class="SAFE", arguments_json='[{"name":"text","required":true}]',
    )
    assert command_text_for(safe) == "ping"
    assert command_text_for(required) is None


def test_probe_archives_edit_and_reply(isolated_db):
    isolated_db.add(AuditTarget(
        peer_ref="-10099", peer_id=99, title="lab", is_active=True,
    ))
    isolated_db.commit()

    service = AuditService(FakeAccount())
    service.client = service.account.client
    service.settings.audit_poll_interval = 0.01

    async def resolve(_ref):
        return SimpleNamespace(id=99, title="lab")

    service.resolve_peer = resolve
    result = asyncio.run(service.probe("panel", safety_class="MANUAL", observe_seconds=0.12))

    assert result.status == "OBSERVED"
    assert "پنل واقعی" in result.response_text
    assert "جزئیات" in result.response_text
    assert len(result.snapshots) >= 3

    probe = isolated_db.execute(select(AuditProbe).where(AuditProbe.id == result.probe_id)).scalar_one()
    run = isolated_db.get(AuditRun, probe.run_id)
    assert probe.sent_message_id == 100
    assert probe.status == "OBSERVED"
    assert run.status == "COMPLETED"
