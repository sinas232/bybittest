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
# 2018-era AroxSelf commands
# ---------------------------------------------------------------------------

async def cmd_age(ctx: CommandContext, args: str) -> str:
    """Age of a birth date (Jalali or Gregorian) — pure computation."""
    from datetime import date
    from app.selfbot.jalali import parse_jalali_str, jalali_to_gregorian
    import re
    text = (args or "").strip()
    gy = gm = gd = None

    # AroxSelf syntax is usually DD/MM/YYYY (jalali); accept several formats.
    # Decide jalali vs Gregorian by the year: 1300–1500 -> jalali, else Gregorian.
    parts = text.replace("-", "/").replace(".", "/").split("/")
    parts = [p.strip() for p in parts]
    if len(parts) == 3:
        try:
            n = [int(p) for p in parts]
            if 1 <= n[0] <= 31 and 1 <= n[1] <= 12 and n[2] >= 1000:
                # DD/MM/YYYY — DD and month first, AroxSelf/Jalali style
                gd, gm, jy = n[0], n[1], n[2]
                if 1300 <= jy <= 1500:
                    gregorian = jalali_to_gregorian(jy, gm, gd)
                    if gregorian:
                        gy, gm, gd = gregorian.year, gregorian.month, gregorian.day
                else:
                    gy, gm, gd = jy, gm, gd  # Gregorian DD/MM/YYYY
            elif n[0] >= 1000:
                # YYYY/MM/DD
                jy, gm, gd = n[0], n[1], n[2]
                if 1300 <= jy <= 1500:
                    gregorian = jalali_to_gregorian(jy, gm, gd)
                    if gregorian:
                        gy, gm, gd = gregorian.year, gregorian.month, gregorian.day
                else:
                    gy, gm, gd = jy, gm, gd
        except ValueError:
            pass
        if gy is None:
            # Gregorian YYYY/MM/DD fallback
            m = re.fullmatch(r"(\d{4})[/-](\d{1,2})[/-](\d{1,2})", text)
            if m:
                gy, gm, gd = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if gy is None or gm is None or gd is None:
        return "⚠️ مثال: age 27/7/1378 — تاریخ تولد را وارد کنید."
    try:
        birth = date(gy, gm, gd)
    except ValueError:
        return "⚠️ تاریخ نامعتبر است."
    today = date.today()
    if birth > today:
        return "⚠️ تاریخ تولد در آینده است."
    age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
    delta = today - birth
    return (f"🎂 سن شما {age} ساله است ({delta.days} روز از تاریخ تولد گذشت).\n"
            f"📅 تاریخ ثُبوت (میلادی): {birth.isoformat()}")

async def cmd_unmute_all(ctx: CommandContext, args: str) -> str:
    """Unmute the group (restore all permissions) — alias of unlockgroup."""
    return await cmd_unlock_group(ctx, args)

