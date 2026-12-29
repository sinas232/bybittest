"""Inline keyboard builders (all Persian)."""
from __future__ import annotations

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.bot.texts import SECTIONS, BUTTONS


def main_menu_keyboard() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for i, (key, label) in enumerate(SECTIONS):
        b.button(text=label, callback_data=f"section:{key}:1")
    b.adjust(2, 2, 2, 2, 2, 2)
    return b.as_markup()


def pagination_keyboard(section: str, page: int, total: int, extra_row: list | None = None) -> InlineKeyboardMarkup:
    """Pagination row with prev/next + page counter."""
    b = InlineKeyboardBuilder()
    row = []
    if page > 1:
        row.append(InlineKeyboardButton(text="⬅️ قبلی", callback_data=f"section:{section}:{page-1}"))
    row.append(InlineKeyboardButton(text=f"📄 {page}/{total}", callback_data="noop"))
    if page < total:
        row.append(InlineKeyboardButton(text="بعدی ➡️", callback_data=f"section:{section}:{page+1}"))
    if extra_row:
        row.extend(extra_row)
    for btn in row:
        b.add(btn)
    b.adjust(len(row) if row else 1)
    b.row(InlineKeyboardButton(text=BUTTONS["back"], callback_data="back"),
          InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu"))
    return b.as_markup()


def back_row() -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text=BUTTONS["back"], callback_data="back"),
            InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu")]


def admin_keyboard() -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text="➕ افزودن", callback_data="admin:add"),
            InlineKeyboardButton(text="➖ حذف", callback_data="admin:remove")]


def export_keyboard() -> list[InlineKeyboardButton]:
    return [
        InlineKeyboardButton(text="📦 ZIP کامل", callback_data="export:zip"),
        InlineKeyboardButton(text="🪟 JSON", callback_data="export:json"),
        InlineKeyboardButton(text="✅ CSV", callback_data="export:csv"),
        InlineKeyboardButton(text="🌐 HTML", callback_data="export:html"),
    ]
