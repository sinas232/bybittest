"""Seed the historical-discovery DB (publications, versions, commands, sources).

Populates the 10-year AroxSelf timeline from the VERIFIED publications recorded
in app/discovery/history.py. Idempotent: re-running never duplicates rows.

Every row is an honest record of a public @AroxSelf post — never fabricated.
"""
from __future__ import annotations

import json
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import (
    ChannelPublication, HistoricalVersion, PublicationCommand, SourceReference,
)
from app.database.session import get_session
from app.discovery.history import PUBLICATIONS, VERSIONS, source_urls


def _url(post_id: str) -> str:
    return f"https://t.me/AroxSelf/{post_id}"


def seed_history(db: Session | None = None) -> dict:
    own = db is None
    if own:
        db = get_session()
    try:
        published = 0
        skipped = 0
        pub_id_by_post: dict[str, int] = {}

        for pub in PUBLICATIONS:
            existing = db.execute(
                select(ChannelPublication).where(ChannelPublication.post_id == pub.post_id)
            ).scalar_one_or_none()
            if existing is not None:
                pub_id_by_post[pub.post_id] = existing.id
                skipped += 1
                continue
            row = ChannelPublication(
                post_id=pub.post_id,
                channel="AroxSelf",
                published_at=pub.published_at,
                published_date_iso=pub.published_date_iso,
                category=pub.category,
                text=pub.text,
                version=pub.version,
                is_update=pub.is_update,
                features_json=json.dumps(pub.features, ensure_ascii=False, default=str),
                links_json=json.dumps(pub.links, ensure_ascii=False, default=str),
                source_url=_url(pub.post_id),
                verified=pub.verified,
                notes=pub.notes,
            )
            db.add(row)
            db.flush()
            pub_id_by_post[pub.post_id] = row.id
            for key in pub.commands:
                db.add(PublicationCommand(publication_id=row.id, command_key=key, role="new"))
            published += 1

        versions = 0
        versions_skipped = 0
        for v in VERSIONS:
            existing = db.execute(
                select(HistoricalVersion).where(HistoricalVersion.version == v["version"])
            ).scalar_one_or_none()
            if existing is not None:
                versions_skipped += 1
                continue
            row = HistoricalVersion(
                version=v["version"],
                first_seen_publication_id=pub_id_by_post.get(v["post_id"]),
                first_seen_date=v["published_date"],
                summary=v["summary"],
            )
            db.add(row)
            versions += 1

        sources = 0
        sources_skipped = 0
        for url in source_urls():
            existing = db.execute(
                select(SourceReference).where(SourceReference.url == url)
            ).scalar_one_or_none()
            if existing is not None:
                sources_skipped += 1
                continue
            post_id = url.rstrip("/").rsplit("/", 1)[-1]
            db.add(SourceReference(
                title=f"AroxSelf — پست {post_id}",
                url=url,
                kind="post",
                post_id=post_id,
                verified=True,
                notes="بازنشر شده در این مخزن (کانال عمومی آروکس سلف)",
            ))
            sources += 1

        db.commit()
        return {
            "publications_created": published,
            "publications_skipped": skipped,
            "versions_created": versions,
            "versions_skipped": versions_skipped,
            "sources_created": sources,
            "sources_skipped": sources_skipped,
        }
    finally:
        if own:
            db.close()


def seed_summary() -> dict:
    with get_session() as db:
        publications = db.execute(select(ChannelPublication)).scalars().all()
        versions = db.execute(select(HistoricalVersion)).scalars().all()
        commands = db.execute(select(PublicationCommand)).scalars().all()
        sources = db.execute(select(SourceReference)).scalars().all()
        return {
            "publications": len(publications),
            "versions": len(versions),
            "publication_commands": len(commands),
            "source_references": len(sources),
            "latest_post": max((p.post_id for p in publications), default=None),
        }
