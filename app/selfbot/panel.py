"""Panel builder — Persian, glass-styled inline menus (the "Linear + Inline" surface).

Faithful to the reference architecture (https://github.com/MhdiTaheri/TelegramSelf):
  * Linear = NewMessage command handlers (the runner).
  * Inline = interactive inline-keyboard menus (hub, help, approval) that
    the SAME MTProto account sends/edits — with glass-style buttons
    (primary / success / danger — bg_primary, bg_success, bg_danger).

The help section is a paginated menu GENERATED from the live catalogue
(so every command from post 63 through the last post is listed). All pages
cover basic, time, info, profile, group, messages, automation, account,
media, quick-replies, filters and excluded sections.
"""
from __future__ import annotations

from app.selfbot.timefmt import fa_digits

# ---------------------------------------------------------------------------
# texts
# ---------------------------------------------------------------------------

_BANNER = "🕸️ <b>پانل AROX SELF</b>\n<i>— همان ربات آروکس سلف · روی همین حساب · روی همین گروه —</i>"


def panel_text(fa: bool = True) -> str:
    from app.selfbot.commands import stats
    s = stats()
    if not fa:
        return (
            "🕸 <b>AROX SELF — Panel</b>\n"
            "<i>Same account · same group</i>\n\n"
            "📊 <b>Status</b>\n"
            f"  ✅ Safe commands: {s['safe']}\n"
            f"  🛡 Gated (approval): {s['gated']}\n"
            f"  ⛔ Excluded: {s['excluded']}\n\n"
            "👇 Pick a section or run a command in the group."
        )
    return (
        _BANNER + "\n\n"
        "📊 <b>وضعیت</b>\n"
        f"  ✅ دستورات ایمن: {s['safe']}\n"
        f"  🛡 دستورات پوینده (تأیید دستی): {s['gated']}\n"
        f"  ⛔ دستورات حذف‌شده: {s['excluded']}\n\n"
        "👇 یک بخش انتخاب کنید یا دستور را در گروه تایپ کنید."
    )


# ---------------------------------------------------------------------------
# help — generated from the catalogue (no static text, so every command shown
# is guaranteed to be in the catalogue — post 63 through the last post)
# ---------------------------------------------------------------------------

_CATEGORY_LABEL_FA = {
    "Basic": "پایه",
    "Time": "زمان و تاریخ",
    "Info": "اطلاعات",
    "Profile": "پروفایل",
    "Profiling": "پروفایل/متن",
    "Profiles": "پروفایل‌ها",
    "Group": "گروه",
    "Messages": "پیام‌ها",
    "Account": "حساب",
    "Automation": "اتوماسیون",
    "Media": "رسانه",
    "Filters": "فیلترها",
    "QuickReplies": "دستورهای سریع",
    "Links": "لینک‌ها",
    "Excluded": "حذف‌شده",
}

_CATEGORY_ORDER = [
    "Basic", "Time", "Info", "Profile", "Profiling", "Profiles", "Group",
    "Messages", "Account", "Automation", "Media", "Filters",
    "QuickReplies", "Links", "Excluded",
]

_PAGE_BUDGET = 3400  # chars per help page (Telegram message limit is 4096)


def help_pages_texts(fa: bool = True) -> list[str]:
    """Generate help pages from the live catalogue — every command from the
    AroxSelf range (post 63 through the final post) appears verbatim."""
    from app.selfbot.commands import ALL_COMMANDS, SAFE, GATED, EXCLUDED
    pages: list[str] = []
    sections: list[tuple[str, list]] = []
    for cat in _CATEGORY_ORDER:
        cmds = [c for c in ALL_COMMANDS if c.category == cat]
        if cmds:
            sections.append((cat, cmds))
    # anything not in the fixed order falls into the tail
    leftover = [c for c in ALL_COMMANDS if c.category not in _CATEGORY_ORDER]
    if leftover:
        sections.append(("Other", leftover))

    for cat, cmds in sections:
        pages.append(_render_section(cat, cmds, fa))
    # pack all sections into pages of at most _PAGE_BUDGET chars
    packed: list[str] = []
    buf: list[str] = []
    buf_len = 0
    total = 1  # recomputed after packing
    for page in pages:
        # header once per section; try to fit
        if buf and buf_len + len(page) + 2 > _PAGE_BUDGET:
            packed.append("\n".join(buf))
            buf = [page]
            buf_len = len(page)
        else:
            buf.append(page)
            buf_len += len(page) + 2
    if buf:
        packed.append("\n".join(buf))
    return packed


