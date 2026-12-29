"""Panel builder — text + inline keyboard for the Arox Self-style panel.

The panel shows the safe commands with category breakdown and the state of
the gated + excluded commands. The whole design is Persian (RTL).
"""
from __future__ import annotations

from app.selfbot.commands import (
    Command, CommandContext, SAFE_COMMANDS, GATED_COMMANDS, EXCLUDED_COMMANDS,
    stats,
)


def panel_text(fa: bool = True) -> str:
    s = stats()
    safe = len(SAFE_COMMANDS)
    gated = len(GATED_COMMANDS)
    excluded = len(EXCLUDED_COMMANDS)
    lines = [
        "🤖 <b>پانل آروکس سلف</b>",
        "<b>Telegram Self-bot (مجاز)</b> — فقط برای حساب و گروه مجاز",
        "",
        "📊 <b>وضعیت:</b>",
        f"• ✅ دستورات ایمن: {safe}",
        f"• 🛡 دستورات پوینده: {gated}",
        f"• ⛔ دستورات حذف‌شده: {excluded}",
        "",
        "⚠️ دستورات پوینده فقط با تأیید دستی شما اجرا می‌شوند.",
        "⛔ دستورات حذف‌شده (حمله/تحریف/سرویس خارجی) اجرا نمی‌شوند.",
        "",
        "👇 دستورات ایمن:",
    ]
    for c in SAFE_COMMANDS:
        lines.append(f"  ✅ <code>{c.triggers[0]}</code> — {c.persian_name}")
    return "\n".join(lines)


def categories_text(fa: bool = True) -> str:
    """Grouping of the safe commands by category."""
    by_cat: dict[str, list[Command]] = {}
    for c in SAFE_COMMANDS:
        by_cat.setdefault(c.category, []).append(c)
    lines = ["📁 <b>دسته‌های دستورات ایمن</b>", ""]
    labels = {
        "Basic": "بنیادی",
        "Time": "زمان و تاریخ",
        "Info": "اطلاعات",
    }
    for cat, cmds in by_cat.items():
        lines.append(f"<b>{labels.get(cat, cat)}</b> ({len(cmds)})")
        for c in cmds:
            lines.append(f"  • <code>{c.triggers[0]}</code> — {c.persian_name}")
        lines.append("")
    lines.append("🛡️ <b>پوینده</b> (تأیید دستی):")
    for c in GATED_COMMANDS[:8]:
        lines.append(f"  • {c.name} / {c.persian_name}")
    if len(GATED_COMMANDS) > 8:
        lines.append(f"  ... و {len(GATED_COMMANDS) - 8} دستور دیگر")
    lines.append("")
    lines.append("⛔ <b>حذف‌شده</b> (حمله/تحریف/خارجی):")
    for c in EXCLUDED_COMMANDS:
        lines.append(f"  • {c.name} / {c.persian_name} — <i>{c.notes[:80]}</i>")
    return "\n".join(lines)


def panel_keyboard():
    """Build an inline keyboard with one row per category of SAFE commands.

    Callback data = the command id (short, ≤64 bytes) — the runner dispatches
    it back into the matching command handler.
    """
    try:
        from telethon import Button
        rows = []
        # Basic + Info first (most-used), then Time
        basic_info = [c for c in SAFE_COMMANDS if c.category in ("Basic", "Info")]
        time_cmds = [c for c in SAFE_COMMANDS if c.category == "Time"]
        for group in (basic_info, time_cmds):
            row = []
            for c in group:
                row.append(Button.inline(c.persian_name, c.id.encode()))
            if row:
                for i in range(0, len(row), 2):
                    rows.append(row[i:i + 2])
        return rows
    except Exception:
        return []


def gated_notice() -> str:
    return (
        "🛡 <b>دستورات پوینده</b> (تأیید دستی):\n"
        "هر دو اجرا باید با <b>تأیید صریحِ</b> شما صورت بگیرد.\n"
        "این دستورات تغییر روی حساب یا گروه شما انجام می‌دهند."
    )


def excluded_notice() -> str:
    return (
        "⛔ <b>دستورات حذف‌شده</b>:\n"
        "این دستورات حمله/تحریف/سرویس خارجی هستند و هرگز اجرا نمی‌شوند.\n"
        "جزئیات در مستندات ردگیری (reverse engineering)."
    )


def approval_keyboard(cmd_id: str):
    """Two buttons: Approve (実行/آتأیید) or Cancel."""
    try:
        from telethon import Button
        return [
            [
                Button.inline("✅ تأیید و اجرا", f"approve:{cmd_id}".encode()),
                Button.inline("⛔ لغو", f"cancel:{cmd_id}".encode()),
            ]
        ]
    except Exception:
        return None
