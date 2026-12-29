"""Deployment setup helpers preserve existing secrets and permissions."""
from __future__ import annotations

import stat

from app import setup as setup_mod


def test_write_env_preserves_unrelated_and_updates_atomically(tmp_path):
    env = tmp_path / ".env"
    env.write_text("BOT_TOKEN=old\nCUSTOM=value\nSESSION_SECRET=keep\n", encoding="utf-8")
    lines, values = setup_mod._read_env(env)
    assert values["SESSION_SECRET"] == "keep"

    setup_mod._write_env(lines, {"BOT_TOKEN": "new", "TELEGRAM_API_ID": "123"}, env)
    content = env.read_text(encoding="utf-8")
    assert "BOT_TOKEN=new" in content
    assert "CUSTOM=value" in content
    assert "SESSION_SECRET=keep" in content
    assert "TELEGRAM_API_ID=123" in content
    assert stat.S_IMODE(env.stat().st_mode) == 0o600
