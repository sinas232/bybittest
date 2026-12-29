"""Discovery extractor + catalogue + seeding tests."""
from __future__ import annotations

import json

from app.discovery.extractor import extract_commands_from_text, parse_command_line
from app.discovery.catalogue import get_catalogue_entries, catalogue_as_records
from app.database import crud


def test_extract_fenced_commands():
    text = """some post
```
Getjoins
Getlefts
RANDNUM
```
"""
    records = extract_commands_from_text(text, "696")
    names = {r.name for r in records}
    assert "Getjoins" in names
    assert "Getlefts" in names
    assert "RANDNUM" in names


def test_extract_inline_commands():
    text = "command `searchmusic` for music search"
    records = extract_commands_from_text(text, "696")
    assert any(r.name == "searchmusic" for r in records)


def test_parse_command_line_with_persian_desc():
    rec = parse_command_line("RANDNUM - عدد تصادفی", "696")
    assert rec is not None
    assert rec.name == "RANDNUM"
    assert "عدد" in rec.persian_description or "تصادفی" in rec.persian_description


def test_catalogue_documented_not_tested():
    entries = get_catalogue_entries()
    assert len(entries) >= 50
    for e in entries:
        assert e.safety_class in ("SAFE", "REQUIRES_APPROVAL", "DESTRUCTIVE", "SPAM", "UNSUPPORTED")
        assert e.evidence.startswith("http")


def test_seed_database_marks_documented(isolated_db):
    from app.discovery.collector import seed_database
    report = seed_database(isolated_db)
    assert report.commands_stored >= 359
    cmds = crud.list_commands(isolated_db)
    assert len(cmds) >= 359
    assert all(c.test_status == "DOCUMENTED" for c in cmds)
    assert all(c.safety_class for c in cmds)


def test_commands_are_unique_keys(isolated_db):
    from app.discovery.collector import seed_database
    seed_database(isolated_db)
    cmds = crud.list_commands(isolated_db)
    keys = [c.command_key for c in cmds]
    assert len(keys) == len(set(keys))
