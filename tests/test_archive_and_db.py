"""Archive + database CRUD tests."""
from __future__ import annotations

from app.database import crud


def test_archive_message_with_keyboard_and_media(isolated_db):
    snapshot = {
        "text": "hello world 🤖",
        "entities": [{"type": "bold", "offset": 0, "length": 5}],
        "keyboard": {
            "rows": [
                [{"text": "Menu", "type": "url", "data_ref": "https://example.com"}],
                [{"text": "Back", "type": "callback", "data_ref": "[callback]"}],
            ],
            "flat": [],
            "buttons_total": 2,
        },
        "media": {
            "type": "photo", "file_id": 123, "size_bytes": 2048,
            "dimensions": "800x600", "caption": "caption 🤖",
        },
        "message_id": 111,
        "chat_id": 222,
    }
    from app.archive.response import archive_message
    result = archive_message(isolated_db, None, "bot", snapshot)
    assert result["message_id"] is not None

    msg = isolated_db.get(crud.Messages, result["message_id"])
    assert msg.text == "hello world 🤖"
    assert msg.media_type == "photo"
    assert msg.media_caption == "caption 🤖"
    # keyboard rows persisted
    from app.database.base import Keyboards, KeyboardRows, KeyboardButtons
    from sqlalchemy import select
    kbs = isolated_db.execute(select(Keyboards).where(Keyboards.message_id == msg.id)).scalars().all()
    assert len(kbs) == 1
    kb = kbs[0]
    rows = isolated_db.execute(select(KeyboardRows).where(KeyboardRows.keyboard_id == kb.id)).scalars().all()
    assert len(rows) == 2
    btns = isolated_db.execute(select(KeyboardButtons).where(KeyboardButtons.row_id == rows[0].id)).scalars().all()
    assert btns[0].text == "Menu"
    # media persisted
    from app.database.base import MediaFiles
    meds = isolated_db.execute(select(MediaFiles).where(MediaFiles.message_id == msg.id)).scalars().all()
    assert len(meds) == 1
    assert meds[0].media_type == "photo"
    assert meds[0].dimensions == "800x600"


def test_crud_admin_ops(isolated_db):
    admin = crud.add_administrator(isolated_db, 111111, label="a1", role="secondary", added_by=1)
    assert admin.id is not None
    again = crud.add_administrator(isolated_db, 111111, label="a1", role="secondary")
    assert again.id == admin.id  # no duplicate
    assert crud.is_active_admin(isolated_db, 111111) is True
    assert crud.remove_administrator(isolated_db, 111111) is True
    assert crud.is_active_admin(isolated_db, 111111) is False
    assert crud.remove_administrator(isolated_db, 111111) is True  # idempotent-ish


def test_crud_command_uniqueness(isolated_db):
    from app.database.base import Commands
    bot = crud.get_or_create_bot(isolated_db, "test_bot")
    crud.upsert_command(isolated_db, bot.id, "get_joins", name="Getjoins", original_syntax="Getjoins")
    cmd = crud.upsert_command(isolated_db, bot.id, "get_joins", name="Getjoins", original_syntax="Getjoins",
                               persian_description="updated")
    cmds = crud.list_commands(isolated_db, bot.id)
    assert len(cmds) == 1
    assert cmds[0].persian_description == "updated"


def test_stats_and_version(isolated_db):
    from app.database.base import DatabaseVersion
    from sqlalchemy import select
    from app.database.base import Commands
    stats = crud.stats(isolated_db)
    assert "commands" in stats
    crud.ensure_database_version(isolated_db, "1")
    version = isolated_db.execute(select(DatabaseVersion).limit(1)).scalars().first()
    assert version.schema_version == "1"
