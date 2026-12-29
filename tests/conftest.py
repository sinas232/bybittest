"""Shared test fixtures.

Every test runs against an isolated in-memory/temp SQLite database. No real
Telegram access happens — the MTProto layer is mocked.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# configure environment BEFORE any app import
_tmp = Path("/tmp/telegram_manager_test")
_tmp.mkdir(parents=True, exist_ok=True)

os.environ["DATABASE_URL"] = f"sqlite:///{_tmp / 'test.db'}"
os.environ["ADMIN_ID"] = "12345678"
os.environ["SESSION_SECRET"] = "test-secret-key-do-not-use-in-production"
os.environ["APP_DATA_DIR"] = str(_tmp / "data")
os.environ["BOT_TOKEN"] = "synthetic:123456:TEST-TOKEN-NOT-VALID-NOT-REAL"

from app.config import get_settings

get_settings.cache_clear()

_MARK = _tmp / "OLD_DB_DELETED_MARKER"


@pytest.fixture()
def isolated_db(tmp_path, monkeypatch):
    """Fresh isolated database per test."""
    from app.config import get_settings as _gs
    from app.database.session import init_db, get_session

    db_file = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    _gs.cache_clear()
    # fresh engine for this test
    import app.database.session as sess_mod
    sess_mod._engine = None
    sess_mod._SessionLocal = None

    init_db()
    with get_session() as db:
        yield db

    # teardown
    try:
        db_file.unlink(missing_ok=True)
    except Exception:
        pass
    monkeypatch.undo()


@pytest.fixture()
def sample_command(isolated_db):
    from app.database import crud
    with isolated_db:
        bot = crud.get_or_create_bot(isolated_db, "testbot", "Test Bot")
        cmd = crud.upsert_command(
            isolated_db, bot.id, "test_command",
            name="test_command", original_syntax="test_command <arg>",
            persian_description="آزمون", category="Information",
            safety_class="SAFE", test_status="DOCUMENTED",
            arguments_json="[{\"name\": \"arg\", \"required\": true}]",
        )
        return {"bot_id": bot.id, "command_id": cmd.id}
