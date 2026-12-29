"""Live interaction monitor — read-only status of the authorized account.

Never collects private, unrelated conversations (by design).
"""
from __future__ import annotations

from datetime import datetime

from app.database import crud
from app.database.base import InteractionSessions, InteractionEvents
from sqlalchemy import select


def status_snapshot(db) -> dict:
    account = crud.get_account(db)
    sessions = db.execute(select(InteractionSessions).order_by(InteractionSessions.started_at.desc()).limit(1)).scalars().first()
    last_event = db.execute(select(InteractionEvents).order_by(InteractionEvents.created_at.desc()).limit(1)).scalars().first()
    return {
        "account": {
            "name": account.name if account else None,
            "status": account.status if account else "not_connected",
            "two_step_enabled": account.two_step_enabled if account else False,
            "last_seen_at": account.last_seen_at.isoformat() if account and account.last_seen_at else None,
        },
        "session": {
            "id": sessions.id if sessions else None,
            "status": sessions.status if sessions else None,
            "started_at": sessions.started_at.isoformat() if sessions and sessions.started_at else None,
            "ended_at": sessions.ended_at.isoformat() if sessions and sessions.ended_at else None,
        } if sessions else None,
        "last_event": {
            "event_type": last_event.event_type if last_event else None,
            "created_at": last_event.created_at.isoformat() if last_event else None,
        } if last_event else None,
        "recorded_sessions": len(db.execute(select(InteractionSessions)).scalars().all()),
    }


def connection_status(db) -> str:
    account = crud.get_account(db)
    if not account:
        return "disconnected"
    return account.status


def recent_events(db, limit=20):
    q = select(InteractionEvents).order_by(InteractionEvents.created_at.desc()).limit(limit)
    return list(db.execute(q).scalars().all())
