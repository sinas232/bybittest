"""Response archive — stores the original message snapshots.

The archive preserves the ORIGINAL message data (text, entities, keyboard
layout, media metadata) so the admin can inspect and re-export it.
What is stored is the original MTProto data, not a fabricated copy.
"""
from __future__ import annotations

import logging

from app.database import crud

logger = logging.getLogger(__name__)


def archive_message(db, session_id, source: str, snapshot: dict) -> dict:
    """Persist a message snapshot (text, entities, keyboard, media)."""
    media = snapshot.get("media")
    media_type = ""
    media_caption = ""
    if media:
        media_type = media.get("type", "other")
        media_caption = media.get("caption", "")
    msg = crud.add_message(
        db, session_id, source=source,
        text=snapshot.get("text", ""),
        entities=snapshot.get("entities", []),
        media_type=media_type,
        media_caption=media_caption,
        telegram_message_id=snapshot.get("message_id"),
        chat_id=snapshot.get("chat_id"),
        raw=snapshot,
    )

    keyboard_rows = snapshot.get("keyboard", {}).get("rows", [])
    if keyboard_rows:
        rows_for_db = []
        for row in keyboard_rows:
            rows_for_db.append([{
                "text": b.get("text", ""),
                "type": b.get("type", "url"),
                "data_ref": b.get("data_ref", ""),
            } for b in row])
        crud.add_keyboard_structure(db, msg.id, rows_for_db)

    if media:
        crud.add_media(
            db, msg.id, media_type=media.get("type", "other"),
            file_id=media.get("file_id", "") or "",
            size_bytes=media.get("size_bytes", 0) or 0,
            dimensions=media.get("dimensions", "") or "",
            caption=media.get("caption", "") or "",
            stored_path=media.get("stored_path", "") or "",
        )

    return {
        "message_id": msg.id,
        "rows_stored": len(keyboard_rows),
        "media": bool(media),
    }


def list_archived(db, session_id: int | None = None, limit: int = 50):
    return crud.list_messages(db, session_id=session_id, limit=limit)
