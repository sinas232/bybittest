"""SQLAlchemy ORM models.

Design notes:
- SQLite (dev) and PostgreSQL (production) are both supported.
- All timestamps are naive UTC.
- JSON columns hold structured, queryable payloads (entities, keyboards,
  arguments, exports).
- Unique constraints + indexes are declared explicitly.
"""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Integer, String, Text, DateTime, Boolean, ForeignKey, Index,
    UniqueConstraint, func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.utcnow()


class Base(DeclarativeBase):
    pass


def json_load(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return None


def json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


class Administrators(Base):
    __tablename__ = "administrators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    label: Mapped[str] = mapped_column(String(128), default="")
    role: Mapped[str] = mapped_column(String(32), default="primary")  # primary|secondary|viewer
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    added_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class TelegramAccounts(Base):
    __tablename__ = "telegram_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128), default="main")
    phone_masked: Mapped[str] = mapped_column(String(64), default="")
    api_id: Mapped[int] = mapped_column(Integer, default=0)
    # AES/Fernet ciphertext of the Telethon session (never plaintext)
    encrypted_session: Mapped[str] = mapped_column(Text, default="")
    encryption_version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(32), default="disconnected")
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # masked 2FA state indicator — NEVER store the password itself
    two_step_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ConnectedBots(Base):
    __tablename__ = "connected_bots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bot_username: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(256), default="")
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    commands: Mapped[list["Commands"]] = relationship(
        back_populates="bot", cascade="all, delete-orphan"
    )


