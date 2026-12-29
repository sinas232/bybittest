"""Data-access helpers. Kept intentionally small and testable."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.base import (
    Administrators, TelegramAccounts, ConnectedBots, Commands, CommandArguments,
    CommandTests, InteractionSessions, InteractionEvents, Messages, Keyboards,
    KeyboardRows, KeyboardButtons, Menus, MenuRelationships, MediaFiles,
    SystemLogs, Exports, DatabaseVersion, AuditTarget, AuditRun, AuditProbe,
    MenuCrawlState, MenuCrawlEdge, json_load,
)


# ---- administrators ------------------------------------------------------
def add_administrator(db: Session, telegram_id: int, label: str = "",
                      role: str = "secondary", added_by: int | None = None) -> Administrators:
    existing = db.execute(
        select(Administrators).where(Administrators.telegram_id == telegram_id)
    ).scalar_one_or_none()
    if existing:
        existing.is_active = True
        existing.role = role
        existing.last_seen_at = datetime.utcnow()
        db.commit()
        return existing
    admin = Administrators(
        telegram_id=telegram_id, label=label, role=role, added_by=added_by,
        is_active=True, created_at=datetime.utcnow(),
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


def remove_administrator(db: Session, telegram_id: int) -> bool:
    admin = db.execute(
        select(Administrators).where(Administrators.telegram_id == telegram_id)
    ).scalar_one_or_none()
    if not admin:
        return False
    admin.is_active = False
    db.commit()
    return True


def get_administrator(db: Session, telegram_id: int) -> Administrators | None:
    return db.execute(
        select(Administrators).where(Administrators.telegram_id == telegram_id)
    ).scalar_one_or_none()


def list_administrators(db: Session, active_only: bool = True) -> list[Administrators]:
    q = select(Administrators)
    if active_only:
        q = q.where(Administrators.is_active.is_(True))
    return list(db.execute(q).scalars().all())


# ---- accounts -------------------------------------------------------------
def create_account(db: Session, name: str, phone_masked: str, api_id: int,
                   encrypted_session: str, two_step_enabled: bool = False) -> TelegramAccounts:
    acc = TelegramAccounts(
        name=name, phone_masked=phone_masked, api_id=api_id,
        encrypted_session=encrypted_session,
        encryption_version=1, status="connected",
        two_step_enabled=two_step_enabled,
        last_seen_at=datetime.utcnow(),
    )
    db.add(acc)
    db.commit()
    db.refresh(acc)
    return acc


def get_account(db: Session, account_id: int | None = None) -> TelegramAccounts | None:
    if account_id is not None:
        return db.get(TelegramAccounts, account_id)
    return db.execute(
        select(TelegramAccounts).order_by(TelegramAccounts.created_at.desc())
    ).scalars().first()


def set_account_status(db: Session, account_id: int, status: str) -> None:
    acc = db.get(TelegramAccounts, account_id)
    if acc:
        acc.status = status
        acc.last_seen_at = datetime.utcnow()
        db.commit()


# ---- connected bots / commands -------------------------------------------
def get_or_create_bot(db: Session, username: str, title: str = "") -> ConnectedBots:
    clean = username.lstrip("@").strip().lower()
    bot = db.execute(
        select(ConnectedBots).where(ConnectedBots.bot_username == clean)
    ).scalars().first()
    if bot:
        return bot
    bot = ConnectedBots(bot_username=clean, title=title or clean,
                        last_checked_at=datetime.utcnow())
    db.add(bot)
    db.commit()
    db.refresh(bot)
    return bot


def upsert_command(db: Session, bot_id: int, key: str, **fields) -> Commands:
    existing = db.execute(
        select(Commands).where(Commands.bot_id == bot_id, Commands.command_key == key)
    ).scalar_one_or_none()
    if existing:
        for k, v in fields.items():
            if v is not None:
                setattr(existing, k, v)
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing
    fields["bot_id"] = bot_id
    fields["command_key"] = key
    cmd = Commands(**fields)
    db.add(cmd)
    db.commit()
    db.refresh(cmd)
    return cmd


def list_commands(db: Session, bot_id: int | None = None,
                   category: str | None = None) -> list[Commands]:
    q = select(Commands)
    if bot_id is not None:
        q = q.where(Commands.bot_id == bot_id)
    if category:
        q = q.where(Commands.category == category)
    return list(db.execute(q.order_by(Commands.id)).scalars().all())


def set_command_test_status(db: Session, command_id: int, status: str,
                            error: str = "") -> None:
    cmd = db.get(Commands, command_id)
    if not cmd:
        return
    cmd.test_status = status
    cmd.last_tested_at = datetime.utcnow()
    if error:
        cmd.error_info = error
    db.commit()


def add_test_result(db: Session, command_id: int, result: str,
                    details: dict | None = None, error: str = "",
                    executed_by: int | None = None) -> CommandTests:
    import json
    t = CommandTests(command_id=command_id, result=result,
                    details_json=json.dumps(details or {}, ensure_ascii=False, default=str),
                    error_info=error, executed_by=executed_by)
    db.add(t)
    set_command_test_status(db, command_id, result, error)
    db.commit()
    db.refresh(t)
    return t


# ---- messages / sessions --------------------------------------------------
def create_session(db: Session, account_id: int | None = None) -> InteractionSessions:
    s = InteractionSessions(telegram_account_id=account_id, status="ACTIVE",
                            started_at=datetime.utcnow())
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


def close_session(db: Session, session_id: int, summary: str = "") -> None:
    s = db.get(InteractionSessions, session_id)
    if s:
        s.status = "CLOSED"
        s.ended_at = datetime.utcnow()
        s.summary = summary
        db.commit()


def add_event(db: Session, session_id: int, event_type: str, payload: dict) -> InteractionEvents:
    e = InteractionEvents(session_id=session_id, event_type=event_type,
                           payload_json=__import__("json").dumps(payload or {}, ensure_ascii=False, default=str))
    db.add(e)
    db.commit()
    db.refresh(e)
    return e


def add_message(db: Session, session_id: int | None, source: str, text: str,
                entities: list | None = None, media_type: str = "",
                media_caption: str = "", telegram_message_id: int | None = None,
                chat_id: int | None = None, raw: dict | None = None) -> Messages:
    m = Messages(session_id=session_id, source=source, text=text,
                 entities_json=__import__("json").dumps(entities or [], ensure_ascii=False, default=str),
                 media_type=media_type, media_caption=media_caption,
                 telegram_message_id=telegram_message_id, chat_id=chat_id,
                 raw_json=__import__("json").dumps(raw or {}, ensure_ascii=False, default=str))
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


def list_messages(db: Session, session_id: int | None = None,
                   limit: int = 100) -> list[Messages]:
    q = select(Messages)
    if session_id is not None:
        q = q.where(Messages.session_id == session_id)
    q = q.order_by(Messages.created_at.desc()).limit(limit)
    return list(db.execute(q).scalars().all())


def add_keyboard_structure(db: Session, message_id: int, rows: list[list[dict]]) -> Keyboards:
    kb = Keyboards(message_id=message_id,
                   rows_json=__import__("json").dumps(rows, ensure_ascii=False, default=str),
                   buttons_total=sum(len(r) for r in rows))
    db.add(kb)
    db.commit()
    db.refresh(kb)
    for i, row in enumerate(rows):
        krow = KeyboardRows(keyboard_id=kb.id, row_index=i)
        db.add(krow)
        db.commit()
        db.refresh(krow)
        for j, btn in enumerate(row):
            kb_btn = KeyboardButtons(row_id=krow.id, column_index=j,
                                      text=str(btn.get("text", "")),
                                      button_type=str(btn.get("type", "url")),
                                      data_ref=str(btn.get("data_ref", "")))
            db.add(kb_btn)
        db.commit()
    return kb


# ---- menus ----------------------------------------------------------------
def add_menu_node(db: Session, name: str, parent_id: int | None = None,
                  level: int = 1, order_index: int = 0,
                  keyboard_id: int | None = None) -> Menus:
    node = Menus(name=name, parent_id=parent_id, level=level,
                 order_index=order_index, keyboard_id=keyboard_id)
    db.add(node)
    db.commit()
    db.refresh(node)
    return node


def list_menus(db: Session, parent_id: int | None = None) -> list[Menus]:
    q = select(Menus).order_by(Menus.level, Menus.order_index)
    if parent_id is None:
        q = q.where(Menus.parent_id.is_(None))
    else:
        q = q.where(Menus.parent_id == parent_id)
    return list(db.execute(q).scalars().all())


def add_menu_relationship(db: Session, from_menu_id: int, to_menu_id: int,
                           action_type: str = "navigate", label: str = "") -> MenuRelationships:
    rel = MenuRelationships(from_menu_id=from_menu_id, to_menu_id=to_menu_id,
                            action_type=action_type, label=label)
    db.add(rel)
    db.commit()
    db.refresh(rel)
    return rel


# ---- media / logs / exports -----------------------------------------------
def add_media(db: Session, message_id: int, media_type: str, file_id: str = "",
              size_bytes: int = 0, dimensions: str = "", caption: str = "",
              stored_path: str = "") -> MediaFiles:
    m = MediaFiles(message_id=message_id, media_type=media_type, file_id=file_id,
                   size_bytes=size_bytes, dimensions=dimensions, caption=caption,
                   stored_path=stored_path)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


def list_media(db: Session, limit: int = 100) -> list[MediaFiles]:
    q = select(MediaFiles).order_by(MediaFiles.created_at.desc()).limit(limit)
    return list(db.execute(q).scalars().all())


def log(db: Session, level: str, message: str, source: str = "",
        context: dict | None = None) -> SystemLogs:
    entry = SystemLogs(level=level.upper(), message=message, source=source,
                       context_json=__import__("json").dumps(context or {}, ensure_ascii=False, default=str))
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def list_logs(db: Session, limit: int = 50) -> list[SystemLogs]:
    q = select(SystemLogs).order_by(SystemLogs.created_at.desc()).limit(limit)
    return list(db.execute(q).scalars().all())


def add_export(db: Session, export_type: str, fmt: str, file_path: str,
               size_bytes: int = 0, created_by: int | None = None) -> Exports:
    e = Exports(export_type=export_type, format=fmt, file_path=file_path,
                size_bytes=size_bytes, created_by=created_by)
    db.add(e)
    db.commit()
    db.refresh(e)
    return e


def list_exports(db: Session, limit: int = 50) -> list[Exports]:
    q = select(Exports).order_by(Exports.created_at.desc()).limit(limit)
    return list(db.execute(q).scalars().all())


# ---- stats / version ------------------------------------------------------
def stats(db: Session) -> dict:
    return {
        "administrators": db.execute(select(func.count()).select_from(Administrators)).scalar() or 0,
        "telegram_accounts": db.execute(select(func.count()).select_from(TelegramAccounts)).scalar() or 0,
        "commands": db.execute(select(func.count()).select_from(Commands)).scalar() or 0,
        "command_tests": db.execute(select(func.count()).select_from(CommandTests)).scalar() or 0,
        "messages": db.execute(select(func.count()).select_from(Messages)).scalar() or 0,
        "media": db.execute(select(func.count()).select_from(MediaFiles)).scalar() or 0,
        "menus": db.execute(select(func.count()).select_from(Menus)).scalar() or 0,
        "exports": db.execute(select(func.count()).select_from(Exports)).scalar() or 0,
        "sessions": db.execute(select(func.count()).select_from(InteractionSessions)).scalar() or 0,
        "audit_targets": db.execute(select(func.count()).select_from(AuditTarget)).scalar() or 0,
        "audit_runs": db.execute(select(func.count()).select_from(AuditRun)).scalar() or 0,
        "audit_probes": db.execute(select(func.count()).select_from(AuditProbe)).scalar() or 0,
        "menu_states": db.execute(select(func.count()).select_from(MenuCrawlState)).scalar() or 0,
        "menu_edges": db.execute(select(func.count()).select_from(MenuCrawlEdge)).scalar() or 0,
    }


def ensure_database_version(db: Session, version: str = "1"):
    existing = db.execute(select(DatabaseVersion).limit(1)).scalars().first()
    if not existing:
        db.add(DatabaseVersion(schema_version=version))
        db.commit()


def is_active_admin(db: Session, telegram_id: int) -> bool:
    admin = get_administrator(db, telegram_id)
    return bool(admin and admin.is_active)


def record_admin_seen(db: Session, telegram_id: int) -> None:
    admin = get_administrator(db, telegram_id)
    if admin:
        admin.last_seen_at = datetime.utcnow()
        db.commit()
