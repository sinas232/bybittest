"""Config, auth, encryption, rate-limit, phone-mask tests."""
from __future__ import annotations

import pytest

from app.config import get_settings
from app.security.auth import is_authorized, env_admin_ids
from app.security.encryption import EncryptedStore
from app.security.rate_limit import RateLimiter
from app.mtproto.client import mask_phone
import app.database.session as sess_mod


def test_settings_parses_admin():
    s = get_settings()
    assert s.admin_id == 12345678
    assert 12345678 in s.admin_ids


def test_settings_accepts_blank_optional_api_id(monkeypatch):
    """A freshly copied .env.example must not break migrate/seed."""
    monkeypatch.setenv("TELEGRAM_API_ID", "")
    get_settings.cache_clear()
    assert get_settings().telegram_api_id == 0
    monkeypatch.undo()
    get_settings.cache_clear()


def test_settings_extra_admin_ids(monkeypatch):
    monkeypatch.setenv("EXTRA_ADMIN_IDS", "111, 222 , 333")
    get_settings.cache_clear()
    s = get_settings()
    assert 111 in s.admin_ids
    assert 222 in s.admin_ids
    assert 333 in s.admin_ids
    assert 12345678 in s.admin_ids
    monkeypatch.undo()
    get_settings.cache_clear()


def test_is_authorized_env_primary():
    # env primary is authorized without DB
    assert is_authorized(12345678) is True
    assert is_authorized(99999999) is False


def test_is_authorized_db_admin(isolated_db):
    from app.database import crud
    crud.add_administrator(isolated_db, 87654321, label="second", role="secondary", added_by=12345678)
    assert is_authorized(87654321, isolated_db) is True
    assert is_authorized(99999999, isolated_db) is False


def test_encryption_roundtrip():
    store = EncryptedStore("test-secret")
    ciphertext = store.encrypt("super-secret-session-data")
    assert "super-secret-session-data" not in ciphertext
    plain = store.decrypt(ciphertext)
    assert plain == "super-secret-session-data"


def test_encryption_wrong_secret_fails():
    store = EncryptedStore("test-secret")
    ciphertext = store.encrypt("payload")
    other = EncryptedStore("other-secret")
    with pytest.raises(ValueError):
        other.decrypt(ciphertext)


def test_rate_limiter_allows_then_blocks():
    limiter = RateLimiter(max_events=2, window_seconds=60)
    assert limiter.allow("user1") is True
    assert limiter.allow("user1") is True
    assert limiter.allow("user1") is False
    assert limiter.remaining("user1") == 0
    assert limiter.remaining("user2") == 2


def test_mask_phone():
    assert mask_phone("+980912345678") == "**5678"
    assert mask_phone("") == ""
    assert mask_phone("123") == "***"
