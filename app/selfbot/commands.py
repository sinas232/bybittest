"""Command catalog — every command documented in the Arox Self channel.

Safety classes:
  SAFE     — auto-run: informational/display-only, no state change.
  GATED    — requires explicit manual approval per-command (changes the account
             or the group). The bot shows an inline confirmation and never
             runs these automatically.
  EXCLUDED — not implemented: harassment / unclear / third-party / mass
             behavior. Documented here so the operator knows exactly what is
             missing and why.

Never mass-runs anything. Never ignores FloodWait (the runner handles it).
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Awaitable, Callable

from app.selfbot.timefmt import (
    current_datetime, current_seconds, current_minutes, current_hours,
    current_week, current_day_of_year, current_year, format_time,
    format_date, format_full_time, weekday_name, month_name, fa_digits,
    week_number, month_number,
)

# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

SAFE = "SAFE"
GATED = "GATED"
EXCLUDED = "EXCLUDED"


@dataclass
class CommandContext:
    """Shared context handed to each handler."""
    client: object = None          # telethon client
    group: object = None           # authorized group entity
    admin_id: int = 0              # authorized account id
    fa: bool = False               # display language: Persian (True) / English
    is_24h: bool = True
    last_joins: list = field(default_factory=list)   # recent join events
    last_leaves: list = field(default_factory=list)  # recent leave events


@dataclass
class Command:
    id: str
    syntax: str
    name: str           # English label
    persian_name: str   # Persian label
    category: str       # Basic | Time | Info | Profile | Group | Media | Excluded
    safety: str         # SAFE | GATED | EXCLUDED
    handler: Callable[[CommandContext, str], Awaitable[str]] | None = None
    description: str = ""          # Persian description
    verified: bool = False          # True = behavior observed/verified in tests
    notes: str = ""
    triggers: list = field(default_factory=list)   # exact case-sensitive triggers
    takes_args: bool = False        # True = accepts free-form args after the trigger
    implemented: bool = True        # False = documented but not implemented in this stack


# ---------------------------------------------------------------------------
# Safe handlers (pure + display)
# ---------------------------------------------------------------------------

async def cmd_panel(ctx: CommandContext, args: str) -> str:
    return ""


async def cmd_ping(ctx: CommandContext, args: str) -> str:
    # The runner measures the latency of the API call and injects it via
    # context; the default here reports pong.
    return "🏓 pong"


async def cmd_help(ctx: CommandContext, args: str) -> str:
    return ""  # rendered by the panel/runner


async def cmd_id(ctx: CommandContext, args: str) -> str:
    # args: optional target mention; defaults to the admin account id.
    return "🆔 id: {}".format(ctx.admin_id)


async def cmd_randnum(ctx: CommandContext, args: str) -> str:
    m = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", args or "")
    if not m:
        return "⚠️ مثال: RANDNUM100-200 — محدوده را وارد کنید."
    lo, hi = int(m.group(1)), int(m.group(2))
    if lo > hi:
        lo, hi = hi, lo
    if hi - lo > 10_000_000:
        return "⚠️ محدوده خیلی بزرگ است (حداکثر ۱۰ میلیون)."
    n = random.randint(lo, hi)
    return f"🎯 عدد رندوم شما {n} هست." if ctx.fa else f"🎯 Your random number is {n}."


def _time_text(ctx: CommandContext, dt: datetime, fmt_24: bool = True) -> str:
    return format_time(dt, fmt_24=ctx.is_24h, show_seconds=True, fa=ctx.fa)


async def cmd_time_en(ctx: CommandContext, args: str) -> str:
    return "🕐 " + _time_text(ctx, current_datetime(), True)


async def cmd_time_fa(ctx: CommandContext, args: str) -> str:
    return "🕐 " + _time_text(ctx, current_datetime(), True)


async def cmd_fulltime(ctx: CommandContext, args: str) -> str:
    return "🕒 " + format_full_time(current_datetime(), fa=ctx.fa)


async def cmd_second(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    v = current_seconds(dt, fa=ctx.fa)
    return (f"⏳ ثانیه: {v}" if ctx.fa else f"⏳ Seconds: {v}")


async def cmd_minute(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    v = current_minutes(dt, fa=ctx.fa)
    return (f"⏳ دقیقه: {v}" if ctx.fa else f"⏳ Minutes: {v}")


async def cmd_hour(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    v = current_hours(dt, fa=ctx.fa)
    return (f"⏳ ساعت: {v}" if ctx.fa else f"⏳ Hours: {v}")


async def cmd_week(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    w = week_number(dt)
    v = fa_digits(w) if ctx.fa else w
    return (f"📅 هفتهٔ جاری: {v}" if ctx.fa else f"📅 Current week: {v}")


async def cmd_month(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    v = month_number(dt)
    name = month_name(ctx.fa, v)
    return (f"📅 ماه جاری: {name} ({fa_digits(v) if ctx.fa else v})" if ctx.fa
            else f"📅 Current month: {name} ({v})")


async def cmd_year(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    v = current_year(dt, fa=ctx.fa)
    return (f"📅 سال جاری: {v}" if ctx.fa else f"📅 Current year: {v}")


async def cmd_date(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    v = format_date(dt, fa=ctx.fa)
    return (f"📅 تاریخ: {v}" if ctx.fa else f"📅 Date: {v}")


async def cmd_day(ctx: CommandContext, args: str) -> str:
    dt = current_datetime()
    wd = weekday_name(dt, fa=ctx.fa)
    d = current_day_of_year(dt)
    v = fa_digits(d) if ctx.fa else d
    return (f"📅 {wd} — روز {v}" if ctx.fa else f"📅 {wd} — day {v}")


async def cmd_set_24h(ctx: CommandContext, args: str) -> str:
    ctx.is_24h = not ctx.is_24h
    state = "فعال" if ctx.is_24h else "غیرفعال"
    return (f"✅ ساعت ۲۴ ساعته {state} شد." if ctx.fa
            else f"✅ 24-hour format {'enabled' if ctx.is_24h else 'disabled'}.")


async def cmd_getjoins(ctx: CommandContext, args: str) -> str:
    if not ctx.last_joins:
        return ("👥 هنوز عضویت تازه‌ای شناسایی نشده است." if ctx.fa
                else "👥 No recent joins recorded yet.")
    rows = "\n".join(f"  • {u}" for u in ctx.last_joins[-10:])
    return ("👥 آخرین عضویت‌ها:\n" + rows) if ctx.fa else ("👥 Recent joins:\n" + rows)


async def cmd_convertdate(ctx: CommandContext, args: str) -> str:
    from app.selfbot.jalali import convert_date_text
    text = args.strip()
    if not text:
        return "⚠️ مثال: convertdate 1401/9/11 — تاریخ جلالی را وارد کنید."
    out = convert_date_text(text, fa=ctx.fa)
    if out is None:
        return "⚠️ تاریخ نامعتبر است. مثال: convertdate 1401/9/11"
    return f"📅 {out}"


async def cmd_myprofile(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    try:
        me = await client.get_me()
    except Exception as e:
        return f"⚠️ خطا در دریافت پروفایل: {e}"
    if me is None:
        return "⚠️ نتوانست پروفایل را دریافت کرد."
    name = f"{getattr(me, 'first_name', '') or ''} {getattr(me, 'last_name', '') or ''}".strip() or "—"
    uname = f"@{getattr(me, 'username', None)}" if getattr(me, "username", None) else "—"
    about = getattr(me, "about", None) or "—"
    if ctx.fa:
        return (
            "👤 <b>پروفایل خودم</b>\n"
            f"نام: {name}\n"
            f"نام کاربری: {uname}\n"
            f"شناسه: {me.id}\n"
            f"بیو: {about}"
        )
    return (
        "👤 <b>My Profile</b>\n"
        f"Name: {name}\n"
        f"Username: {uname}\n"
        f"ID: {me.id}\n"
        f"About: {about}"
    )


async def cmd_wsay(ctx: CommandContext, args: str) -> str:
    text = args.strip()
    if not text:
        return "⚠️ مثال: wsay سلام — متن پیام را وارد کنید."
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        await client.send_message(group, text)
    except Exception as e:
        return f"⚠️ خطا در ارسال پیام: {e}"
    return "✅ پیام ارسال شد."


async def cmd_clean_profile(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    try:
        from telethon.tl.functions.account import UpdateProfileRequest
        await client(UpdateProfileRequest(about=""))
    except Exception as e:
        return f"⚠️ خطا در پاکسازی پروفایل: {e}"
    return "✅ پروفایل پاکسازی شد."


async def cmd_newtitle(ctx: CommandContext, args: str) -> str:
    text = args.strip()
    if not text:
        return "⚠️ مثال: Newtitle My title — متن را وارد کنید."
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    try:
        from telethon.tl.functions.account import UpdateProfileRequest
        await client(UpdateProfileRequest(about=text))
    except Exception as e:
        return f"⚠️ خطا در تنظیم عنوان: {e}"
    return f"✅ عنوان جدید: {text}" if ctx.fa else f"✅ Title: {text}"




def _lock_permissions():
    """Restrictions to lock the group (everyone except admins)."""
    return dict(
        view_messages=True,
        send_messages=False,
        send_media=False,
        send_stickers=False,
        send_gifs=False,
        send_games=False,
        send_inline=False,
        embed_link_previews=False,
        send_polls=False,
        change_info=False,
        invite_users=False,
        pin_messages=False,
    )


def _unlock_permissions():
    return dict(
        view_messages=True,
        send_messages=True,
        send_media=True,
        send_stickers=True,
        send_gifs=True,
        send_games=True,
        send_inline=True,
        embed_link_previews=True,
        send_polls=True,
        change_info=True,
        invite_users=True,
        pin_messages=True,
    )


async def cmd_lock_group(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        await client.edit_permissions(group, None, **_lock_permissions())
    except Exception as e:
        return f"⚠️ خطا در قفل گروه: {e}"
    try:
        perms = await client.get_permissions(group)
        send_ok = getattr(perms, "send_messages", None)
        state = "قفل شد" if send_ok is False else "قفل اعمال شد"
    except Exception:
        state = "قفل اعمال شد"
    return (
        f"🔒 گروه {state}.\n"
        "فقط ادمین‌ها می‌توانند پیام/رسانه پین بفرستند.\n"
        "برای بازگشایی: <code>unlockgroup</code>"
    )


async def cmd_unlock_group(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        await client.edit_permissions(group, None, **_unlock_permissions())
    except Exception as e:
        return f"⚠️ خطا در بازگشایی گروه: {e}"
    return "🔓 گروه بازگشایی شد. همه می‌توانند پیام بفرستند."


async def cmd_getlefts(ctx: CommandContext, args: str) -> str:
    if not ctx.last_leaves:
        return ("👋 هنوز خروج تازه‌ای شناسایی نشده است." if ctx.fa
                else "👋 No recent leaves recorded yet.")
    rows = "\n".join(f"  • {u}" for u in ctx.last_leaves[-10:])
    return ("👋 آخرین خروج‌ها:\n" + rows) if ctx.fa else ("👋 Recent leaves:\n" + rows)




import ast as _ast


def _calc_expr(expr: str):
    """Safe arithmetic evaluation — numbers, operators, parentheses only."""
    expr = expr.strip().replace(",", "").replace(" ", "")
    if not expr:
        return None
    try:
        tree = _ast.parse(expr, mode="eval")
    except Exception:
        return None

    def check(node):
        if isinstance(node, _ast.Expression):
            return check(node.body)
        if isinstance(node, _ast.BinOp) and isinstance(
            node.op, (_ast.Add, _ast.Sub, _ast.Mult, _ast.Div, _ast.Pow, _ast.Mod)
        ):
            return check(node.left) and check(node.right)
        if isinstance(node, _ast.UnaryOp) and isinstance(node.op, (_ast.UAdd, _ast.USub)):
            return check(node.operand)
        if isinstance(node, _ast.Constant) and isinstance(node.value, (int, float)):
            return True
        return False

    if not check(tree):
        return None
    try:
        return eval(compile(tree, "<calc>", "eval"), {"__builtins__": {}}, {})
    except Exception:
        return None


async def cmd_calc(ctx: CommandContext, args: str) -> str:
    expr = (args or "").strip()
    if not expr:
        return "⚠️ مثال: calc 100/4*25 — عبارت ریاضی را وارد کنید."
    try:
        value = _calc_expr(expr)
    except Exception:
        return "⚠️ خطا در محاسبه."
    if value is None:
        return "⚠️ عبارت ریاضی نامعتبر است. (فقط اعداد و عملیات + - * / ** %)"
    if isinstance(value, float) and value == int(value):
        value = int(value)
    return f"🧮 {expr} = {value}"


async def cmd_mychats(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    try:
        dialogs = await client.get_dialogs(limit=20)
    except Exception as e:
        return f"⚠️ خطا در دریافت چت‌ها: {e}"
    if not dialogs:
        return "💬 هیچ چتی یافت نشد."
    lines = []
    for d in dialogs:
        name = getattr(d, "name", None) or getattr(d, "title", None) or "—"
        uname = getattr(d, "username", None)
        ident = f"@{uname}" if uname else (str(getattr(d, "id", "—")))
        lines.append(f"  • {name} ({ident})")
    suffix = "\n…همهٔ چت‌ها نمایش داده نشدند" if len(dialogs) >= 20 else ""
    return ("💬 <b>چت‌های حساب</b> (" + str(len(dialogs)) + " مورد):\n" + "\n".join(lines) + suffix)


async def cmd_leave(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        from telethon.tl.functions.channels import LeaveChannelRequest
        from telethon.tl import types
        input_channel = await client.get_input_entity(group)
        await client(LeaveChannelRequest(input_channel))
    except Exception as e:
        return f"⚠️ خطا در خروج از گروه: {e}"
    return "🚪 حساب از گروه خارج شد."


async def cmd_setusername(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    name = (args or "").strip()
    if not name:
        return "⚠️ مثال: setusername myname — نام کاربری را وارد کنید."
    try:
        from telethon.tl.functions.account import UpdateUsernameRequest
        await client(UpdateUsernameRequest(name))
    except Exception as e:
        return f"⚠️ خطا در تنظیم نام کاربری: {e}"
    return f"✅ نام کاربری تنظیم شد: @{name}"


async def cmd_status_off(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    try:
        from telethon.tl.functions.account import ClearRecentEmojiStatusesRequest
        await client(ClearRecentEmojiStatusesRequest())
    except Exception as e:
        return f"⚠️ خطا در خاموش/حذف وضعیت: {e}"
    return "✅ وضعیت (Emoji Statuses) پاکسازی شد — status off."



# ---------------------------------------------------------------------------
# Gated handlers — stub (approval required; not auto-run)
# ---------------------------------------------------------------------------

async def _gated(ctx: CommandContext, args: str) -> str:
    # replaced by the runner: never executed in this default path
    return ""


# ---------------------------------------------------------------------------
# Command registry
# ---------------------------------------------------------------------------

def _cmd(id, syntax, name, persian_name, category, safety, handler,
         description, verified=False, notes="", triggers=None,
         takes_args=False, implemented=True):
    """Build a Command.

    triggers: list of exact case-sensitive triggers. Defaults to splitting
    syntax on '/' (e.g. 'ENtime / FAtime' -> ['ENtime', 'FAtime']).
    takes_args: accept free-form args after the trigger.
    implemented: False = documented in AroxSelf but not implemented here.
    """
    if triggers is None:
        triggers = [s.strip() for s in syntax.split("/") if s.strip()]
    return Command(
        id=id, syntax=syntax, name=name, persian_name=persian_name,
        category=category, safety=safety, handler=handler,
        description=description, verified=verified, notes=notes,
        triggers=triggers, takes_args=takes_args, implemented=implemented,
    )


SAFE_COMMANDS: list[Command] = [
    _cmd("ping", "ping", "Ping", "پینگ", "Basic", SAFE, cmd_ping,
         "🏓 پاسخ ping", verified=True, notes="پاسخ pong + زمان رفت و برگشت"),
    _cmd("panel", "panel / پنل", "Panel", "پنل", "Basic", SAFE, cmd_panel,
         "نمایش پانل دستورات", verified=True),
    _cmd("help", "help / راهنما", "Help", "راهنما", "Basic", SAFE, cmd_help,
         "نمایش فهرست کامل دستورات", verified=True),
    _cmd("id", "id", "ID", "شناسه", "Info", SAFE, cmd_id,
         "نمایش شناسه کاربر", verified=True),
    _cmd("randnum", "RANDNUM<min>-<max>", "Random number", "عدد رندوم", "Info", SAFE, cmd_randnum,
         "عدد رندوم در بازه مورد نظر (مثلاً RANDNUM100-200)", verified=True, takes_args=True, triggers=["randnum"]),
    _cmd("getjoins", "getjoins", "Get joins", "عضویت ها", "Info", SAFE, cmd_getjoins,
         "آخرین عضویت‌های شناسایی‌شده پس از شروع سرویس",
         verified=True, notes="تاریخچهٔ قدیمی دردسترس نیست؛ فقط رویدادهای پس از شروع"),
    _cmd("getlefts", "getlefts", "Get leaves", "خروج ها", "Info", SAFE, cmd_getlefts,
         "آخرین خروج‌های شناسایی‌شده پس از شروع سرویس",
         verified=True, notes="تاریخچهٔ قدیمی دردسترس نیست؛ فقط رویدادهای پس از شروع"),
    # Time commands — EN/FA pairs (same instant, different display)
    _cmd("time_en", "ENtime", "Time (EN)", "زمان (انگلیسی)", "Time", SAFE, cmd_time_en,
         "زمان دلخواه در قالب انگلیسی", verified=True),
    _cmd("time_fa", "FAtime", "Time (FA)", "زمان (فارسی)", "Time", SAFE, cmd_time_fa,
         "زمان دلخواه در قالب فارسی", verified=True),
    _cmd("fulltime", "ENTIME / FATIME", "Full time", "زمان کامل", "Time", SAFE, cmd_fulltime,
         "تاریخ و زمان کامل", verified=True),
    _cmd("second", "ENSEC / FASEC", "Seconds", "ثانیه", "Time", SAFE, cmd_second,
         "نمایش ثانیه", verified=True),
    _cmd("minute", "ENMIN / FAMIN", "Minutes", "دقیقه", "Time", SAFE, cmd_minute,
         "نمایش دقیقه", verified=True),
    _cmd("hour", "ENHOUR / FAHOUR", "Hours", "ساعت", "Time", SAFE, cmd_hour,
         "نمایش ساعت", verified=True),
    _cmd("week", "ENSTRDAY / FASTRDAY", "Current week", "هفتهٔ جاری", "Time", SAFE, cmd_week,
         "شماره هفتهٔ جاری", verified=True),
    _cmd("month", "ENSTRMONTH / FASTRMONTH", "Current month", "ماه جاری", "Time", SAFE, cmd_month,
         "ماه جاری", verified=True),
    _cmd("year", "ENYEAR / FAYEAR", "Current year", "سال جاری", "Time", SAFE, cmd_year,
         "سال جاری", verified=True),
    _cmd("date", "ENDATE / FADATE", "Date", "تاریخ", "Time", SAFE, cmd_date,
         "تاریخ جاری", verified=True),
    _cmd("day", "ENDAY / FADAY", "Day", "روز", "Time", SAFE, cmd_day,
         "نام روز و شمارهٔ روز سال", verified=True),
    _cmd("set_24h", "set 24h", "24h format", "ساعت ۲۴ ساعته", "Time", SAFE, cmd_set_24h,
         "تغییر میان قالب ۲۴ ساعته و ۱۲ ساعته (نمایش در حافظه)", verified=True),
    _cmd("convertdate", "convertdate", "Convert date", "تبدیل تاریخ", "Info", SAFE, cmd_convertdate,
         "تبدیل تاریخ جلالی به میلادی (مثال: convertdate 1401/9/11)", verified=True, takes_args=True),
    _cmd("myprofile", "MyProfile", "My profile", "پروفایل من", "Info", SAFE, cmd_myprofile,
         "نمایش پروفایل حساب مجاز", verified=True),
    _cmd("calc", "calc", "Calculator", "حساب", "Info", SAFE, cmd_calc,
         "محاسبهٔ عبارت ریاضی — فقط اعداد و عملیات SAFE", verified=False, takes_args=True, triggers=["calc"]),
    _cmd("mychats", "mychats", "My chats", "چت های من", "Info", SAFE, cmd_mychats,
         "لیست چت‌های حساب — SAFE (خواندن دادهٔ خود حساب)", verified=False),
]


GATED_COMMANDS: list[Command] = [
    _cmd("newtitle", "Newtitle", "New title", "عنوان جدید", "Profile", GATED, cmd_newtitle,
         "تنظیم عنوان پروفایل حساب", verified=True,
         notes="تغییر پروفایل حساب — نیاز به تأیید دستی", takes_args=True),
    _cmd("clean_profile", "Clean Profile", "Clean profile", "پاکسازی پروفایل", "Profile", GATED, cmd_clean_profile,
         "پاکسازی بیو/توضیح پروفایل حساب", verified=True,
         notes="پاکسازی پروفایل — نیاز به تأیید دستی"),
    _cmd("wsay", "wsay", "Say", "بگو/بیانو", "Messages", GATED, cmd_wsay,
         "ارسال متن در گروه (با تأیید)", verified=True,
         notes="ارسال پیام در گروه — نیاز به تأیید دستی", takes_args=True),
    _cmd("lockgroup", "lockgroup", "Lock group", "قفل گروه", "Group", GATED, cmd_lock_group,
         "قفل کردن گروه (فقط ادمین) — نیاز به تأیید دستی", verified=False,
         notes="قفل گروه: قفل همه برای همهٔ غیر ادمین‌ها — فقط ادمین‌ها می‌توانند ارسال کنند"),
    _cmd("unlockgroup", "unlockgroup", "Unlock group", "بازگشایی گروه", "Group", GATED, cmd_unlock_group,
         "بازگشایی گروه (فقط ادمین) — نیاز به تأیید دستی", verified=False,
         notes="بازگشایی گروه: همه می‌توانند پیام بفرستند"),
    _cmd("leave", "leave", "Leave", "خروج", "Group", GATED, cmd_leave,
         "خروج از گروه مجاز — نیاز به تأیید دستی", verified=False,
         notes="خروج از گروه مجاز — فقط بعد از تأیید"),
    _cmd("setusername", "setusername", "Set username", "تنظیم نام کاربری", "Account", GATED, cmd_setusername,
         "تنظیم نام کاربری حساب — نیاز به تأیید دستی", verified=False,
         notes="تغییر نام کاربری — نیاز به تأیید", takes_args=True),
    _cmd("status_off", "status off", "Status off", "وضعیت خاموش", "Account", GATED, cmd_status_off,
         "پاکسازی وضعیت ایموجی — نیاز به تأیید دستی", verified=False,
         notes="پاکسازی emoji statuses"),
    _cmd("status_on", "status on", "Status on", "وضعیت روشن", "Account", GATED, _gated,
         "تنظیم وضعیت ایموجی — فقط مستند", verified=False, implemented=False,
         notes="تنظیم وضعیت ایموجی پدیده پرمیوم — نیاز به تأیید"),
    _cmd("newstatus", "newstatus", "New status", "وضعیت جدید", "Account", GATED, _gated,
         "وضعیت جدید (اموجی رندوم) — فقط مستند", verified=False, implemented=False),
    _cmd("delstatus", "delstatus", "Delete status", "حذف وضعیت", "Account", GATED, _gated,
         "حذف وضعیت — فقط مستند", verified=False, implemented=False),
    _cmd("statuses", "statuses", "Statuses", "وضعیت ها", "Account", GATED, _gated,
         "لیست وضعیت‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_statuses", "clean statuses", "Clean statuses", "پاکسازی وضعیت ها", "Account", GATED, _gated,
         "پاکسازی وضعیت‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("setstatus", "setstatus", "Set status", "تنظیم وضعیت", "Account", GATED, _gated,
         "تنظیم وضعیت پرمیوم — فقط مستند", verified=False, implemented=False),
    _cmd("sfootball", "sfootball", "Football", "فوتبال", "Info", GATED, _gated,
         "وضعیت لیگ فوتبال — فقط مستند (سرویس خارجی)", verified=False, implemented=False),
    _cmd("OcrFa", "OcrFa", "Persian OCR", "خواندن متن فارسی", "Info", GATED, _gated,
         "خواندن متن فارسی از تصویر — فقط مستند (OCR)", verified=False, implemented=False),
    _cmd("buser", "buser", "Backup user", "بکاپ کاربر", "Info", GATED, _gated,
         "بکاپ پروفایل کاربر — فقط مستند", verified=False, implemented=False),
    _cmd("sgif", "sgif", "To GIF", "به گیف", "Media", GATED, _gated,
         "تبدیل به گیف — فقط مستند", verified=False, implemented=False),
    _cmd("stats_line", "امار", "Stats", "امار", "Info", GATED, _gated,
         "امار — فقط مستند (feature updated in 12.7.5)", verified=False, implemented=False),
    _cmd("deltitle", "Deltitle", "Delete title", "حذف عنوان", "Profile", GATED, _gated,
         "حذف عنوان پروفایل", verified=False, notes="حذف داده پروفایل — نیاز به تأیید دستی", implemented=False),
    _cmd("titles", "Titles", "List titles", "عناوین", "Profile", GATED, _gated,
         "نمایش عناوین پروفایل", verified=False, implemented=False),
    _cmd("clean_titles", "Clean Titles", "Clean titles", "پاکسازی عنوان‌ها", "Profile", GATED, _gated,
         "پاکسازی عناوین پروفایل", verified=False, notes="حذف داده پروفایل — نیاز به تأیید دستی", implemented=False),
    _cmd("title_on_off", "Title On-Off", "Title on-off", "عنوان روشن-خاموش", "Profile", GATED, _gated,
         "روشن/خاموش کردن عنوان", verified=False, implemented=False),
    _cmd("emojiall_on_off", "Emojiall On-Off", "Emoji on-off", "ایموجی روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب ایموجی پروفایل", verified=False, implemented=False),
    _cmd("boldall_on_off", "Boldall On-Off", "Bold on-off", "بولد روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب بولد پروفایل", verified=False, implemented=False),
    _cmd("italicall_on_off", "italicall On-Off", "Italic on-off", "ایتالیک روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب ایتالیک پروفایل", verified=False, implemented=False),
    _cmd("strikeall_on_off", "strikeall On-Off", "Strikethrough on-off", "استرایک روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب استرایک پروفایل", verified=False, implemented=False),
    _cmd("codeall_on_off", "codeall On-Off", "Code on-off", "کد روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب کد پروفایل", verified=False, implemented=False),
    _cmd("underlineall_on_off", "underlineall On-Off", "Underline on-off", "آندرلاین روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب آندرلاین پروفایل", verified=False, implemented=False),
    _cmd("mentionall_on_off", "mentionall On-Off", "Mention on-off", "امنشن روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب امنشن پروفایل", verified=False, implemented=False),
    _cmd("fontenall_on_off", "fontenall On-Off", "Font on-off", "فونت روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم فونت پروفایل", verified=False, implemented=False),
    _cmd("fontfaall_on_off", "fontfaall On-Off", "Persian font on-off", "فونت فارسی روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم فونت فارسی پروفایل", verified=False, implemented=False),
    _cmd("tagall_on_off", "tagall On-Off", "Tag on-off", "تگ روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم تگ پروفایل", verified=False, implemented=False),
    _cmd("signall_on_off", "signall On-Off", "Signature on-off", "امضا روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم امضای پروفایل", verified=False, implemented=False),
    _cmd("spoilerall_on_off", "spoilerall On-Off", "Spoiler on-off", "اسپویلر روشن-خاموش", "Profile", GATED, _gated,
         "تنظیم قالب اسپویلر پروفایل", verified=False, implemented=False),
    _cmd("setreaction", "setreaction", "Set reaction", "تنظیم واکنش", "Messages", GATED, _gated,
         "تنظیم واکنش بر پیام‌های حساب", verified=False, notes="اقدامی روی پیام‌های حساب — تأیید دستی", implemented=False),
    _cmd("delreaction", "delreaction", "Delete reaction", "حذف واکنش", "Messages", GATED, _gated,
         "حذف واکنش", verified=False, implemented=False),
    _cmd("setreactionall", "setreactionall", "Set all reactions", "تنظیم واکنش همگانی", "Messages", GATED, _gated,
         "تنظیم واکنش بر همه پیام‌ها — بسیار خطرناک", verified=False,
         notes="تنظیم واکنش بر روی همگان — فقط با تأیید صریح", implemented=False),
    _cmd("delreactionall", "delreactionall", "Delete all reactions", "حذف واکنش همگانی", "Messages", GATED, _gated,
         "حذف واکنش همگانی — بسیار خطرناک", verified=False,
         notes="حذف واکنش‌های همگان — فقط با تأیید صریح", implemented=False),
    _cmd("setremoji", "setremoji", "Set emoji", "تنظیمات ایموجی", "Messages", GATED, _gated,
         "تنظیم ایموجی واکنش", verified=False, implemented=False),
    _cmd("setforcejoin", "setforcejoin", "Set forced join", "عضویت اجباری", "Group", GATED, _gated,
         "تنظیم عضویت اجباری", verified=False, notes="تغییر تنظیمات گروه — تأیید دستی", implemented=False),
    _cmd("forcejoin", "forcejoin On-Off", "Forced join on-off", "عضویت اجباری روشن-خاموش", "Group", GATED, _gated,
         "روشن/خاموش کردن عضویت اجباری", verified=False, implemented=False),
    _cmd("setforcejoinchat", "setforcejoinchat", "Set forced join chat", "چت عضویت اجباری", "Group", GATED, _gated,
         "تنظیم چتی که باید عضو شود", verified=False, implemented=False),
    _cmd("setforcejointimer", "setforcejointimer", "Set forced join timer", "زمان عضویت اجباری", "Group", GATED, _gated,
         "تنظیم زمان عضویت اجباری", verified=False, implemented=False),
    _cmd("setforcejoinsleep", "setforcejoinsleep", "Set forced join sleep", "عضویت اجباری ارام", "Group", GATED, _gated,
         "تنظیم عضویت اجباری آرام", verified=False, implemented=False),
    _cmd("forcejoinsave", "forcejoinsave On-Off", "Forced join save on-off", "ذخیره عضویت اجباری", "Group", GATED, _gated,
         "روشن/خاموش کردن ذخیره عضویت اجباری", verified=False, implemented=False),
    _cmd("forcejoinsleep", "forcejoinsleep On-Off", "Forced join sleep on-off", "عضویت اجباری آرام روشن-خاموش", "Group", GATED, _gated,
         "روشن/خاموش کردن عضویت اجباری آرام", verified=False, implemented=False),
    _cmd("tsave", "set tsave realm", "Set timed save realm", "ذخیره زمان‌دار ریلم", "Automation", GATED, _gated,
         "تنظیم ذخیره زمان‌دار ریلم", verified=False, implemented=False),
    _cmd("saveprofile", "set saveprofile realm", "Set profile save realm", "ذخیره پروفایل ریلم", "Automation", GATED, _gated,
         "تنظیم ذخیره پروفایل ریلم", verified=False, implemented=False),
    _cmd("save", "set save realm", "Set save realm", "ذخیره ریلم", "Automation", GATED, _gated,
         "تنظیم ذخیره ریلم", verified=False, implemented=False),
    _cmd("savepv", "set savepv realm", "Set PV save realm", "ذخیره پیوی ریلم", "Automation", GATED, _gated,
         "تنظیم ذخیره پیوی ریلم", verified=False, implemented=False),
    _cmd("savedelete", "set savedelete realm", "Set delete-save realm", "ذخیره حذف ریلم", "Automation", GATED, _gated,
         "تنظیم ذخیره حذف ریلم — خطرناک", verified=False, notes="حذف داده — فقط با تأیید صریح", implemented=False),
    _cmd("saveedit", "set saveedit realm", "Set edit-save realm", "ذخیره ویرایش ریلم", "Automation", GATED, _gated,
         "تنظیم ذخیره ویرایش ریلم", verified=False, implemented=False),
    _cmd("antilogin", "set antilogin realm", "Set antilogin realm", "انتی لاگین ریلم", "Account", GATED, _gated,
         "تنظیم انتی لاگین ریلم", verified=False, implemented=False),
    _cmd("set_forcejoinsave", "set forcejoinsave realm", "Set forcejoin save realm", "ذخیره عضویت اجباری ریلم", "Group", GATED, _gated,
         "تنظیم ذخیره عضویت اجباری ریلم", verified=False, implemented=False),
    _cmd("trmode", "set trmode realm", "Set translate mode realm", "حالت ترجمه ریلم", "Automation", GATED, _gated,
         "تنظیم حالت ترجمه ریلم", verified=False, implemented=False),
]


EXCLUDED_COMMANDS: list[Command] = [
    _cmd("copycontent", "copycontent", "Copy content", "کپی محتوا", "Excluded", EXCLUDED, None,
         "کپی مکررات از کانال‌های بسته — حذف‌شده؛ نقض حق نشر/حریم محتوای دیگران", verified=False,
         notes="کپی محتوای کانال‌های که کپی را بسته — حریم محتوای دیگران — حذف شده"),
    _cmd("attack", "attack", "Attack", "حمله", "Excluded", EXCLUDED, None,
         "دستور شمارش/حمله — حذف‌شده؛ برای مصونیت لیست شد", verified=False,
         notes="دستور حمله/شمارش غیرمجاز و غیرقابل تأیید؛ حذف شده"),
    _cmd("autoaccept", "Autoaccept on-off", "Auto-accept", "تأیید خودکار", "Excluded", EXCLUDED, None,
         "تأیید خودکار درخواست عضویت — حذف‌شده؛ خطرناک", verified=False,
         notes="تأیید درخواست‌های ناشناس برای عضویت — حذف شده"),
    _cmd("getreport", "getreport", "Get report", "دریافت ریپورت", "Excluded", EXCLUDED, None,
         "دریافت ریپورت کاربر دیگر — حذف‌شده؛ غیرقابل تأیید", verified=False),
    _cmd("getjoinrequests", "getjoinrequests", "Get join requests", "دریافت لیست درخواست", "Excluded", EXCLUDED, None,
         "دریافت لیست درخواست‌های عضویت ناشناس — حذف‌شده؛ نامعتبر", verified=False),
    _cmd("pmeme", "Pmeme", "Persian meme", "پرشین میم", "Excluded", EXCLUDED, None,
         "میم Persian — سرویس خارجی؛ غیرقابل اجرا در sandbox", verified=False),
    _cmd("sedit", "sedit", "Sedit", "ویرایش", "Excluded", EXCLUDED, None,
         "ویرایش پروفایل — غیرقابل تأیید؛ حذف‌شده", verified=False),
    _cmd("sreplace", "sreplace", "Sreplace", "جایگزین", "Excluded", EXCLUDED, None,
         "جایگزینی متن — حذف‌شده؛ غیرقابل تأیید", verified=False),
    _cmd("delprofile", "delprofile", "Delete profile", "حذف پروفایل", "Excluded", EXCLUDED, None,
         "حذف پروفایل — حذف‌شده؛ نامعتبر", verified=False),
    _cmd("gtweet", "Gtweet", "Get tweet", "دریافت توییت", "Excluded", EXCLUDED, None,
         "دریافت توییت از سرویس خارجی — غیرقابل اجرا", verified=False),
    _cmd("gmusic", "Gmusic", "Get music", "دریافت اهنگ", "Excluded", EXCLUDED, None,
         "دریافت اهنگ از سرویس خارجی — غیرقابل اجرا", verified=False),
    _cmd("searchmusic", "searchmusic", "Search music", "جست و جو اهنگ", "Excluded", EXCLUDED, None,
         "جست‌و‌جو اهنگ از سرویس خارجی — غیرقابل اجرا", verified=False),
]


# ---------------------------------------------------------------------------
# Lookup helpers
# ---------------------------------------------------------------------------

ALL_COMMANDS: list[Command] = SAFE_COMMANDS + GATED_COMMANDS + EXCLUDED_COMMANDS

_BY_SYNTAX: dict[str, Command] = {}
for _c in ALL_COMMANDS:
    for _t in (_c.triggers or []):
        _BY_SYNTAX[_t] = _c                    # exact (case-sensitive)
        _BY_SYNTAX[_t.lower()] = _c            # lowercase fallback
    _BY_SYNTAX[_c.id] = _c


def find_command(text: str) -> Command | None:
    """Find a command by its exact/prefix match (case-sensitive first, then
    case-insensitive). Returns None if no match."""
    t = (text or "").strip()
    if not t:
        return None
    low = t.lower()
    # exact case-sensitive match first
    cmd = _BY_SYNTAX.get(t)
    if cmd is not None and t in cmd.triggers:
        return cmd
    # exact case-insensitive match
    cmd = _BY_SYNTAX.get(low)
    if cmd is not None:
        return cmd
    # prefix match on arg-taking commands (SAFE or GATED)
    best_cmd = None
    best_len = -1
    for _c in ALL_COMMANDS:
        if not _c.takes_args:
            continue
        for _t in _c.triggers:
            tl = _t.lower()
            if low == tl:
                return _c
            if low.startswith(tl + " ") and len(tl) > best_len:
                best_cmd, best_len = _c, len(tl)
            elif tl == "randnum" and low.startswith(tl) and len(tl) > best_len:
                best_cmd, best_len = _c, len(tl)
    return best_cmd


def find_command_args(text: str) -> tuple[Command | None, str]:
    """Return (command, args) — args is the text after the matched trigger."""
    t = (text or "").strip()
    if not t:
        return None, ""
    cmd = find_command(t)
    if cmd is None:
        return None, t
    low = t.lower()
    for trig in sorted(cmd.triggers, key=len, reverse=True):
        tl = trig.lower()
        if low == tl:
            return cmd, ""
        # randnum: args concatenated right after trigger
        if cmd.id == "randnum" and low.startswith(tl) and len(t) > len(tl):
            return cmd, t[len(tl):].strip()
        if low.startswith(tl + " "):
            return cmd, t[len(trig):].strip()
    return cmd, t


def safe_commands() -> list[Command]:
    return [c for c in ALL_COMMANDS if c.safety == SAFE]


def gated_commands() -> list[Command]:
    return [c for c in ALL_COMMANDS if c.safety == GATED]


def excluded_commands() -> list[Command]:
    return [c for c in ALL_COMMANDS if c.safety == EXCLUDED]


def stats() -> dict:
    return {
        "safe": len(safe_commands()),
        "gated": len(gated_commands()),
        "excluded": len(excluded_commands()),
        "total": len(ALL_COMMANDS),
    }
