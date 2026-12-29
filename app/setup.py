"""Safe terminal configuration and deployment diagnostics.

Credentials are entered locally, never printed, and .env is updated atomically
with mode 0600. Existing values are kept when the operator presses Enter.
"""
from __future__ import annotations

import getpass
import os
import re
import tempfile
from pathlib import Path

from cryptography.fernet import Fernet

from app.config import PROJECT_ROOT, get_settings

ENV_PATH = PROJECT_ROOT / ".env"
EXAMPLE_PATH = PROJECT_ROOT / ".env.example"
_LINE_RE = re.compile(r"^([A-Z][A-Z0-9_]*)=(.*)$")


def _read_env(path: Path = ENV_PATH) -> tuple[list[str], dict[str, str]]:
    if not path.exists():
        base = EXAMPLE_PATH.read_text(encoding="utf-8") if EXAMPLE_PATH.exists() else ""
        lines = base.splitlines()
    else:
        lines = path.read_text(encoding="utf-8").splitlines()
    values: dict[str, str] = {}
    for line in lines:
        match = _LINE_RE.match(line.strip())
        if match:
            values[match.group(1)] = match.group(2).strip().strip("'\"")
    return lines, values


def _write_env(lines: list[str], updates: dict[str, str], path: Path = ENV_PATH) -> None:
    remaining = dict(updates)
    output: list[str] = []
    for line in lines:
        match = _LINE_RE.match(line.strip())
        if match and match.group(1) in remaining:
            key = match.group(1)
            output.append(f"{key}={remaining.pop(key)}")
        else:
            output.append(line)
    if remaining:
        output.extend(["", "# Added by `python -m app.cli setup`"])
        output.extend(f"{key}={value}" for key, value in remaining.items())

    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".env.", dir=str(path.parent), text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write("\n".join(output).rstrip() + "\n")
        os.chmod(temp_name, 0o600)
        os.replace(temp_name, path)
        os.chmod(path, 0o600)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def _prompt(label: str, current: str = "", *, secret: bool = False,
            required: bool = True) -> str:
    suffix = " [موجود؛ Enter=بدون تغییر]" if current else ""
    reader = getpass.getpass if secret else input
    while True:
        value = reader(f"{label}{suffix}: ").strip()
        if value:
            return value
        if current:
            return current
        if not required:
            return ""
        print("  ✗ این مقدار الزامی است.")


def interactive_setup() -> bool:
    """Create/update a complete .env without erasing existing credentials."""
    lines, current = _read_env()
    print("تنظیم امن Arox Live Inspector")
    print("مقادیر مخفی نمایش داده نمی‌شوند و فایل .env با دسترسی 600 ذخیره می‌شود.\n")

    bot_token = _prompt("BOT_TOKEN از BotFather", current.get("BOT_TOKEN", ""), secret=True)
    admin_id = _prompt("ADMIN_ID عددی", current.get("ADMIN_ID", ""))
    while not admin_id.isdigit() or int(admin_id) <= 0:
        print("  ✗ ADMIN_ID باید عدد مثبت باشد.")
        admin_id = _prompt("ADMIN_ID عددی", "")

    api_id = _prompt("TELEGRAM_API_ID از my.telegram.org", current.get("TELEGRAM_API_ID", ""))
    while not api_id.isdigit() or int(api_id) <= 0:
        print("  ✗ TELEGRAM_API_ID باید عدد مثبت باشد.")
        api_id = _prompt("TELEGRAM_API_ID", "")

    api_hash = _prompt("TELEGRAM_API_HASH", current.get("TELEGRAM_API_HASH", ""), secret=True)
    phone = _prompt("TELEGRAM_PHONE با کد کشور (مثال +989...)", current.get("TELEGRAM_PHONE", ""))
    if not phone.startswith("+"):
        print("  ⚠ بهتر است شماره با + و کد کشور ذخیره شود.")

    session_secret = current.get("SESSION_SECRET", "")
    if not session_secret:
        session_secret = Fernet.generate_key().decode("ascii")
        print("✓ SESSION_SECRET امن به‌صورت خودکار ساخته شد.")

    updates = {
        "BOT_TOKEN": bot_token,
        "ADMIN_ID": admin_id,
        "TELEGRAM_API_ID": api_id,
        "TELEGRAM_API_HASH": api_hash,
        "TELEGRAM_PHONE": phone,
        "SESSION_SECRET": session_secret,
    }
    _write_env(lines, updates)
    get_settings.cache_clear()
    print(f"✓ تنظیمات در {ENV_PATH} ذخیره شد.")
    print("مرحله بعد: python -m app.cli doctor")
    return True


def doctor() -> tuple[bool, list[tuple[str, bool, str]]]:
    """Return deployment readiness without exposing any credential value."""
    try:
        settings = get_settings()
    except Exception as exc:
        return False, [("خواندن .env", False, str(exc))]

    checks: list[tuple[str, bool, str]] = [
        ("BOT_TOKEN", bool(settings.bot_token), "برای Bot API"),
        ("ADMIN_ID", settings.admin_id > 0, "شناسه عددی مدیر"),
        ("TELEGRAM_API_ID", settings.telegram_api_id > 0, "از my.telegram.org"),
        ("TELEGRAM_API_HASH", bool(settings.telegram_api_hash), "از my.telegram.org"),
        ("TELEGRAM_PHONE", bool(settings.telegram_phone), "شماره حساب متصل"),
        ("SESSION_SECRET", bool(settings.session_secret), "رمزگذاری نشست"),
    ]
    env_mode_ok = ENV_PATH.exists() and (ENV_PATH.stat().st_mode & 0o077) == 0
    checks.append(("دسترسی .env", env_mode_ok, "باید 600 باشد"))

    # Database/session checks are informative and should not make initial
    # configuration impossible before migrate/connect.
    try:
        from app.database import crud
        from app.database.session import get_session
        with get_session() as db:
            account = crud.get_account(db)
        checks.append(("نشست رمز‌شده حساب", bool(account and account.encrypted_session),
                       "پس از `connect` ایجاد می‌شود"))
    except Exception:
        checks.append(("دیتابیس", False, "ابتدا `migrate` را اجرا کنید"))

    required_ok = all(ok for name, ok, _ in checks if name not in {"نشست رمز‌شده حساب", "دیتابیس"})
    return required_ok, checks


def print_doctor() -> bool:
    ok, checks = doctor()
    print("بررسی تنظیمات:")
    for name, passed, note in checks:
        print(f"  {'✓' if passed else '✗'} {name}: {note}")
    if ok:
        print("\n✓ تنظیمات اصلی کامل است.")
    else:
        print("\n✗ تنظیمات ناقص است؛ `python -m app.cli setup` را اجرا کنید.")
    return ok