async def cmd_repin(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        me = await client.get_me()
        latest = None
        async for m in client.iter_messages(group, limit=20):
            if getattr(m, "sender_id", None) == me.id:
                latest = m
                break
    except Exception as e:
        return f"⚠️ خطا در خواندن پیام‌ها: {e}"
    if latest is None:
        return "⚠️ پیام شما (برای پین) یافت نشد."
    try:
        await client.pin_message(group, latest.id)
    except Exception as e:
        return f"⚠️ خطا در پین: {e}"
    return "📌 آخرین پیام شما در گروه پین شد."

async def cmd_delmychat(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        me = await client.get_me()
        messages = [m for m in await client.get_messages(group, limit=50)
                    if getattr(m, "sender_id", None) == me.id]
    except Exception as e:
        return f"⚠️ خطا در خواندن پیام‌ها: {e}"
    ids = [m.id for m in messages]
    if not ids:
        return "✅ پیام‌های شما یافت نشدند (لیست خالی)."
    try:
        await client.delete_messages(group, ids)
    except Exception as e:
        return f"⚠️ خطا در پاکسازی پیام‌ها: {e}"
    return f"✅ {len(ids)} پیام خودتان از گروه پاکسازی شدند."

async def cmd_typing(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    target = (args or "").strip()
    try:
        async with client.action(group, "typing"):
            import asyncio
            await asyncio.sleep(4)
    except Exception as e:
        return f"⚠️ خطا در تایپینگ: {e}"
    return "⌨️ حالت تایپینگ برای گروه فعال شد (برای چند ثانیه)."

async def cmd_untyping(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        await client.action(group, "cancel")
    except Exception as e:
        return f"⚠️ خطا در قطع تایپینگ: {e}"
    return "⌨️ حالت تایپینگ قطع شد."

async def cmd_clean_bots(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    group = getattr(ctx, "group", None)
    if client is None or group is None:
        return "⚠️ اتصال گروه ثبت نشده است."
    try:
        bot_ids = []
        async for m in client.iter_messages(group, limit=60):
            sender = getattr(m, "sender", None)
            if sender is not None and getattr(sender, "bot", False):
                bot_ids.append(m.id)
    except Exception as e:
        return f"⚠️ خطا در خواندن پیام‌ها: {e}"
    if not bot_ids:
        return "✅ پیامی از ربات‌ها یافت نشد."
    try:
        await client.delete_messages(group, bot_ids)
    except Exception as e:
        return f"⚠️ خطا در حذف پیام ربات‌ها: {e}"
    return f"✅ {len(bot_ids)} پیام ربات از گروه حذف شد."

async def cmd_sinfo(ctx: CommandContext, args: str) -> str:
    client = getattr(ctx, "client", None)
    if client is None:
        return "⚠️ اتصال ثبت نشده است."
    target = (args or "").strip()
    if not target:
        return "⚠️ مثال: sinfo @username یا ID — شناسه را وارد کنید."
    try:
        entity = await client.get_entity(target)
    except Exception as e:
        return f"⚠️ خطا در دریافت اطلاعات: {e}"
    name = (f"{getattr(entity, 'first_name', '') or ''} {getattr(entity, 'last_name', '') or ''}".strip()
            or getattr(entity, "title", None) or "—")
    uname = getattr(entity, "username", None)
    uname_s = f"@{uname}" if uname else "—"
    about = getattr(entity, "about", None) or "—"
    is_bot = getattr(entity, "bot", False)
    return (f"👤 <b>اطلاعات کاربر</b>\n"
            f"نام: {name}\n"
            f"نام کاربری: {uname_s}\n"
            f"شناسه: {getattr(entity, 'id', '—')}\n"
            f"ربات: {'بله' if is_bot else 'خیر'}\n"
            f"بیو: {about}")

# ---------------------------------------------------------------------------
# Gated handlers — stub (approval required; not auto-run)
# ---------------------------------------------------------------------------

async def _gated(ctx: CommandContext, args: str) -> str:
    # replaced by the runner: never executed in this default path
    return ""

async def _not_implemented(ctx: CommandContext, args: str) -> str:
    # Only for SAFE commands that are documented but not implemented in this
    # stack — honest "not implemented", never fake success.
    return "⚠️ این دستور در این نسخه اجرا نشد — مستند از کانال @AroxSelf (نه تست‌شده)"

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
    _cmd("age", "age", "Age", "سن", "Info", SAFE, cmd_age,
         "محاسبهٔ سن بر اساس تاریخ تولد (جلالی یا میلادی)", verified=True, takes_args=True,
         notes="سینتکس جلالی: age 27/7/1378 (DD/MM/YYYY) و فرمت‌ها دیگر هم پشتیانی می‌شوند"),
    _cmd("sinfo", "sinfo", "Sinfo", "اطلاعات کاربر", "Info", SAFE, cmd_sinfo,
         "نمایش اطلاعات کاربر (نام، نام کاربری، شناسه، بیو) — خواندن اطلاعات عمومی", verified=False, takes_args=True,
         notes="خواندن اطلاعات عمومی کاربر/گروه — SAFE (فقط خوانش)"),
    _cmd("typing", "typing", "Typing", "تایپینگ", "Basic", SAFE, cmd_typing,
         "فعال‌سازی حالت تایپینگ برای گروه (چند ثانیه)", verified=False,
         notes="حالت تایپینگ فقط برای چند ثانیه — اثر جانبی ندارد"),
    _cmd("untyping", "untyping", "Untyping", "قطع تایپینگ", "Basic", SAFE, cmd_untyping,
         "قطع حالت تایپینگ", verified=False),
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
    # ------------------------- 2018-era AroxSelf commands -------------------------
    _cmd("unmuteall", "unmute all", "Unmute all", "بازگشایی همهٔ گروه", "Group", GATED, cmd_unmute_all,
         "بازگشایی گروه و حذف قفل همهٔ غیر ادمین‌ها — نیاز به تأیید دستی", verified=False,
         notes="بازگشایی گروه: همان بازگشایی همهٔ پیام‌رسانی (همهٔ کاربران می‌توانند پیام بفرستند)"),
    _cmd("repin", "repin", "Repin", "بازپین", "Group", GATED, cmd_repin,
         "پین مجدد آخرین پیام حساب در گروه — نیاز به تأیید دستی", verified=False,
         notes="پین پیام حساب در گروه — نیاز به تأیید"),
    _cmd("delmychat", "delmychat", "Delete mine", "حذف پیام های خودم", "Group", GATED, cmd_delmychat,
         "حذف آخرین پیام‌های حساب از گروه — نیاز به تأیید دستی", verified=False,
         notes="حذف پیام‌های خود حساب — نیاز به تأیید"),
    _cmd("cleanbots", "clean bots", "Clean bots", "پاکسازی ربات ها", "Group", GATED, cmd_clean_bots,
         "حذف پیام‌های ربات‌ها از گروه — نیاز به تأیید دستی", verified=False,
         notes="حذف پیام‌های ربات — نیاز به تأیید"),
    # ----- documented-only stubs (2018-era AroxSelf) -----
    _cmd("sfilter", "sfilter", "Set filter", "تنظیم فیلتر", "Filters", GATED, _gated,
         "تنظیم فیلتر پیام در گروه — فقط مستند (در این نسخه پیاده‌سازی نشده)",
         verified=False, implemented=False),
    _cmd("sdelfilter", "sdelfilter", "Delete filter", "حذف فیلتر", "Filters", GATED, _gated,
         "حذف فیلتر — فقط مستند", verified=False, implemented=False),
    _cmd("sfilterlist", "sfilterlist", "Filter list", "لیست فیلترها", "Filters", GATED, _gated,
         "لیست فیلترهای تنظیم‌شده — فقط مستند", verified=False, implemented=False),
    _cmd("clean_sfilterlist", "clean sfilterlist", "Clean filter list", "پاکسازی لیست فیلترها", "Filters", GATED, _gated,
         "پاکسازی لیست فیلترها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_blocklist", "clean blocklist", "Clean blocklist", "پاکسازی لیست سیاه", "Filters", GATED, _gated,
         "پاکسازی لیست سیاه — فقط مستند", verified=False, implemented=False),
    _cmd("muteall", "muteall", "Mute all", "سکوت همگانی", "Group", GATED, _gated,
         "سکوت همگانی گروه با مدت‌زمان — فقط مستند", verified=False, notes="تغییر تنظیمات گروه — تأیید دستی", implemented=False),
    _cmd("pin", "pin", "Pin", "پین", "Group", GATED, _gated,
         "پین پیام/مدت‌زمان — فقط مستند", verified=False, implemented=False),
    _cmd("getm", "getm", "Get missing", "دریافت گمشده‌گان", "Info", GATED, _gated,
         "دریافت لیست گمشده‌گان/قفل‌شدگان — فقط مستند", verified=False, implemented=False),
    _cmd("setmonshitext", "setmonshitext", "Set monitor text", "تنظیم متن مانیتور", "Account", GATED, _gated,
         "تنظیم متن مانیتور پروفایل — فقط مستند", verified=False, implemented=False),
    _cmd("proxy", "proxy", "Proxy", "پراکسی", "Account", GATED, _gated,
         "تنظیم پراکسی حساب — فقط مستند (نیاز به زیرساخت پراکسی)", verified=False,
         notes="پراکسی حساب — پیکربندی خارج از این نسخه", implemented=False),
    _cmd("mame", "mame", "Mame", "مام", "Excluded", GATED, _gated,
         "مام — فرمان نامشخص 2018 — فقط مستند", verified=False,
         notes="دستور نامشخص/نامعتبر 2018 — مستند فقط", implemented=False),
    _cmd("setquicksudo", "setquicksudo", "Quick sudo", "چوب سریع sudo", "QuickReplies", GATED, _gated,
         "تنظیم چوب سریع sudo — فقط مستند", verified=False, implemented=False),
    _cmd("delquicksudo", "delquicksudo", "Delete quick sudo", "حذف چوب سریع sudo", "QuickReplies", GATED, _gated,
         "حذف چوب سریع sudo — فقط مستند", verified=False, implemented=False),
    _cmd("quicklistsudo", "quicklistsudo", "Quick sudo list", "لیست چوب sudo", "QuickReplies", GATED, _gated,
         "لیست چوب sudo‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_quicklistsudo", "clean quicklistsudo", "Clean quick sudo list", "پاکسازی لیست sudo", "QuickReplies", GATED, _gated,
         "پاکسازی لیست چوب sudo — فقط مستند", verified=False, implemented=False),
    _cmd("setquickpvgif", "setquickpvgif", "Quick PV GIF", "چوب PV گیف", "QuickReplies", GATED, _gated,
         "تنظیم چوب PV گیف — فقط مستند", verified=False, implemented=False),
    _cmd("delquickpvgif", "delquickpvgif", "Delete quick PV GIF", "حذف چوب PV گیف", "QuickReplies", GATED, _gated,
         "حذف چوب PV گیف — فقط مستند", verified=False, implemented=False),
    _cmd("quicklistpvgif", "quicklistpvgif", "Quick PV GIF list", "لیست چوب PV گیف", "QuickReplies", GATED, _gated,
         "لیست چوب PV گیف‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_quicklistpvgif", "clean quicklistpvgif", "Clean PV GIF list", "پاکسازی لیست PV گیف", "QuickReplies", GATED, _gated,
         "پاکسازی لیست چوب PV گیف — فقط مستند", verified=False, implemented=False),
    _cmd("setquickgif", "setquickgif", "Quick GIF", "چوب گیف", "QuickReplies", GATED, _gated,
         "تنظیم چوب گیف — فقط مستند", verified=False, implemented=False),
    _cmd("delquickgif", "delquickgif", "Delete quick GIF", "حذف چوب گیف", "QuickReplies", GATED, _gated,
         "حذف چوب گیف — فقط مستند", verified=False, implemented=False),
    _cmd("quicklistgif", "quicklistgif", "Quick GIF list", "لیست چوب گیف", "QuickReplies", GATED, _gated,
         "لیست چوب گیف‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_quicklistgif", "clean quicklistgif", "Clean GIF list", "پاکسازی لیست گیف", "QuickReplies", GATED, _gated,
         "پاکسازی لیست چوب گیف — فقط مستند", verified=False, implemented=False),
    _cmd("setquickpvstic", "setquickpvstic", "Quick PV stic", "چوب PV stic", "QuickReplies", GATED, _gated,
         "تنظیم چوب PV stic — فقط مستند", verified=False, implemented=False),
    _cmd("delquickpvstic", "delquickpvstic", "Delete quick PV stic", "حذف چوب PV stic", "QuickReplies", GATED, _gated,
         "حذف چوب PV stic — فقط مستند", verified=False, implemented=False),
    _cmd("quicklistpvstic", "quicklistpvstic", "Quick PV stic list", "لیست چوب PV stic", "QuickReplies", GATED, _gated,
         "لیست چوب PV stic‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_quicklistpvstic", "clean quicklistpvstic", "Clean PV stic list", "پاکسازی لیست PV stic", "QuickReplies", GATED, _gated,
         "پاکسازی لیست چوب PV stic — فقط مستند", verified=False, implemented=False),
    _cmd("setquickstic", "setquickstic", "Quick stic", "چوب stic", "QuickReplies", GATED, _gated,
         "تنظیم چوب stic — فقط مستند", verified=False, implemented=False),
    _cmd("delquickstic", "delquickstic", "Delete quick stic", "حذف چوب stic", "QuickReplies", GATED, _gated,
         "حذف چوب stic — فقط مستند", verified=False, implemented=False),
    _cmd("quickliststic", "quickliststic", "Quick stic list", "لیست چوب stic", "QuickReplies", GATED, _gated,
         "لیست چوب stic‌ها — فقط مستند", verified=False, implemented=False),
    _cmd("clean_quickliststic", "clean quickliststic", "Clean stic list", "پاکسازی لیست stic", "QuickReplies", GATED, _gated,
         "پاکسازی لیست چوب stic — فقط مستند", verified=False, implemented=False),
    _cmd("setcard", "setcard", "Set card", "تنظیم کارت", "Profiling", GATED, _gated,
         "تنظیم کارت پروفایل — فقط مستند", verified=False, notes="تغییر تنظیمات پروفایل — تأیید دستی", implemented=False),
    _cmd("crad", "Crad", "Crad", "کراد", "Profiling", GATED, _gated,
         "کراد پروفایل — فقط مستند", verified=False, implemented=False),
    _cmd("texter", "texter", "Texter", "متن همگانی", "Profiling", GATED, _gated,
         "مدیریت متن همگانی پروفایل (on/off) — فقط مستند", verified=False, implemented=False),
    _cmd("settexter", "settexter", "Set texter", "تنظیم متن همگانی", "Profiling", GATED, _gated,
         "تنظیم متن همگانی پروفایل — فقط مستند", verified=False, implemented=False),
    _cmd("gettexter", "gettexter", "Get texter", "دریافت متن همگانی", "Profiling", GATED, _gated,
         "دریافت متن همگانی پروفایل — فقط مستند", verified=False, implemented=False),
    _cmd("fonten", "fonten", "Font on/off", "فونت روشن-خاموش", "Profiling", GATED, _gated,
         "روشن/خاموش کردن فونت پروفایل — فقط مستند", verified=False, implemented=False),
    _cmd("setlovtext", "setlovtext", "Set lov text", "تنظیم متن לוو", "Profiling", GATED, _gated,
         "تنظیم متن לוو پروفایل — فقط مستند", verified=False, implemented=False),
    _cmd("clean_deleted", "clean deleted", "Clean deleted", "پاکسازی حذف‌ها", "Messages", GATED, _gated,
         "پاکسازی حذف‌شده‌گان — فقط مستند", verified=False, implemented=False),
    _cmd("spromote", "spromote", "Spromote", "ارتقا", "Group", GATED, _gated,
         "ارتقای عضو به ادمین — فقط مستند", verified=False, notes="ارتقای ادمین — تأیید دستی", implemented=False),
    _cmd("sdemote", "sdemote", "Sdemote", "تنزل", "Group", GATED, _gated,
         "تنزل ادمین — فقط مستند", verified=False, notes="تنزل ادمین — تأیید دستی", implemented=False),
    _cmd("managerlist", "managerlist", "Manager list", "لیست مدیریت", "Group", GATED, _gated,
         "لیست مدیران گروه — فقط مستند", verified=False, implemented=False),
    _cmd("clean_managerlist", "clean managerlist", "Clean manager list", "پاکسازی لیست مدیریت", "Group", GATED, _gated,
         "پاکسازی لیست مدیریت — فقط مستند", verified=False, implemented=False),
    _cmd("clean_videolist", "clean videolist", "Clean video list", "پاکسازی لیست ویدیو", "Messages", GATED, _gated,
         "پاکسازی لیست ویدیو — فقط مستند", verified=False, implemented=False),
    _cmd("clean_lovelist", "clean lovelist", "Clean love list", "پاکسازی لیست علاقه", "Messages", GATED, _gated,
         "پاکسازی لیست علاقه — فقط مستند", verified=False, implemented=False),
    _cmd("clean_musiclist", "clean musiclist", "Clean music list", "پاکسازی لیست موسیقی", "Messages", GATED, _gated,
         "پاکسازی لیست موسیقی — فقط مستند", verified=False, implemented=False),
    _cmd("srank", "srank", "Srank", "سرنگ", "Messages", GATED, _gated,
         "رتبه‌بندی پیام‌های گروه — فقط مستند", verified=False, implemented=False),
    _cmd("sslink", "sslink", "Slink", "لینک اشتراک", "Links", GATED, _gated,
         "لینک اشتراک گروه — فقط مستند", verified=False, implemented=False),
    _cmd("leftallgroups", "leftallgroups", "Leave all groups", "خروج از همهٔ گروه ها", "Group", GATED, _gated,
         "خروج از همهٔ گروه‌ها (~۳۰ گروه در هر اجرا) — فقط مستند", verified=False,
         notes="خروج گروهی عمده — فقط با تأیید صریح", implemented=False),
    _cmd("swrite", "swrite", "Swrite", "سرایتن", "Messages", GATED, _gated,
         "نوشتن متن سفارشی در گروه — فقط مستند", verified=False, implemented=False),
    _cmd("setpm", "setpm", "Set PM", "تنظیم پیام خصوصی", "Messages", GATED, _gated,
         "تنظیم پیام خصوصی — فقط مستند", verified=False, implemented=False),
    _cmd("delpm", "delpm", "Delete PM", "حذف پیام خصوصی", "Messages", GATED, _gated,
         "حذف پیام خصوصی — فقط مستند", verified=False, implemented=False),
    _cmd("pmlist", "pmlist", "PM list", "لیست پیام خصوصی", "Messages", GATED, _gated,
         "لیست پیام خصوصی — فقط مستند", verified=False, implemented=False),
    _cmd("clean_pmlist", "clean pmlist", "Clean PM list", "پاکسازی لیست خصوصی", "Messages", GATED, _gated,
         "پاکسازی لیست پیام خصوصی — فقط مستند", verified=False, implemented=False),
    _cmd("typinglist", "Typinglist", "Typing list", "لیست تایپینگ", "Basic", GATED, _gated,
         "لیست تایپینگ‌کنندگان — فقط مستند", verified=False, implemented=False),
    _cmd("clean_typinglist", "clean typinglist", "Clean typing list", "پاکسازی لیست تایپینگ", "Basic", GATED, _gated,
         "پاکسازی لیست تایپینگ — فقط مستند", verified=False, implemented=False),
    _cmd("savepv_onoff", "savepv", "Save PV", "ذخیره پیوی", "Automation", GATED, _gated,
         "روشن/خاموش کردن ذخیره پیوی — فقط مستند", verified=False, implemented=False,
         notes="روشن/خاموش ذخیره پیوی (2018) — متفاوت از دستور set savepv realm"),
    _cmd("requer", "requer", "Requirer", "ریکوئر", "Automation", GATED, _gated,
         "ریکوئر (tag-grabber) — فقط مستند", verified=False, notes="دستور tag-grabber از 2018 — مستند فقط", implemented=False),
    _cmd("sarz", "sarz", "SarZ", "سرز", "Info", GATED, _gated,
         "سرویس تبدیل ارز — فقط مستند", verified=False, implemented=False),
    _cmd("sinsta", "sinsta", "Sinsta", "سینستا", "Links", GATED, _gated,
         "سینستا (لینک اینستاگرام) — فقط مستند", verified=False, implemented=False),
    _cmd("ssenem", "ssenem", "Set enemy", "تنظیم دشمن", "Profiles", GATED, _gated,
         "تنظیم دشمن — فقط مستند", verified=False, implemented=False),
    _cmd("delsenem", "del senem", "Delete enemy", "حذف دشمن", "Profiles", GATED, _gated,
         "حذف دشمن — فقط مستند", verified=False, implemented=False),
    _cmd("ssenemyfriend", "ssenemyfriend", "Set enemy friend", "تنظیم دوست دشمن", "Profiles", GATED, _gated,
         "تنظیم دوست دشمن — فقط مستند", verified=False, implemented=False),
    _cmd("delsenemfriend", "del senemfriend", "Delete enemy friend", "حذف دوست دشمن", "Profiles", GATED, _gated,
         "حذف دوست دشمن — فقط مستند", verified=False, implemented=False),
    _cmd("tr", "Tr", "Translate", "ترجمه", "Basic", GATED, _gated,
         "ترجمه متن — فقط مستند (سرویس خارجی)", verified=False,
         notes="سرویس ترجمه خارجی — مستند فقط", implemented=False),
    _cmd("down", "down", "Down", "دانلود", "Links", GATED, _gated,
         "دانلود لینک اینستاگرام — فقط مستند", verified=False, implemented=False),
    _cmd("sinfo_reply", "sinfo reply", "Sinfo reply", "اطلاعات کاربر (پاسخ)", "Info", GATED, _gated,
         "sinfo به شکل پاسخ/ارسال در گروه — فقط مستند", verified=False, implemented=False),

    # ----------------- 2019-era AroxSelf commands (posts 95-183) -----------------
    _cmd("addbots", "addbots", "Add bots", "افزودن ربات ها", "Group", GATED, _gated,

         "افزودن ربات‌های کمکی به گروه — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("checkbots", "checkbots", "Check bots", "چک ربات ها", "Group", GATED, _gated,

         "چک دسته‌بندی ربات‌ها — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("check", "check", "Check", "چک", "Basic", GATED, _gated,

         "چک وضعیت اکانت/وضعیت کاربر — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("link", "link", "Link", "لینک", "Links", GATED, _gated,

         "دریافت لینک گروه — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("delall", "delall", "Delete all", "حذف همه", "Messages", GATED, _gated,

         "پاکسازی همهٔ پیام‌ها از یک کاربر — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("del", "del NUM", "Delete messages", "حذف N پیام", "Messages", GATED, _gated,

         "حذف یک پیام با ریپلی، یا حذف N پیام اخیر — فقط مستند (2019)", verified=False,
         takes_args=True, triggers=["del"], implemented=False),
    _cmd("kick", "kick", "Kick", "اخراج", "Group", GATED, _gated,

         "اخراج کاربر — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("silent", "silent", "Mute user", "سکوت کاربر", "Group", GATED, _gated,

         "ساکت کردن کاربر — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("unsilent", "unsilent", "Unmute user", "لغو سکوت کاربر", "Group", GATED, _gated,

         "لغو سکوت کاربر — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("silentlist", "silentlist", "Muted list", "لیست سکوت", "Group", GATED, _gated,

         "مشاهدهٔ لیست سکوت‌شده‌گان — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("clean_silentlist", "clean silentlist", "Clean muted list", "پاکسازی لیست سکوت", "Group", GATED, _gated,

         "پاکسازی لیست سکوت — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("rmsgs", "rmsgs", "Remove messages", "حذف پیام ها", "Messages", GATED, _gated,

         "پاکسازی پیام‌های گروه — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("cm", "cm", "Clear members", "پاکسازی اعضا", "Group", GATED, _gated,

         "پاکسازی کاربران — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("inv", "inv", "Invite", "دعوت", "Group", GATED, _gated,

         "دعوت به گروه (ریپلی) — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("sos", "sos", "SOS list", "افزودن مخاطبین", "Profiles", GATED, _gated,

         "افزودن مخاطبین سلف — فقط مستند (2019)", verified=False, implemented=False),
    _cmd("setquick", "setquick CMD ANS", "Quick reply", "تنظیم پاسخ سریع", "QuickReplies", GATED, _gated,

         "تنظیم پاسخ سریع — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['setquick']),
    _cmd("delquick", "delquick CMD", "Delete quick", "حذف پاسخ سریع", "QuickReplies", GATED, _gated,

         "حذف پاسخ سریع (CMD) یا حذف همهٔ پاسخ‌های سریع — فقط مستند (2019/2021)", verified=False,
         takes_args=True, triggers=["delquick"], implemented=False),
    _cmd("quicklist", "quicklist", "Quick list", "لیست پاسخ سریع", "QuickReplies", GATED, _gated,

         "مشاهدهٔ کل پاسخ‌های سریع — مستند (2019)", verified=False, implemented=False),
    _cmd("clean_quicklist", "clean quicklist", "Clean quick list", "پاکسازی پاسخ سریع", "QuickReplies", GATED, _gated,

         "پاکسازی پاسخ‌های سریع — مستند (2019)", verified=False, implemented=False),
    _cmd("setquickpv", "setquickpv CMD ANS", "Quick PV reply", "تنظیم پاسخ سریع پی وی", "QuickReplies", GATED, _gated,

         "تنظیم پاسخ سریع برای پی وی — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['setquickpv']),
    _cmd("delquickpv", "delquickpv CMD", "Delete quick PV", "حذف پاسخ سریع پی وی", "QuickReplies", GATED, _gated,

         "حذف پاسخ سریع پی وی — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['delquickpv']),
    _cmd("quicklistpv", "quicklistpv", "Quick PV list", "لیست پاسخ سریع پی وی", "QuickReplies", GATED, _gated,

         "مشاهدهٔ کل پاسخ‌های سریع پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("clean_quicklistpv", "clean quicklistpv", "Clean quick PV list", "پاکسازی پاسخ سریع پی وی", "QuickReplies", GATED, _gated,

         "پاکسازی پاسخ‌های سریع پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("setenemy", "setenemy", "Set enemy", "تنظیم دشمن", "Profiles", GATED, _gated,

         "تنظیم دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("delenemy", "delenemy", "Delete enemy", "حذف دشمن", "Profiles", GATED, _gated,

         "حذف دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("enemylist", "enemylist", "Enemy list", "لیست دشمنان", "Profiles", GATED, _gated,

         "مشاهدهٔ لیست دشمنان — مستند (2019)", verified=False, implemented=False),
    _cmd("clean_enemylist", "clean enemylist", "Clean enemy list", "پاکسازی لیست دشمنان", "Profiles", GATED, _gated,

         "پاکسازی لیست دشمنان — مستند (2019)", verified=False, implemented=False),
    _cmd("setenemyfriend", "setenemyfriend", "Set enemy friend", "تنظیم دوست دشمن", "Profiles", GATED, _gated,

         "تنظیم دوست دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("delenemyfriend", "delenemyfriend", "Delete enemy friend", "حذف دوست دشمن", "Profiles", GATED, _gated,

         "حذف دوست دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("enemyfriendlist", "enemyfriendlist", "Enemy friend list", "لیست دوست دشمن", "Profiles", GATED, _gated,

         "مشاهدهٔ لیست دوست دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("clean_enemyfriendlist", "clean enemyfriendlist", "Clean enemy friend list", "پاکسازی لیست دوست دشمن", "Profiles", GATED, _gated,

         "پاکسازی لیست دوست دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("setenemypv", "setenemypv", "Set enemy PV", "تنظیم دشمن پی وی", "Profiles", GATED, _gated,

         "تنظیم دشمن در پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("delenemypv", "delenemypv", "Delete enemy PV", "حذف دشمن پی وی", "Profiles", GATED, _gated,

         "حذف دشمن در پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("enemypvlist", "enemypvlist", "Enemy PV list", "لیست دشمن پی وی", "Profiles", GATED, _gated,

         "مشاهدهٔ لیست دشمنان پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("clean_enemypvlist", "clean enemypvlist", "Clean enemy PV list", "پاکسازی لیست دشمن پی وی", "Profiles", GATED, _gated,

         "پاکسازی لیست دشمنان پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("setenemygp", "setenemygp", "Set enemy group", "تنظیم دشمن گروه", "Profiles", GATED, _gated,

         "تنظیم دشمن در گروه — مستند (2019)", verified=False, implemented=False),
    _cmd("delenemygp", "delenemygp", "Delete enemy group", "حذف دشمن گروه", "Profiles", GATED, _gated,

         "حذف دشمن در گروه — مستند (2019)", verified=False, implemented=False),
    _cmd("enemygplist", "enemygplist", "Enemy group list", "لیست دشمن گروه", "Profiles", GATED, _gated,

         "مشاهدهٔ لیست دشمنان گروه — مستند (2019)", verified=False, implemented=False),
    _cmd("clean_enemygplist", "clean enemygplist", "Clean enemy group list", "پاکسازی لیست دشمن گروه", "Profiles", GATED, _gated,

         "پاکسازی لیست دشمنان گروه — مستند (2019)", verified=False, implemented=False),
    _cmd("ssenemy_sig", "ssenemy", "Set enemy signature", "تنظیم امضا دشمن", "Profiles", GATED, _gated,

         "تنظیم امضا برای دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("del_ssenemy", "del ssenemy", "Delete enemy signature", "حذف امضا دشمن", "Profiles", GATED, _gated,

         "حذف امضا حالت دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("del_ssenemyfriend", "del ssenemyfriend", "Delete enemy friend signature", "حذف امضا دوست دشمن", "Profiles", GATED, _gated,

         "حذف امضا حالت دوست دشمن — مستند (2019)", verified=False, implemented=False),
    _cmd("music", "Music TEXT", "Search music", "جست و جو موسیقی", "Media", GATED, _gated,

         "جست‌و‌جو موزیک — مستند و سرویس خارجی (2019)", verified=False, implemented=False, takes_args=True, triggers=['Music']),
    _cmd("savemusic", "savemusic NUM", "Save music", "ذخیره موسیقی", "Media", GATED, _gated,

         "ذخیره موزیک (1-10) — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['savemusic']),
    _cmd("getmusic", "getmusic NUM", "Get music", "دریافت موسیقی", "Media", GATED, _gated,

         "دریافت موزیک (1-10) — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['getmusic']),
    _cmd("musiclist", "musiclist", "Music list", "لیست موسیقی", "Media", GATED, _gated,

         "مشاهدهٔ لیست موزیک‌ها — مستند (2019)", verified=False, implemented=False),
    _cmd("savevideo", "savevideo NUM", "Save video", "ذخیره فیلم", "Media", GATED, _gated,

         "ذخیره ویدیو (1-10) — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['savevideo']),
    _cmd("getvideo", "getvideo NUM", "Get video", "دریافت فیلم", "Media", GATED, _gated,

         "دریافت ویدیو (1-10) — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['getvideo']),
    _cmd("videolist", "videolist", "Video list", "لیست فیلم", "Media", GATED, _gated,

         "مشاهدهٔ لیست ویدیو‌ها — مستند (2019)", verified=False, implemented=False),
    _cmd("setlove", "setlove NUM", "Set love", "تنظیم لاو", "Media", GATED, _gated,

         "تنظیم لاو (1-10) — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['setlove']),
    _cmd("dellove", "dellove NUM", "Delete love", "حذف لاو", "Media", GATED, _gated,

         "حذف لاو (1-10) — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['dellove']),
    _cmd("loveon", "love on", "Love on", "لاو روشن", "Media", GATED, _gated,

         "روشن کردن حالت لاو — مستند (2019)", verified=False, implemented=False),
    _cmd("loveoff", "love off", "Love off", "لاو خاموش", "Media", GATED, _gated,

         "خاموش کردن حالت لاو — مستند (2019)", verified=False, implemented=False),
    _cmd("codeon", "code on", "Code on", "کد روشن", "Media", GATED, _gated,

         "روشن کردن حالت یکپارچه‌ سازی — مستند (2019)", verified=False, implemented=False),
    _cmd("codeoff", "code off", "Code off", "کد خاموش", "Media", GATED, _gated,

         "خاموش کردن حالت یکپارچه‌ سازی — مستند (2019)", verified=False, implemented=False),
    _cmd("boldon", "bold on", "Bold on", "پررنگ روشن", "Media", GATED, _gated,

         "روشن کردن پررنگ خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("boldoff", "bold off", "Bold off", "پررنگ خاموش", "Media", GATED, _gated,

         "خاموش کردن پررنگ خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("time19", "time CITY", "Time (plain)", "زمان", "Time", GATED, _gated,

         "دریافت زمان — مستند (2019)", verified=False, implemented=False,
         takes_args=True, triggers=["time", "زمان"],
         notes="آپدیت ۲۰۲۳ (post 755): Time Tokyo — دریافت ساعت پایتخت‌های جهان"),
    _cmd("setlang", "setlang LANG", "Set language", "تنظیم زبان", "Account", GATED, _gated,

         "تنظیم زبان — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['setlang']),
    _cmd("langs", "Langs", "Languages", "لیست زبان ها", "Account", GATED, _gated,

         "دریافت لیست زبان‌ها — مستند (2019)", verified=False, implemented=False),
    _cmd("troff", "tr off", "Translate off", "ترجمه خاموش", "Automation", GATED, _gated,

         "خاموش کردن ترجمه خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("trons", "tr on", "Translate on", "ترجمه روشن", "Automation", GATED, _gated,

         "روشن کردن ترجمه خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("selfon", "Self on", "Self on", "سلف روشن", "Account", GATED, _gated,

         "روشن کردن سلف — مستند (2019)", verified=False, implemented=False),
    _cmd("selfoff", "Self off", "Self off", "سلف خاموش", "Account", GATED, _gated,

         "خاموش کردن سلف — مستند (2019)", verified=False, implemented=False),
    _cmd("selfallon", "selfall on", "Self-all on", "سلف همه جا روشن", "Account", GATED, _gated,

         "روشن کردن سلف در همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("selfalloff", "selfall off", "Self-all off", "سلف همه جا خاموش", "Account", GATED, _gated,

         "خاموش کردن سلف در همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("reload", "reload", "Reload", "بازنگری سلف", "Account", GATED, _gated,

         "بازنگری سلف — مستند (2019)", verified=False, implemented=False),
    _cmd("stats19", "stats", "Stats", "امار", "Info", GATED, _gated,

         "مشاهدهٔ امار اکانت — مستند (2019)", verified=False, implemented=False),
    _cmd("resetstats", "reset stats", "Reset stats", "ریست امار", "Info", GATED, _gated,

         "شروع مجدد شمارش اطلاعات اکانت — مستند (2019)", verified=False, implemented=False),
    _cmd("monshi_on", "monshi on", "Monshi on", "منشی روشن", "Account", GATED, _gated,

         "روشن کردن منشی — مستند (2019)", verified=False, implemented=False),
    _cmd("monshi_off", "monshi off", "Monshi off", "منشی خاموش", "Account", GATED, _gated,

         "خاموش کردن منشی — مستند (2019)", verified=False, implemented=False),
    _cmd("texter_on", "texter on", "Texter on", "تکستر روشن", "Account", GATED, _gated,

         "روشن کردن تکستر — مستند (2019)", verified=False, implemented=False),
    _cmd("texter_off", "texter off", "Texter off", "تکستر خاموش", "Account", GATED, _gated,

         "خاموش کردن تکستر — مستند (2019)", verified=False, implemented=False),
    _cmd("autoleave_on", "autoleave on", "Auto leave on", "خروج خودکار روشن", "Group", GATED, _gated,

         "روشن کردن خروج خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("autoleave_off", "autoleave off", "Auto leave off", "خروج خودکار خاموش", "Group", GATED, _gated,

         "خاموش کردن خروج خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("save_contact", "save", "Save contact", "ذخیره مخاطب", "Profiles", GATED, _gated,

         "ذخیره مخاطب — مستند (2019)", verified=False, implemented=False),
    _cmd("myid", "myid", "My ID", "ایدی خودم", "Info", GATED, _gated,

         "دریافت ایدی عددی خود — مستند (2019)", verified=False, implemented=False),
    _cmd("gpid", "gpid", "Group ID", "ایدی گروه", "Info", GATED, _gated,

         "دریافت ایدی عددی گروه — مستند (2019)", verified=False, implemented=False),
    _cmd("whois", "whois ID", "Who is", "جست جوی فرد", "Info", GATED, _gated,

         "جست‌و‌جوی فرد با ایدی — مستند (2019)", verified=False, implemented=False, takes_args=True, triggers=['whois']),
    _cmd("echo_on", "echo on", "Echo on", "طوطی روشن", "Automation", GATED, _gated,

         "روشن کردن حالت طوطی — مستند (2019)", verified=False, implemented=False),
    _cmd("echo_off", "echo off", "Echo off", "طوطی خاموش", "Automation", GATED, _gated,

         "خاموش کردن حالت طوطی — مستند (2019)", verified=False, implemented=False),
    _cmd("poker_on", "poker on", "Poker on", "پوکر روشن", "Automation", GATED, _gated,

         "روشن کردن حالت پوکر — مستند (2019)", verified=False, implemented=False),
    _cmd("poker_off", "poker off", "Poker off", "پوکر خاموش", "Automation", GATED, _gated,

         "خاموش کردن حالت پوکر — مستند (2019)", verified=False, implemented=False),
    _cmd("pokerall_on", "pokerall on", "Poker-all on", "پوکر همگانی روشن", "Automation", GATED, _gated,

         "روشن کردن پوکر برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("pokerall_off", "pokerall off", "Poker-all off", "پوکر همگانی خاموش", "Automation", GATED, _gated,

         "خاموش کردن پوکر برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("typing_on", "typing on", "Typing on", "تایپینگ روشن", "Basic", GATED, _gated,

         "روشن کردن تایپینگ — مستند (2019)", verified=False, implemented=False),
    _cmd("typing_off", "typing off", "Typing off", "تایپینگ خاموش", "Basic", GATED, _gated,

         "خاموش کردن تایپینگ — مستند (2019)", verified=False, implemented=False),
    _cmd("typingall_on", "typingall on", "Typing-all on", "تایپینگ همگانی روشن", "Basic", GATED, _gated,

         "روشن کردن تایپینگ برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("typingall_off", "typingall off", "Typing-all off", "تایپینگ همگانی خاموش", "Basic", GATED, _gated,

         "خاموش کردن تایپینگ برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("action_on", "action on", "Action on", "اکشن روشن", "Account", GATED, _gated,

         "روشن کردن حالت اکشن — مستند (2019)", verified=False, implemented=False),
    _cmd("action_off", "action off", "Action off", "اکشن خاموش", "Account", GATED, _gated,

         "خاموش کردن حالت اکشن — مستند (2019)", verified=False, implemented=False),
    _cmd("actionall_on", "actionall on", "Action-all on", "اکشن همگانی روشن", "Account", GATED, _gated,

         "روشن کردن حالت اکشن برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("actionall_off", "actionall off", "Action-all off", "اکشن همگانی خاموش", "Account", GATED, _gated,

         "خاموش کردن حالت اکشن برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("markread_on", "markread on", "Mark-read on", "مارکرید روشن", "Automation", GATED, _gated,

         "روشن کردن مارکرید — مستند (2019)", verified=False, implemented=False),
    _cmd("markread_off", "markread off", "Mark-read off", "مارکرید خاموش", "Automation", GATED, _gated,

         "خاموش کردن مارکرید — مستند (2019)", verified=False, implemented=False),
    _cmd("markreadall_on", "markreadall on", "Mark-read-all on", "مارکرید همگانی روشن", "Automation", GATED, _gated,

         "روشن کردن مارکرید برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("markreadall_off", "markreadall off", "Mark-read-all off", "مارکرید همگانی خاموش", "Automation", GATED, _gated,

         "خاموش کردن مارکرید برای همه جا — مستند (2019)", verified=False, implemented=False),
    _cmd("setalarm", "setalarm", "Set alarm", "تنظیم الارم", "Account", GATED, _gated,

         "تنظیم الارم — مستند (2019)", verified=False, implemented=False),
    _cmd("alarm_on", "alarm on", "Alarm on", "الارم روشن", "Account", GATED, _gated,

         "روشن کردن الارم — مستند (2019)", verified=False, implemented=False),
    _cmd("alarm_off", "alarm off", "Alarm off", "الارم خاموش", "Account", GATED, _gated,

         "خاموش کردن الارم — مستند (2019)", verified=False, implemented=False),
    _cmd("settext19", "settext", "Set text", "تنظیم متن امضا", "Account", GATED, _gated,

         "تنظیم متن امضا خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("text_on", "text on", "Text on", "امضا روشن", "Account", GATED, _gated,

         "روشن کردن امضا خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("text_off", "text off", "Text off", "امضا خاموش", "Account", GATED, _gated,

         "خاموش کردن امضا خودکار — مستند (2019)", verified=False, implemented=False),
    _cmd("tag_on", "tag on", "Tag on", "تگ روشن", "Account", GATED, _gated,

         "روشن کردن حالت تگ — مستند (2019)", verified=False, implemented=False),
    _cmd("tag_off", "tag off", "Tag off", "تگ خاموش", "Account", GATED, _gated,

         "خاموش کردن حالت تگ — مستند (2019)", verified=False, implemented=False),
    _cmd("save_on", "save on", "Save on", "ذخیره روشن", "Automation", GATED, _gated,

         "روشن کردن پشتیبان گیری پیام‌ها — مستند (2019)", verified=False, implemented=False),
    _cmd("save_off", "save off", "Save off", "ذخیره خاموش", "Automation", GATED, _gated,

         "خاموش کردن پشتیبان گیری پیام‌ها — مستند (2019)", verified=False, implemented=False),
    _cmd("savepv_on", "savepv on", "Save-PV on", "ذخیره پی وی روشن", "Automation", GATED, _gated,

         "روشن کردن پشتیبان گیری پی وی — مستند (2019)", verified=False, implemented=False),
    _cmd("savepv_off", "savepv off", "Save-PV off", "ذخیره پی وی خاموش", "Automation", GATED, _gated,

         "خاموش کردن پشتیبان گیری پی وی — مستند (2019)", verified=False, implemented=False),

    _cmd("savefont", "savefont", "Save font", "ذخیره فونت", "Profiles", GATED, _gated,

         "ذخیره فونت شخصی (ttf) — مستند (2020)", verified=False, implemented=False),
    _cmd("setphotoxy", "setphotoxy", "Set photo cover", "تنظیم متن روی عکس", "Profiles", GATED, _gated,

         "تنظیم متن روی عکس پروفایل — مستند (2020)", verified=False, implemented=False),
    _cmd("newphototext", "newphototext TEXT", "New photo text", "تنظیم متن عکس", "Profiles", GATED, _gated,

         "تنظیم متن روی عکس — مستند (2020)", verified=False, implemented=False, takes_args=True, triggers=['newphototext']),
    _cmd("delphototext", "delphototext TEXT", "Delete photo text", "حذف متن عکس", "Profiles", GATED, _gated,

         "حذف متن روی عکس — مستند (2020)", verified=False, implemented=False, takes_args=True, triggers=['delphototext']),
    _cmd("clean_phototexts", "Clean PhotoTexts", "Clean photo texts", "پاکسازی متن ها", "Profiles", GATED, _gated,

         "پاکسازی لیست متن‌های عکس — مستند (2020)", verified=False, implemented=False),
    _cmd("photo_on", "Photo on", "Photo on", "عکس روشن", "Profiles", GATED, _gated,

         "روشن کردن حالت عکس پروفایل — مستند (2020)", verified=False, implemented=False),
    _cmd("photo_off", "Photo off", "Photo off", "عکس خاموش", "Profiles", GATED, _gated,

         "خاموش کردن حالت عکس پروفایل — مستند (2020)", verified=False, implemented=False),
    _cmd("quick", "quick CMD Answer", "Quick Multi", "پاسخ سریع چندگانه", "QuickReplies", GATED, _gated,

         "پاسخ سریع چندگانه (با , جدا) — مستند (2020)", verified=False, implemented=False, takes_args=True, triggers=['quick']),
    _cmd("setqtime", "SetQTime TIME", "Set quick time", "تنظیم زمان پاسخ سریع", "QuickReplies", GATED, _gated,

         "تنظیم زمان بین ادیت‌ها (0.5–5 ثانیه) — مستند (2020)", verified=False, implemented=False, takes_args=True, triggers=['SetQTime']),
    _cmd("scan", "Scan", "Scan APK", "اسکن APK", "Info", GATED, _gated,

         "اسکن دسترسی‌های APK — مستند (2020)", verified=False, implemented=False),
    _cmd("stextfa", "stextfa", "Speech to text (FA)", "تبدیل سخن فارسی", "Media", GATED, _gated,

         "تبدیل ویس به متن فارسی — مستند (2020)", verified=False, implemented=False),
    _cmd("stexten", "stexten", "Speech to text (EN)", "تبدیل سخن انگلیسی", "Media", GATED, _gated,

         "تبدیل ویس به متن انگلیسی — مستند (2020)", verified=False, implemented=False),
    _cmd("setfa", "setfa", "Set Persian", "تنظیم فارسی", "Account", GATED, _gated,

         "فارسی کردن ربات کمکی — مستند (2020)", verified=False, implemented=False),
    _cmd("seten", "seten", "Set English", "تنظیم انگلیسی", "Account", GATED, _gated,

         "انگلیسی کردن ربات کمکی — مستند (2020)", verified=False, implemented=False),
    _cmd("enemy", "enemy", "Enemy", "دشمن", "Profiles", GATED, _gated,

         "دشمن (با ریپلی) — مستند (2020)", verified=False, implemented=False),
    _cmd("insta", "insta USERNAME", "Insta info", "اطلاعات اینستاگرام", "Links", GATED, _gated,

         "دریافت اطلاعات اینستاگرام — مستند (2021)", verified=False, implemented=False, takes_args=True, triggers=['insta']),
    _cmd("downs", "downs LINK", "Download story", "دانلود استوری", "Links", GATED, _gated,

         "دانلود یک استوری — مستند (2021)", verified=False, implemented=False, takes_args=True, triggers=['downs']),
    _cmd("downalls", "downalls USERNAME", "Download all stories", "دانلود همه استوری ها", "Links", GATED, _gated,

         "دانلود همهٔ استوری‌های پیج — مستند (2021)", verified=False, implemented=False, takes_args=True, triggers=['downalls']),
    _cmd("downp", "downp LINK", "Download post", "دانلود پست", "Links", GATED, _gated,

         "دانلود پست اینستاگرام — مستند (2021)", verified=False, implemented=False, takes_args=True, triggers=['downp']),
    _cmd("stime", "stime", "Story time", "زمان استوری", "Media", GATED, _gated,

         "زمان استوری — مستند (2021)", verified=False, implemented=False),
    _cmd("tag_prefix", "tag TEXT", "Tag with text", "تگ با متن", "Account", GATED, _gated,

         "قرار دادن متن جلوی دستور tag — مستند (2021)", verified=False, implemented=False, takes_args=True, triggers=['tag']),
]

# ---------------------------------------------------------------------------
# 2023→2026 era commands (documented from public @AroxSelf posts — external
# services / MTProto; not implemented in this stack; not executed here;
# never presented as tested)
# ---------------------------------------------------------------------------
SAFE_COMMANDS = SAFE_COMMANDS + [
    _cmd("getip", "getip ADDRESS", "Get IP", "دریافت ایپی", "Info", SAFE, _not_implemented,
         "دریافت اطلاعات ایپی — مستند (2023)", verified=False, implemented=False,
         takes_args=True, triggers=['getip', 'دریافت ایپی']),
    _cmd("newtimer", "newtimer NAME", "New timer", "تایمر جدید", "Automation", SAFE, _not_implemented,
         "ذخیرهٔ تایمر نام‌دار — مستند (2023)", verified=False, implemented=False,
         takes_args=True, triggers=['newtimer', 'تایمر جدید']),
    _cmd("deltimer", "deltimer NAME", "Delete timer", "حذف تایمر", "Automation", SAFE, _not_implemented,
         "حذف تایمر نام‌دار — مستند (2023)", verified=False, implemented=False,
         takes_args=True, triggers=['deltimer', 'حذف تایمر']),
    _cmd("timers", "timers", "Timers", "تایمر ها", "Automation", SAFE, _not_implemented,
         "لیست تایمرها — مستند (2023)", verified=False, implemented=False,
         triggers=['timers', 'تایمر ها']),
    _cmd("clean_timers", "clean timers", "Clean timers", "پاکسازی تایمر ها", "Automation", SAFE, _not_implemented,
         "پاکسازی لیست تایمرها — مستند (2023)", verified=False, implemented=False,
         triggers=['clean timers', 'پاکسازی تایمر ها']),
    _cmd("msgid", "msgid", "Message ID", "شناسه پیام", "Info", SAFE, _not_implemented,
         "دریافت شناسه پیام — مستند (2025)", verified=False, implemented=False,
         triggers=['msgid', 'شناسه پیام']),
    _cmd("crypto_on", "crypto on", "Crypto on", "کریپتو روشن", "Automation", SAFE, _not_implemented,
         "روشن کردن حالت کریپتو — مستند (2024)", verified=False, implemented=False,
         triggers=['crypto on', 'کریپتو روشن']),
    _cmd("crypto_off", "crypto off", "Crypto off", "کریپتو خاموش", "Automation", SAFE, _not_implemented,
         "خاموش کردن حالت کریپتو — مستند (2024)", verified=False, implemented=False,
         triggers=['crypto off', 'کریپتو خاموش']),
    _cmd("checksavedelete", "checksavedelete", "Check save-delete", "وضعیت ذخیره حذف", "Account", SAFE, _not_implemented,
         "وضعیت ذخیره حذف — مستند (2025)", verified=False, implemented=False,
         triggers=['checksavedelete', 'وضعیت ذخیره حذف']),
    _cmd("serror", "serror CODE", "Error meaning", "درباره خطا", "Links", SAFE, _not_implemented,
         "دریافت معنی کد خطا — مستند (2026)", verified=False, implemented=False,
         takes_args=True, triggers=['serror', 'درباره خطا']),
    _cmd("checktron", "checktron HASH", "Check Tron", "چک ترون", "Links", SAFE, _not_implemented,
         "بررسی هش یا لینک پرداخت ترون — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['checktron', 'چک ترون']),
    _cmd("sdigi", "sDigi QUERY", "Digikala search", "سرچ دیجی", "Links", SAFE, _not_implemented,
         "جست‌وجو محصول دیجی‌کالا — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['sDigi', 'سرچ دیجی']),
    _cmd("sdigip", "sdigip ID", "Digikala product", "محصول دیجی", "Links", SAFE, _not_implemented,
         "دریافت اطلاعات محصول دیجی‌کالا — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['sdigip', 'محصول دیجی']),
    _cmd("sdigicomments", "sdigicomments ID", "Digikala comments", "کامنت دیجی", "Links", SAFE, _not_implemented,
         "دریافت کامنت‌های محصول دیجی‌کالا — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['sdigicomments', 'کامنت دیجی']),
]
GATED_COMMANDS = GATED_COMMANDS + [
    _cmd("gfile", "Gfile LINK", "File download", "دریافت فایل", "Media", GATED, _gated,
         "دانلود فایل از لینک مستقیم (تا ۲۰۰ مگابایت) — مستند (2023)", verified=False, implemented=False,
         takes_args=True, triggers=['gfile', 'دریافت فایل']),
    _cmd("sunextract", "sunextract NAME", "Unzip extract", "استخراج فایل", "Media", GATED, _gated,
         "استخراج فایل Zip تا ۳۰۰ مگابایت — مستند (2023)", verified=False, implemented=False,
         takes_args=True, triggers=['sunextract', 'استخراج فایل']),
    _cmd("setbot", "setbot TOKEN", "Set shared bot", "تنظیم ربات", "Account", GATED, _gated,
         "تنظیم توکن ربات مشترک — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['setbot', 'تنظیم ربات']),
    _cmd("checkjoin", "Checkjoin", "Check membership", "چک عضویت", "Group", GATED, _gated,
         "بررسی عضویت کاربر در کانال/گروه — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['Checkjoin', 'چک عضویت']),
    _cmd("getpinstories", "getpinstories USER", "Get pinned stories", "دریافت استوری های پین", "Media", GATED, _gated,
         "دریافت استوری‌های پین‌شده کاربر — مستند (2024)", verified=False, implemented=False,
         takes_args=True, triggers=['getpinstories', 'دریافت استوری های پین']),
    _cmd("setsupport", "setsupport CHAT", "Set backup chat", "تنظیم پشتیبان", "Account", GATED, _gated,
         "تنظیم کانال پشتیبان — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['setsupport', 'تنظیم پشتیبان']),
    _cmd("statustime_on", "statustime on", "Status time on", "زمان وضعیت روشن", "Account", GATED, _gated,
         "زمان روی پروفایل در قسمت اموجی وضعیت — مستند (2025)", verified=False, implemented=False,
         triggers=['statustime on', 'زمان وضعیت روشن']),
    _cmd("statustime_off", "statustime off", "Status time off", "زمان وضعیت خاموش", "Account", GATED, _gated,
         "خاموش کردن زمان روی پروفایل — مستند (2025)", verified=False, implemented=False,
         triggers=['statustime off', 'زمان وضعیت خاموش']),
    _cmd("randommusic_on", "randommusic on", "Random music on", "اهنگ تصادفی روشن", "Account", GATED, _gated,
         "اهنگ پروفایل تصادفی (هر ۵ دقیقه) — مستند (2025)", verified=False, implemented=False,
         triggers=['randommusic on', 'اهنگ تصادفی روشن']),
    _cmd("randommusic_off", "randommusic off", "Random music off", "اهنگ تصادفی خاموش", "Account", GATED, _gated,
         "خاموش کردن اهنگ تصادفی پروفایل — مستند (2025)", verified=False, implemented=False,
         triggers=['randommusic off', 'اهنگ تصادفی خاموش']),
    _cmd("addprofile", "addprofile", "Add profile", "افزودن پروفایل", "Profile", GATED, _gated,
         "افزودن پروفایل (عکس + اهنگ) — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['addprofile', 'افزودن پروفایل']),
    _cmd("fwd", "fwd CHAT", "Forward to", "فوروارد به", "Messages", GATED, _gated,
         "فوروارد پیام به چت دیگر — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['fwd', 'فوروارد به']),
    _cmd("send", "send CHAT", "Send to", "ارسال به", "Messages", GATED, _gated,
         "ارسال پیام به چت دیگر — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['send', 'ارسال به']),
    _cmd("markread_timed", "markread MINUTES", "Timed mark-read", "تیک", "Messages", GATED, _gated,
         "تیک زمانی مطالعه (برحسب دقیقه) — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['markread', 'تیک']),
    _cmd("delmarkread", "delmarkread", "Delete timed mark-read", "حذف تیک", "Messages", GATED, _gated,
         "لغو پروسهٔ تیک زمانی — مستند (2025)", verified=False, implemented=False,
         triggers=['delmarkread', 'حذف تیک']),
    _cmd("tagread", "tagread MINUTES", "Timed tag read", "تگ", "Messages", GATED, _gated,
         "تیک زمانی تگ (برحسب دقیقه) — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['tagread', 'تگ']),
    _cmd("deltagread", "deltagread", "Delete timed tag read", "حذف تگ", "Messages", GATED, _gated,
         "لغو پروسهٔ تگ زمانی — مستند (2025)", verified=False, implemented=False,
         triggers=['deltagread', 'حذف تگ']),
    _cmd("readreaction_on", "readreaction on", "Read-reactions on", "خواندن واکنش روشن", "Messages", GATED, _gated,
         "خواندن واکنش‌های خودکار — مستند (2025)", verified=False, implemented=False,
         triggers=['readreaction on', 'خواندن واکنش روشن']),
    _cmd("readreaction_off", "readreaction off", "Read-reactions off", "خواندن واکنش خاموش", "Messages", GATED, _gated,
         "خاموش کردن خواندن واکنش — مستند (2025)", verified=False, implemented=False,
         triggers=['readreaction off', 'خواندن واکنش خاموش']),
    _cmd("readreactionall_on", "readreactionall on", "Read-all-reactions on", "خواندن واکنش همگانی روشن", "Messages", GATED, _gated,
         "خواندن واکنش‌های همگانی خودکار — مستند (2025)", verified=False, implemented=False,
         triggers=['readreactionall on', 'خواندن واکنش همگانی روشن']),
    _cmd("readreactionall_off", "readreactionall off", "Read-all-reactions off", "خواندن واکنش همگانی خاموش", "Messages", GATED, _gated,
         "خاموش کردن خواندن واکنش‌های همگانی — مستند (2025)", verified=False, implemented=False,
         triggers=['readreactionall off', 'خواندن واکنش همگانی خاموش']),
    _cmd("creategp", "creategp NAME", "Create group", "ساخت گروه", "Group", GATED, _gated,
         "ساخت گروه — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['creategp', 'ساخت گروه']),
    _cmd("createch", "createch NAME", "Create channel", "ساخت کانال", "Group", GATED, _gated,
         "ساخت کانال — مستند (2025)", verified=False, implemented=False,
         takes_args=True, triggers=['createch', 'ساخت کانال']),
    _cmd("sphoto", "Sphoto FILE", "PDF to photo", "به عکس", "Media", GATED, _gated,
         "تبدیل PDF به عکس — مستند (2026)", verified=False, implemented=False,
         takes_args=True, triggers=['sphoto', 'به عکس']),
    _cmd("randomprofile_on", "randomprofile on", "Random profile on", "پروفایل تصادفی روشن", "Account", GATED, _gated,
         "پروفایل تصادفی (هر ۱۰ دقیقه) — مستند (2026)", verified=False, implemented=False,
         triggers=['randomprofile on', 'پروفایل تصادفی روشن']),
    _cmd("randomprofile_off", "randomprofile off", "Random profile off", "پروفایل تصادفی خاموش", "Account", GATED, _gated,
         "خاموش کردن پروفایل تصادفی — مستند (2026)", verified=False, implemented=False,
         triggers=['randomprofile off', 'پروفایل تصادفی خاموش']),
    _cmd("melli_on", "melli net on", "National internet on", "اینترنت ملی روشن", "Account", GATED, _gated,
         "حالت اینترنت ملی — مستند (2026)", verified=False, implemented=False,
         triggers=['melli net on', 'اینترنت ملی روشن']),
    _cmd("melli_off", "melli net off", "National internet off", "اینترنت ملی خاموش", "Account", GATED, _gated,
         "خاموش کردن حالت اینترنت ملی — مستند (2026)", verified=False, implemented=False,
         triggers=['melli net off', 'اینترنت ملی خاموش']),
    # ---- 2019–2022 era commands (documented from public @AroxSelf posts) ----
    _cmd("setrealm", "setrealm REALM", "Set realm", "تنظیم ریلم", "Account", GATED, _gated,
         "تنظیم ریلم سلف — مستند (2019)", verified=False, implemented=False,
         takes_args=True, triggers=['setrealm']),
    _cmd("blockmode_on", "blockmode on", "Block mode on", "حالت بلاک روشن", "Automation", GATED, _gated,
         "روشن کردن حالت بلاک — مستند (2019)", verified=False, implemented=False,
         triggers=['blockmode on', 'block mode on']),
    _cmd("blockmode_off", "blockmode off", "Block mode off", "حالت بلاک خاموش", "Automation", GATED, _gated,
         "خاموش کردن حالت بلاک — مستند (2019)", verified=False, implemented=False,
         triggers=['blockmode off', 'block mode off']),
    _cmd("autobio_on", "autobio on", "Auto-bio on", "بیو خودکار روشن", "Account", GATED, _gated,
         "روشن کردن بیو خودکار — مستند (2019)", verified=False, implemented=False,
         triggers=['autobio on']),
    _cmd("autobio_off", "autobio off", "Auto-bio off", "بیو خودکار خاموش", "Account", GATED, _gated,
         "خاموش کردن بیو خودکار — مستند (2019)", verified=False, implemented=False,
         triggers=['autobio off']),
    _cmd("setbio", "setbio1 TEXT", "Set bio", "تنظیم بیو", "Profile", GATED, _gated,
         "تنظیم بیو (setbio1/setbio2) — مستند (2019)", verified=False, implemented=False,
         takes_args=True, triggers=['setbio1', 'setbio2']),
    _cmd("cleanbio", "Clean bios", "Clean bios", "پاکسازی بیو‌ها", "Profile", GATED, _gated,
         "پاکسازی بیوها — مستند (2019)", verified=False, implemented=False,
         triggers=['Clean bios']),
    _cmd("autobiotime_on", "autobiotime on", "Auto-biotime on", "زمان بیو خودکار روشن", "Account", GATED, _gated,
         "روشن کردن زمان بیو خودکار — مستند (2019)", verified=False, implemented=False,
         triggers=['autobiotime on']),
    _cmd("autobiotime_off", "autobiotime off", "Auto-biotime off", "زمان بیو خودکار خاموش", "Account", GATED, _gated,
         "خاموش کردن زمان بیو خودکار — مستند (2019)", verified=False, implemented=False,
         triggers=['autobiotime off']),
    _cmd("smartalarm", "smartalarm1 CHAT_ID'TIME'TEXT", "Smart alarm", "الارم هوشمند", "Automation", GATED, _gated,
         "الارم هوشمند (ssa1 / smartalarm1) — مستند (2019)", verified=False, implemented=False,
         takes_args=True, triggers=['smartalarm1', 'ssa1', 'smartalarm']),
    _cmd("smartalarm_panel", "smartalarm panel", "Smart alarm panel", "پانل الارم هوشمند", "Automation", GATED, _gated,
         "پانل الارم هوشمند (sap / sa1) — مستند (2019)", verified=False, implemented=False,
         triggers=['smartalarm panel', 'sap', 'sa1']),
    _cmd("smartname_on", "smartname on", "Smart-name on", "نام هوشمند روشن", "Profile", GATED, _gated,
         "روشن کردن نام هوشمند — مستند (2019)", verified=False, implemented=False,
         triggers=['smartname on']),
    _cmd("smartname_off", "smartname off", "Smart-name off", "نام هوشمند خاموش", "Profile", GATED, _gated,
         "خاموش کردن نام هوشمند — مستند (2019)", verified=False, implemented=False,
         triggers=['smartname off']),
    _cmd("smartbio_on", "smartbio on", "Smart-bio on", "بیو هوشمند روشن", "Profile", GATED, _gated,
         "روشن کردن بیو هوشمند — مستند (2019)", verified=False, implemented=False,
         triggers=['smartbio on']),
    _cmd("smartbio_off", "smartbio off", "Smart-bio off", "بیو هوشمند خاموش", "Profile", GATED, _gated,
         "خاموش کردن بیو هوشمند — مستند (2019)", verified=False, implemented=False,
         triggers=['smartbio off']),
    _cmd("quick_finder", "quickfinder", "Quick finder", "جستجو پاسخ سریع", "QuickReplies", GATED, _gated,
         "Quick Finder — جست‌وجو پاسخ سریع در پیام‌ها — مستند (2020)", verified=False, implemented=False,
         triggers=['quickfinder', 'Quick Finder']),
    _cmd("quickmenu_on", "quickmenu on", "Quick menu on", "منوی سریع روشن", "QuickReplies", GATED, _gated,
         "روشن کردن منوی سریع — مستند (2022)", verified=False, implemented=False,
         triggers=['quickmenu on']),
    _cmd("quickmenu_off", "quickmenu off", "Quick menu off", "منوی سریع خاموش", "QuickReplies", GATED, _gated,
         "خاموش کردن منوی سریع — مستند (2022)", verified=False, implemented=False,
         triggers=['quickmenu off']),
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
    _cmd("flood", "Flood / fwdflood", "Flood / fwdflood", "فلاود / فورد فلاود", "Excluded", EXCLUDED, None,
         "فلاود/دعوت همگانی — حذف‌شده؛ رفتار اسپم/آزار مبنی بر کمپین — هرگز پیاده‌سازی نمی‌شود",
         verified=False, takes_args=True, notes="دستور اسپم همگانی (Flood/fwdflood) و Flood-by-reply — حذف شده؛ غیرقابل اجرا",
         triggers=["flood", "fwdflood", "flood reply"]),
    _cmd("smusic", "smusic", "Smusic", "موسیقی", "Excluded", EXCLUDED, None,
         "جست‌و‌جو موسیقی از سرویس خارجی — حذف‌شده؛ سرویس خارجی", verified=False,
         notes="جست‌و‌جو موسیقی از سرویس خارجی — حذف شده"),
    _cmd("come_on", "come on", "Come on", "بیایید بیاییم", "Excluded", EXCLUDED, None,
         "دستور 2018 «بیایید بیاییم» — رفتار نامشخص و مخل — حذف‌شده", verified=False,
         notes="دستور نامشخص 2018 — رفتار نامعتبر/مخل — حذف شده", triggers=["come on"]),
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