def _render_section(cat: str, cmds, fa: bool) -> str:
    from app.selfbot.commands import SAFE, GATED, EXCLUDED
    from app.selfbot.timefmt import fa_digits

    label = _CATEGORY_LABEL_FA.get(cat, cat)
    title = (f"━━ <b>{label}</b> ━━" if fa else f"━━ <b>{cat}</b> ━━")
    lines = [title, ""]
    for c in cmds:
        if c.safety == SAFE:
            icon = "✅"
        elif c.safety == GATED:
            icon = "🛡" if c.implemented else "💤"
        else:
            icon = "⛔"
        first = c.triggers[0] if c.triggers else c.syntax
        other = "/".join(c.triggers[1:]) if len(c.triggers) > 1 else ""
        trigger = f"<code>{first}</code>"
        if other:
            trigger += f" <i>({other})</i>"
        lines.append(f"{icon} {trigger} — {c.persian_name}")
    return "\n".join(lines)


HELP_PAGES = len(help_pages_texts(True))




def help_page(page: int, fa: bool = True) -> str:
    pages = help_pages_texts(fa)
    total = len(pages)
    if not 1 <= page <= total:
        page = 1
    text = pages[page - 1]
    header = f"<b>📖 راهنما — صفحه {fa_digits(page) if fa else page} از {fa_digits(total) if fa else total}</b>"
    return header + "\n\n" + text


# ---------------------------------------------------------------------------
# keyboards (glass-style)
# ---------------------------------------------------------------------------

def _glass(buttons):
    return buttons


def panel_keyboard():
    """Hub keyboard — glass-style buttons (primary/danger)."""
    try:
        from telethon import Button
        return [
            [Button.inline("❓ راهنما", b"help", style="primary"),
             Button.inline("📌 پروفایل", b"hub:profile")],
            [Button.inline("🔒 قفل گروه", b"hub:lock", style="danger"),
             Button.inline("🕒 زمان", b"hub:time")],
            [Button.inline("📊 آمار", b"hub:stats"),
             Button.inline("⛔ حذف‌شده", b"hub:excluded")],
            [Button.inline("🧪 آزمایش همهٔ ایمن", b"hub:test", style="primary"),
             Button.inline("✅ بررسی کامل", b"hub:verify")],
            [Button.inline("📌 بستن", b"hub:close", style="danger")],
        ]
    except Exception:
        return None


def help_keyboard(page: int = 1, fa: bool = True):
    """Paginated help keyboard — prev/next + Back to hub."""
    try:
        from telethon import Button
        from app.selfbot.timefmt import fa_digits
        total = HELP_PAGES
        page = max(1, min(total, page))
        row = []
        if page > 1:
            row.append(Button.inline("⬅️", f"help:page:{page - 1}".encode()))
        style = "primary"
        row.append(Button.inline(
            f"صفحه {fa_digits(page) if fa else page}/{fa_digits(total) if fa else total}",
            f"help:page:{page}".encode(), style=style))
        if page < total:
            row.append(Button.inline("➡️", f"help:page:{page + 1}".encode()))
        return [row, [Button.inline("« بازگشت به پنل", b"back")]]
    except Exception:
        return None


def approval_keyboard(cmd_id: str):
    """Approval keyboard — success/danger glass buttons."""
    try:
        from telethon import Button
        return [
            [
                Button.inline("✅ تأیید و اجرا", f"approve:{cmd_id}".encode(), style="success"),
                Button.inline("⛔ لغو", f"cancel:{cmd_id}".encode(), style="danger"),
            ]
        ]
    except Exception:
        return None


def gated_notice(cmd_name: str) -> str:
    return (
        f"🛡 <b>{cmd_name}</b> — این دستور روی حساب یا گروه شما اثر می‌گذارد.\n"
        "تأیید صریح لازم است. این دستور هرگز خودکار اجرا نمی‌شود."
    )


def excluded_notice() -> str:
    return (
        "⛔ <b>دستورات حذف‌شده</b>\n"
        "این دستورات حمله/تحریف/سرویس خارجی هستند و هرگز اجرا نمی‌شوند.\n"
        "جزئیات در مستند ردگیری (reverse engineering)."
    )