class Commands(Base):
    __tablename__ = "commands"
    __table_args__ = (
        UniqueConstraint("bot_id", "command_key", name="uq_commands_bot_key"),
        Index("ix_commands_bot_id", "bot_id"),
        Index("ix_commands_category", "category"),
        Index("ix_commands_test_status", "test_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bot_id: Mapped[int] = mapped_column(ForeignKey("connected_bots.id"), nullable=False)
    command_key: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    original_syntax: Mapped[str] = mapped_column(String(256), default="")
    persian_description: Mapped[str] = mapped_column(Text, default="")
    english_description: Mapped[str] = mapped_column(Text, default="")
    arguments_json: Mapped[str] = mapped_column(Text, default="[]")
    category: Mapped[str] = mapped_column(String(64), default="Other")
    expected_behavior: Mapped[str] = mapped_column(Text, default="")
    actual_behavior: Mapped[str] = mapped_column(Text, default="")
    expected_response: Mapped[str] = mapped_column(Text, default="")
    actual_response: Mapped[str] = mapped_column(Text, default="")
    required_permissions: Mapped[str] = mapped_column(Text, default="")
    safety_class: Mapped[str] = mapped_column(String(32), default="UNKNOWN")
    test_status: Mapped[str] = mapped_column(String(32), default="NOT_TESTED")
    last_tested_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    error_info: Mapped[str] = mapped_column(Text, default="")
    evidence: Mapped[str] = mapped_column(Text, default="")
    source_post_id: Mapped[str] = mapped_column(String(64), default="")
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    bot: Mapped["ConnectedBots"] = relationship(back_populates="commands")
    tests: Mapped[list["CommandTests"]] = relationship(
        back_populates="command", cascade="all, delete-orphan"
    )
    argument_rows: Mapped[list["CommandArguments"]] = relationship(
        back_populates="command", cascade="all, delete-orphan"
    )

    @property
    def arguments_list(self):
        return json_load(self.arguments_json) or []


class CommandArguments(Base):
    __tablename__ = "command_arguments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    command_id: Mapped[int] = mapped_column(ForeignKey("commands.id"), nullable=False)
    arg_name: Mapped[str] = mapped_column(String(64), default="")
    required: Mapped[bool] = mapped_column(Boolean, default=True)
    description: Mapped[str] = mapped_column(String(256), default="")

    command: Mapped["Commands"] = relationship(back_populates="argument_rows")


class CommandTests(Base):
    __tablename__ = "command_tests"
    __table_args__ = (Index("ix_command_tests_command_id", "command_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    command_id: Mapped[int] = mapped_column(ForeignKey("commands.id"), nullable=False)
    result: Mapped[str] = mapped_column(String(32), default="NOT_RUN")
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    error_info: Mapped[str] = mapped_column(Text, default="")
    executed_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    command: Mapped["Commands"] = relationship(back_populates="tests")


class InteractionSessions(Base):
    __tablename__ = "interaction_sessions"
    __table_args__ = (Index("ix_interaction_sessions_account", "telegram_account_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_account_id: Mapped[int | None] = mapped_column(
        ForeignKey("telegram_accounts.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    summary: Mapped[str] = mapped_column(Text, default="")

    events: Mapped[list["InteractionEvents"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    messages: Mapped[list["Messages"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )


class InteractionEvents(Base):
    __tablename__ = "interaction_events"
    __table_args__ = (Index("ix_interaction_events_session", "session_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("interaction_sessions.id"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), default="")
    payload_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    session: Mapped["InteractionSessions"] = relationship(back_populates="events")


class Messages(Base):
    __tablename__ = "messages"
    __table_args__ = (
        Index("ix_messages_session_id", "session_id"),
        Index("ix_messages_source", "source"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int | None] = mapped_column(
        ForeignKey("interaction_sessions.id"), nullable=True
    )
    source: Mapped[str] = mapped_column(String(16), default="bot")  # bot|user|admin
    telegram_message_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    chat_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    text: Mapped[str] = mapped_column(Text, default="")
    entities_json: Mapped[str] = mapped_column(Text, default="[]")
    media_type: Mapped[str] = mapped_column(String(32), default="")
    media_caption: Mapped[str] = mapped_column(Text, default="")
    raw_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    session: Mapped["InteractionSessions | None"] = relationship(back_populates="messages")
    keyboards: Mapped[list["Keyboards"]] = relationship(
        back_populates="message", cascade="all, delete-orphan"
    )


class Keyboards(Base):
    __tablename__ = "keyboards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    message_id: Mapped[int] = mapped_column(ForeignKey("messages.id"), nullable=False)
    rows_json: Mapped[str] = mapped_column(Text, default="[]")
    buttons_total: Mapped[int] = mapped_column(Integer, default=0)

    message: Mapped["Messages"] = relationship(back_populates="keyboards")
    rows: Mapped[list["KeyboardRows"]] = relationship(
        back_populates="keyboard", cascade="all, delete-orphan"
    )


class KeyboardRows(Base):
    __tablename__ = "keyboard_rows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    keyboard_id: Mapped[int] = mapped_column(ForeignKey("keyboards.id"), nullable=False)
    row_index: Mapped[int] = mapped_column(Integer, default=0)

    keyboard: Mapped["Keyboards"] = relationship(back_populates="rows")
    buttons: Mapped[list["KeyboardButtons"]] = relationship(
        back_populates="row", cascade="all, delete-orphan", order_by="KeyboardButtons.column_index"
    )


class KeyboardButtons(Base):
    __tablename__ = "keyboard_buttons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    row_id: Mapped[int] = mapped_column(ForeignKey("keyboard_rows.id"), nullable=False)
    column_index: Mapped[int] = mapped_column(Integer, default=0)
    text: Mapped[str] = mapped_column(String(256), default="")
    button_type: Mapped[str] = mapped_column(String(32), default="url")  # url|callback|switch_inline|webapp|userbot|other
    data_ref: Mapped[str] = mapped_column(String(512), default="")

    row: Mapped["KeyboardRows"] = relationship(back_populates="buttons")


class Menus(Base):
    __tablename__ = "menus"
    __table_args__ = (Index("ix_menus_parent", "parent_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(256), default="")
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("menus.id"), nullable=True)
    level: Mapped[int] = mapped_column(Integer, default=1)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    keyboard_id: Mapped[int | None] = mapped_column(
        ForeignKey("keyboards.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    parent: Mapped["Menus | None"] = relationship(
        remote_side=[id], back_populates="children"
    )
    children: Mapped[list["Menus"]] = relationship(
        back_populates="parent", cascade="all, delete-orphan",
        order_by="Menus.order_index"
    )


class MenuRelationships(Base):
    __tablename__ = "menu_relationships"
    __table_args__ = (Index("ix_menu_relationships_from", "from_menu_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    from_menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False)
    to_menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id"), nullable=False)
    action_type: Mapped[str] = mapped_column(String(64), default="navigate")
    label: Mapped[str] = mapped_column(String(256), default="")


class MediaFiles(Base):
    __tablename__ = "media_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    message_id: Mapped[int] = mapped_column(ForeignKey("messages.id"), nullable=False)
    media_type: Mapped[str] = mapped_column(String(32), default="")
    file_id: Mapped[str] = mapped_column(String(256), default="")
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    dimensions: Mapped[str] = mapped_column(String(64), default="")
    caption: Mapped[str] = mapped_column(Text, default="")
    stored_path: Mapped[str] = mapped_column(String(512), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class SystemLogs(Base):
    __tablename__ = "system_logs"
    __table_args__ = (Index("ix_system_logs_created", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    level: Mapped[str] = mapped_column(String(16), default="INFO")
    message: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(64), default="")
    context_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Exports(Base):
    __tablename__ = "exports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    export_type: Mapped[str] = mapped_column(String(32), default="zip")
    format: Mapped[str] = mapped_column(String(16), default="zip")
    file_path: Mapped[str] = mapped_column(String(512), default="")
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    created_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class DatabaseVersion(Base):
    __tablename__ = "database_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    schema_version: Mapped[str] = mapped_column(String(32), default="1")
    applied_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class AuditTarget(Base):
    """The one group in which the connected account's existing selfbot is observed.

    ``peer_ref`` is a Telegram username, numeric id or invite link.  It is not
    a credential.  The controller never installs a second selfbot in this
    group; it only sends probes and records what the already-attached service
    does to those messages.
    """

    __tablename__ = "audit_targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    peer_ref: Mapped[str] = mapped_column(String(512), nullable=False)
    peer_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(256), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class AuditRun(Base):
    """One reproducible channel scan or live command-probing run."""

    __tablename__ = "audit_runs"
    __table_args__ = (Index("ix_audit_runs_status", "status"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_type: Mapped[str] = mapped_column(String(32), default="probe")  # channel_scan|probe
    status: Mapped[str] = mapped_column(String(32), default="PENDING")
    target_id: Mapped[int | None] = mapped_column(ForeignKey("audit_targets.id"), nullable=True)
    requested_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_items: Mapped[int] = mapped_column(Integer, default=0)
    completed_items: Mapped[int] = mapped_column(Integer, default=0)
    succeeded_items: Mapped[int] = mapped_column(Integer, default=0)
    failed_items: Mapped[int] = mapped_column(Integer, default=0)
    skipped_items: Mapped[int] = mapped_column(Integer, default=0)
    options_json: Mapped[str] = mapped_column(Text, default="{}")
    summary_json: Mapped[str] = mapped_column(Text, default="{}")
    error_info: Mapped[str] = mapped_column(Text, default="")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    probes: Mapped[list["AuditProbe"]] = relationship(
        back_populates="run", cascade="all, delete-orphan"
    )


class AuditProbe(Base):
    """Exact evidence for one command sent by the connected user account."""

    __tablename__ = "audit_probes"
    __table_args__ = (
        Index("ix_audit_probes_run", "run_id"),
        Index("ix_audit_probes_command", "command_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    command_id: Mapped[int | None] = mapped_column(ForeignKey("commands.id"), nullable=True)
    command_text: Mapped[str] = mapped_column(Text, nullable=False)
    safety_class: Mapped[str] = mapped_column(String(32), default="UNKNOWN")
    status: Mapped[str] = mapped_column(String(32), default="PENDING")
    sent_message_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    response_text: Mapped[str] = mapped_column(Text, default="")
    snapshots_json: Mapped[str] = mapped_column(Text, default="[]")
    error_info: Mapped[str] = mapped_column(Text, default="")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    run: Mapped["AuditRun"] = relationship(back_populates="probes")


class MenuCrawlState(Base):
    """One unique menu/page observed while recursively clicking callbacks."""

    __tablename__ = "menu_crawl_states"
    __table_args__ = (
        UniqueConstraint("run_id", "state_key", name="uq_menu_crawl_run_state"),
        Index("ix_menu_crawl_states_run", "run_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    state_key: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(256), default="")
    text: Mapped[str] = mapped_column(Text, default="")
    depth: Mapped[int] = mapped_column(Integer, default=0)
    path_json: Mapped[str] = mapped_column(Text, default="[]")
    snapshot_json: Mapped[str] = mapped_column(Text, default="{}")
    buttons_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class MenuCrawlEdge(Base):
    """A button and the state it opens (or why it was not auto-clicked)."""

    __tablename__ = "menu_crawl_edges"
    __table_args__ = (Index("ix_menu_crawl_edges_run", "run_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("audit_runs.id"), nullable=False)
    from_state_id: Mapped[int] = mapped_column(ForeignKey("menu_crawl_states.id"), nullable=False)
    to_state_id: Mapped[int | None] = mapped_column(ForeignKey("menu_crawl_states.id"), nullable=True)
    row_index: Mapped[int] = mapped_column(Integer, default=0)
    column_index: Mapped[int] = mapped_column(Integer, default=0)
    label: Mapped[str] = mapped_column(String(256), default="")
    button_type: Mapped[str] = mapped_column(String(32), default="other")
    data_ref: Mapped[str] = mapped_column(String(512), default="")
    status: Mapped[str] = mapped_column(String(32), default="DISCOVERED")
    error_info: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class ChannelPublication(Base):
    """One row per @AroxSelf channel publication (post).

    This is the historical timeline: every command-bearing post recorded with
    its real date, version, features and source link. Honestly marked — rows
    here are REAL publications observed in this project's fetches, never
    fabricated.
    """

    __tablename__ = "channel_publications"
    __table_args__ = (
        UniqueConstraint("post_id", name="uq_channel_publications_post_id"),
        Index("ix_channel_publications_published_at", "published_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    post_id: Mapped[str] = mapped_column(String(32), nullable=False)  # t.me/<channel>/<id>
    channel: Mapped[str] = mapped_column(String(64), default="AroxSelf")
    published_at: Mapped[str] = mapped_column(String(32), default="")  # original-date string, e.g. "February 20"
    published_date_iso: Mapped[str] = mapped_column(String(20), default="")  # YYYY-MM-DD (best-effort, may be partial)
    category: Mapped[str] = mapped_column(String(32), default="text")  # text|video|poll|image|other
    text: Mapped[str] = mapped_column(Text, default="")
    version: Mapped[str] = mapped_column(String(32), default="")  # release version mentioned, e.g. "12.12.0"
    is_update: Mapped[bool] = mapped_column(Boolean, default=False)
    features_json: Mapped[str] = mapped_column(Text, default="[]")  # JSON list of short feature strings
    links_json: Mapped[str] = mapped_column(Text, default="[]")  # JSON list of URLs found in the post
    source_url: Mapped[str] = mapped_column(String(256), default="")
    verified: Mapped[bool] = mapped_column(Boolean, default=False)  # True = fetched & recorded by this project
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    commands: Mapped[list["PublicationCommand"]] = relationship(
        back_populates="publication", cascade="all, delete-orphan"
    )


class PublicationCommand(Base):
    """Publication → command join (many-to-many, ordered list of keys)."""

    __tablename__ = "publication_commands"
    __table_args__ = (Index("ix_publication_commands_publication_id", "publication_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    publication_id: Mapped[int] = mapped_column(ForeignKey("channel_publications.id"), nullable=False)
    command_key: Mapped[str] = mapped_column(String(64), nullable=False)
    role: Mapped[str] = mapped_column(String(16), default="new")  # new|changed|doc
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    publication: Mapped["ChannelPublication"] = relationship(back_populates="commands")


class HistoricalVersion(Base):
    """Release-version timeline of the AroxSelf self-bot.

    Only versions the channel itself actually announced are recorded —
    nothing is invented.
    """

    __tablename__ = "historical_versions"
    __table_args__ = (UniqueConstraint("version", name="uq_historical_versions_version"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    first_seen_publication_id: Mapped[int | None] = mapped_column(
        ForeignKey("channel_publications.id"), nullable=True
    )
    first_seen_date: Mapped[str] = mapped_column(String(32), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class SourceReference(Base):
    """Bibliography / source registry for the replication documentation."""

    __tablename__ = "source_references"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(256), default="")
    url: Mapped[str] = mapped_column(String(512), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), default="channel")  # channel|post|docs|release
    post_id: Mapped[str] = mapped_column(String(32), default="")
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
