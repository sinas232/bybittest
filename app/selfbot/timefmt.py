"""Time formatting helpers — pure (no Telegram). EN / FA digits."""
from __future__ import annotations

from datetime import datetime

FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
EN_DIGITS = "0123456789"

# Monday-first (matches datetime.weekday(): 0=Monday … 6=Sunday)
FA_DAYS = ("دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه", "شنبه", "یکشنبه")
FA_MONTHS_PERSIAN = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)


def fa_digits(value) -> str:
    """Convert Latin digits to Persian digits."""
    return str(value).translate(str.maketrans(EN_DIGITS, FA_DIGITS))


def current_datetime(dt: datetime | None = None) -> datetime:
    return dt or datetime.now()


def format_time(dt: datetime, fmt_24: bool = True, show_seconds: bool = True, fa: bool = False) -> str:
    """Return formatted time. 12h option always uses am/pm labels."""
    if fmt_24:
        h = dt.hour
        m = dt.minute
        s = dt.second
        txt = f"{h:02d}:{m:02d}" + (f":{s:02d}" if show_seconds else "")
    else:
        h = dt.hour % 12 or 12
        m = dt.minute
        s = dt.second
        if fa:
            ap = "ص" if dt.hour < 12 else "ب"
        else:
            ap = "AM" if dt.hour < 12 else "PM"
        txt = f"{h:02d}:{m:02d}" + (f":{s:02d}" if show_seconds else "") + f" {ap}"
    return fa_digits(txt) if fa else txt


def format_date(dt: datetime, fa: bool = False) -> str:
    txt = dt.strftime("%Y-%m-%d")
    return fa_digits(txt) if fa else txt


def format_full_time(dt: datetime, fa: bool = False) -> str:
    """Full datetime string (EN and FA)."""
    en = dt.strftime("%Y-%m-%d %H:%M:%S")
    return fa_digits(en) if fa else en


def current_seconds(dt: datetime, fa: bool = False) -> str:
    v = fa_digits(str(dt.second)) if fa else str(dt.second)
    return v


def current_minutes(dt: datetime, fa: bool = False) -> str:
    v = fa_digits(str(dt.minute)) if fa else str(dt.minute)
    return v


def current_hours(dt: datetime, fa: bool = False) -> str:
    v = fa_digits(str(dt.hour)) if fa else str(dt.hour)
    return v


def current_week(dt: datetime, fa: bool = False) -> int:
    return dt.isocalendar()[1]


def current_day_of_year(dt: datetime) -> int:
    return dt.timetuple().tm_yday


def current_year(dt: datetime, fa: bool = False) -> int:
    v = fa_digits(str(dt.year)) if fa else str(dt.year)
    return int(v) if not fa else int(v.translate(str.maketrans(FA_DIGITS, EN_DIGITS)))


def week_number(dt: datetime) -> int:
    return dt.isocalendar()[1]


def month_number(dt: datetime) -> int:
    return dt.month


def month_name(fa: bool, month_int: int) -> str:
    names = FA_MONTHS_PERSIAN if fa else (
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    )
    if 1 <= month_int <= 12:
        return names[month_int - 1]
    return str(month_int)


def weekday_name(dt: datetime, fa: bool = False) -> str:
    return FA_DAYS[dt.weekday()] if fa else [
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    ][dt.weekday()]
