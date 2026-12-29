"""Jalali (Persian) <-> Gregorian conversion — pure (no Telegram).

Uses the jdatetime library (pure Python, pinned in requirements.txt).
"""
from __future__ import annotations

from datetime import date, datetime

try:
    from jdatetime import JalaliToGregorian, GregorianToJalali
    _AVAILABLE = True
except ImportError:  # pragma: no cover - only if missing
    _AVAILABLE = False
    JalaliToGregorian = None
    GregorianToJalali = None


def jalali_to_gregorian(jy: int, jm: int, jd: int) -> date | None:
    """Convert a Persian/Jalali date to a Gregorian date (or None if invalid)."""
    if not _AVAILABLE:
        return None
    if not (1 <= jm <= 12 and 1 <= jd <= 31):
        return None
    try:
        c = JalaliToGregorian(jy, jm, jd)
        gy, gm, gd = c.getGregorianList()
        return date(gy, gm, gd)
    except Exception:
        return None


def gregorian_to_jalali(gy: int, gm: int, gd: int):
    """Convert a Gregorian date to a Persian/Jalali date."""
    if not _AVAILABLE:
        return None
    try:
        c = GregorianToJalali(gy, gm, gd)
        return c.getJalaliList()
    except Exception:
        return None


def parse_jalali_str(text: str) -> tuple[int, int, int] | None:
    """Parse 'YYYY/MM/DD' (Latin digits, Persian digits, or mixed)."""
    if not text:
        return None
    t = _latinize(text.strip())
    t = t.replace("-", "/").replace(".", "/")
    parts = t.split("/")
    if len(parts) != 3:
        return None
    try:
        y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        return None
    if not (1 <= m <= 12 and 1 <= d <= 31 and 1 <= y <= 9999):
        return None
    return y, m, d


def _latinize(s: str) -> str:
    fa = "۰۱۲۳۴۵۶۷۸۹"
    return "".join(str(fa.find(ch)) if ch in fa else ch for ch in s)


def format_jalali_date(d_j) -> str:
    """d_j is a (jyear, jmonth, jday) list/tuple — returns Persian digits string."""
    from app.selfbot.timefmt import fa_digits
    y, m, d = d_j
    return fa_digits(f"{y:04d}/{m:02d}/{d:02d}")


def convert_date_text(jalali_str: str, fa: bool = True) -> str | None:
    """Convert a Persian date string to Gregorian + Persian display.

    Returns a message like '۱۴۰۱/۰۹/۱۱ = ۲۰۲۲-۱۲-۰۲' (fa) or '1401/9/11 = 2022-12-02'.
    """
    from app.selfbot.timefmt import fa_digits
    parsed = parse_jalali_str(jalali_str)
    if not parsed:
        return None
    jy, jm, jd = parsed
    g = jalali_to_gregorian(jy, jm, jd)
    if g is None:
        return None
    if fa:
        return f"{fa_digits(f'{jy:04d}/{jm:02d}/{jd:02d}')} = {fa_digits(g.isoformat())}"
    return f"{jy}/{jm}/{jd} = {g.isoformat()}"
