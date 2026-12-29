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
