"""Discovery collector — coordinator.

Two modes:
  - collect_from_text(): pure, synchronous, works on posts' text (used for
    seeding and tests).
  - collect_live(): async, connects via Telethon, fetches the target bot's
    public messages and extracts commands (requires an authorized account).
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from app.database import crud
from app.database.session import get_session
from app.discovery.catalogue import get_catalogue_entries
from app.discovery.extractor import extract_commands_from_text, merge_records

logger = logging.getLogger(__name__)


@dataclass
class DiscoveryReport:
    bot_username: str
    source: str
    commands_found: int
    commands_stored: int
    notes: list


def catalogue_entries():
    """The curated, public-documented commands (documentation only)."""
    return get_catalogue_entries()


def collect_from_text(text: str, source_post_id: str = ""):
    """Extract command records from a post's text (no Telegram needed)."""
    return extract_commands_from_text(text, source_post_id)


def seed_database(db=None) -> DiscoveryReport:
    """Seed the COMMAND_CATALOG with the publicly documented commands.

    Every entry is marked DOCUMENTED (never TESTED) — the actual live
    testing requires an authorized account and explicit approval.
    """
    own_session = db is None
    if own_session:
        db = get_session()
    try:
        bot = crud.get_or_create_bot(db, username="AroxSelfBot", title="AroxSelf")
        stored = 0
        for entry in catalogue_entries():
            # unique key: the verbatim syntax (distinct documented commands
            # are kept distinct even when names differ only by case)
            key = entry.syntax.strip()
            cmd = crud.upsert_command(
                db, bot.id, key,
                name=entry.name,
                original_syntax=entry.syntax,
                persian_description=entry.persian_description,
                english_description=entry.english_description,
                arguments_json=__import__("json").dumps(entry.arguments, ensure_ascii=False),
                category=entry.category,
                safety_class=entry.safety_class,
                test_status="DOCUMENTED",
                expected_behavior=entry.persian_description,
                evidence=entry.evidence,
                source_post_id=entry.source_post_id,
            )
            stored += 1
        return DiscoveryReport(
            bot_username="AroxSelfBot",
            source="public-channel-documentation",
            commands_found=len(catalogue_entries()),
            commands_stored=stored,
            notes=[
                "All commands are DOCUMENTED, not TESTED.",
                "Live verification requires an authorized account.",
            ],
        )
    finally:
        if own_session:
            db.close()


async def collect_live(client, peer, channel_info: dict | None = None,
                       limit: int = 30) -> DiscoveryReport:
    """Fetch the target bot's public messages and extract commands.

    Requires an authorized Telethon client. Never performs actions other
    than reading the bot's public messages.
    """
    with get_session() as db:
        bot = crud.get_or_create_bot(db, username=channel_info.get("username", "AroxSelfBot") if channel_info else "AroxSelfBot",
                                      title=channel_info.get("title", "") if channel_info else "")
        messages = await client.get_messages(peer, limit=limit)
        records = []
        for m in messages:
            text = getattr(m, "message", "") or ""
            records.extend(extract_commands_from_text(text, str(getattr(m, "id", ""))))
        records = merge_records(records)
        stored = 0
        for r in records:
            key = r.key()
            crud.upsert_command(
                db, bot.id, key,
                name=r.name,
                original_syntax=r.syntax or r.name,
                persian_description=r.persian_description,
                category=r.category,
                evidence=r.evidence or "live-fetch",
                source_post_id=r.source_post_id,
                test_status="DOCUMENTED",
            )
            stored += 1
        return DiscoveryReport(
            bot_username=bot.bot_username,
            source="live",
            commands_found=len(records),
            commands_stored=stored,
            notes=[],
        )
