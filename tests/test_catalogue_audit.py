"""Every catalogue row receives an executed or explicit skipped result."""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sqlalchemy import select

from app.audit.service import AuditService, ProbeResult
from app.database import crud
from app.database.base import AuditProbe, AuditRun, AuditTarget


def test_catalogue_audit_accounts_for_every_command(isolated_db):
    bot = crud.get_or_create_bot(isolated_db, "catalogue-test")
    safe = crud.upsert_command(
        isolated_db, bot.id, "ping", name="ping", original_syntax="ping",
        safety_class="SAFE", arguments_json="[]",
    )
    unknown = crud.upsert_command(
        isolated_db, bot.id, "mystery", name="mystery", original_syntax="mystery",
        safety_class="UNKNOWN", arguments_json="[]",
    )
    destructive = crud.upsert_command(
        isolated_db, bot.id, "delete", name="delete", original_syntax="delete",
        safety_class="DESTRUCTIVE", arguments_json="[]",
    )
    isolated_db.add(AuditTarget(peer_ref="-1001", peer_id=1, title="lab", is_active=True))
    isolated_db.commit()

    class Client:
        async def get_entity(self, ref):
            return SimpleNamespace(id=ref, title="lab")

    service = AuditService(SimpleNamespace(client=Client()))
    service.client = service.account.client
    service.settings.audit_command_delay = 0
    called = []

    async def fake_probe(text, **kwargs):
        called.append(text)
        return ProbeResult(99, text, "OBSERVED", response_text="ok")

    service.probe = fake_probe
    run_id = asyncio.run(service.run_catalogue())

    assert called == ["ping"]
    rows = isolated_db.execute(
        select(AuditProbe).where(AuditProbe.run_id == run_id).order_by(AuditProbe.command_id)
    ).scalars().all()
    # fake executed probe does not persist; skipped rows are persisted with exact reasons.
    assert {row.status for row in rows} == {"UNKNOWN_NOT_APPROVED", "BLOCKED_DESTRUCTIVE"}
    run = isolated_db.get(AuditRun, run_id)
    assert run.total_items == 3
    assert run.completed_items == 3
    assert run.succeeded_items == 1
    assert run.skipped_items == 2
