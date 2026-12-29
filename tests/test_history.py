"""Historical-discovery tests — publications timeline + versions + seed.

Every record here comes from real public-channel fetches recorded in this
project's timeline — never fabricated. The catalogue must accept every command
that appears in any verified publication (otherwise the timeline is lying).
"""
from __future__ import annotations

from datetime import datetime

from app.discovery.history import PUBLICATIONS, VERSIONS, catalogue_command_ids, source_urls
from app.selfbot.commands import ALL_COMMANDS

_CATALOGUE_IDS = {c.id for c in ALL_COMMANDS}


def test_publications_non_empty():
    assert len(PUBLICATIONS) >= 50


def test_publications_unique_post_ids():
    ids = [p.post_id for p in PUBLICATIONS]
    assert len(ids) == len(set(ids))


def test_publications_verified_and_source_url():
    for p in PUBLICATIONS:
        assert p.verified is True
        assert p.published_date_iso
        # date must parse (best-effort while the ISO conversion was made)
        datetime.strptime(p.published_date_iso, "%Y-%m-%d")


def test_publications_chronological_order():
    dates = [p.published_date_iso for p in PUBLICATIONS]
    assert dates == sorted(dates), "PUBLICATIONS must be chronologically ordered"


def test_publications_commands_exist_in_catalogue():
    for key in catalogue_command_ids():
        assert key in _CATALOGUE_IDS, f"Publication references unknown command: {key}"


def test_publication_counts():
    assert len(catalogue_command_ids()) >= 50


def test_versions_unique_and_chronological():
    versions = [v["version"] for v in VERSIONS]
    assert len(versions) == len(set(versions))
    dates = [v["published_date"] for v in VERSIONS]
    assert dates == sorted(dates)


def test_versions_have_first_seen_post():
    post_ids = {p.post_id for p in PUBLICATIONS}
    for v in VERSIONS:
        assert v["post_id"] in post_ids, f"version {v['version']} references missing post {v['post_id']}"


def test_source_urls_match_posts():
    urls = source_urls()
    assert set(urls) == {f"https://t.me/AroxSelf/{p.post_id}" for p in PUBLICATIONS}


def test_latest_publication_post_id():
    # The channel's newest post verified so far is 942 (Oct 22, 2026); the
    # last *recorded* publication here is 940 (MelliNet, June 7, 2026).
    assert PUBLICATIONS[-1].post_id == "940"


def test_seed_history_idempotent(isolated_db):
    from app.discovery.history_seed import seed_history
    first = seed_history(isolated_db)
    assert first["publications_created"] == len(PUBLICATIONS)
    assert first["versions_created"] == len(VERSIONS)
    assert first["sources_created"] == len(PUBLICATIONS)

    second = seed_history(isolated_db)
    assert second["publications_created"] == 0
    assert second["versions_created"] == 0
    assert second["sources_created"] == 0
    assert second["publications_skipped"] == len(PUBLICATIONS)


def test_seed_rows_are_consistent(isolated_db):
    from app.discovery.history_seed import seed_history, seed_summary
    seed_history(isolated_db)
    summary = seed_summary()
    assert summary["publications"] == len(PUBLICATIONS)
    assert summary["versions"] == len(VERSIONS)
    assert summary["publication_commands"] == sum(len(p.commands) for p in PUBLICATIONS)
    assert summary["source_references"] == len(PUBLICATIONS)
