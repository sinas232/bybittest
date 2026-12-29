"""Optional internal API (FastAPI) — health, status, stats, monitor."""
from __future__ import annotations

from fastapi import FastAPI

from app.config import get_settings
from app.database import crud
from app.database.session import get_session, init_db
from app.monitoring import monitor

settings = get_settings()

app = FastAPI(title="Telegram Manager", version="1.0.0")


@app.on_event("startup")
async def _startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": "telegram-manager"}


@app.get("/status")
def status():
    with get_session() as db:
        return monitor.status_snapshot(db)


@app.get("/stats")
def stats():
    with get_session() as db:
        return crud.stats(db)


@app.get("/admins")
def admins():
    with get_session() as db:
        return [{"id": a.id, "telegram_id": a.telegram_id, "role": a.role,
                 "is_active": a.is_active} for a in crud.list_administrators(db)]
