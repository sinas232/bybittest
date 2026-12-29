"""Bot helper tests — pagination, keyboards, section rendering."""
from __future__ import annotations

from app.core.pagination import paginate
from app.bot.keyboards import main_menu_keyboard, pagination_keyboard
from app.bot.texts import SECTIONS, SECTION_TITLES


def test_paginate_full_pages():
    items = list(range(20))
    pg = paginate(items, 2, 8)
    assert pg.total == 20
    assert pg.total_pages == 3
    assert pg.items == [8, 9, 10, 11, 12, 13, 14, 15]
    assert pg.has_prev and pg.has_next


def test_paginate_first_last():
    items = list(range(5))
    pg = paginate(items, 1, 8)
    assert pg.items == [0, 1, 2, 3, 4]
    assert not pg.has_prev
    assert not pg.has_next
    pg_last = paginate(items, 1, 8)
    assert pg_last.page == 1


def test_main_menu_keyboard_has_sections():
    kb = main_menu_keyboard()
    buttons = [b.text for row in kb.inline_keyboard for b in row]
    assert len(buttons) == len(SECTIONS)
    for key, label in SECTIONS:
        assert label in buttons


def test_pagination_keyboard_contains_page_info():
    kb = pagination_keyboard("command_explorer", 2, 5)
    texts = [b.text for row in kb.inline_keyboard for b in row]
    assert "📄 2/5" in texts


def test_section_titles_complete():
    assert len(SECTION_TITLES) == 18
    assert "account_connection" in SECTION_TITLES
    assert "help" in SECTION_TITLES


def test_section_text_renders_all_sections(isolated_db):
    """Every section must render without exceptions."""
    from app.bot.main import _section_text
    from app.database import crud
    crud.get_or_create_bot(isolated_db, "testbot")

    from app.bot.texts import SECTIONS
    from sqlalchemy import select
    from app.database.base import Commands, Messages, MediaFiles

    for key, _label in SECTIONS:
        text, kb = _section_text(key, isolated_db, 1)
        assert isinstance(text, str) and len(text) > 5


def test_section_text_command_explorer(isolated_db):
    from app.bot.main import _section_text
    from app.database import crud
    bot = crud.get_or_create_bot(isolated_db, "testbot")
    crud.upsert_command(isolated_db, bot.id, "randnum",
                         name="randnum", original_syntax="RANDNUM",
                         persian_description="عدد تصادفی", category="Information",
                         safety_class="SAFE")
    text, kb = _section_text("command_explorer", isolated_db, 1)
    assert "randnum" in text
