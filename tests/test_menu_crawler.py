"""Recursive menu crawler policy and state identity tests."""
import asyncio
from types import SimpleNamespace

from app.audit.menu_crawler import (
    MenuCrawler, button_policy, state_key, layout_key, transition_analysis,
)


def test_callback_navigation_is_clickable():
    allowed, reason = button_policy({"type": "callback", "text": "راهنما", "data_ref": "01"})
    assert allowed is True
    assert reason == "CALLBACK"


def test_external_and_destructive_buttons_are_documented_not_clicked():
    assert button_policy({"type": "url", "text": "سایت", "data_ref": "https://example.com"}) == (
        False, "EXTERNAL_URL"
    )
    allowed, reason = button_policy({"type": "callback", "text": "حذف حساب", "data_ref": "ff"})
    assert allowed is False
    assert reason == "BLOCKED_STATE_CHANGE"


def test_state_key_ignores_message_id_but_tracks_keyboard():
    base = {
        "text": "menu", "media": None,
        "keyboard": {"rows": [[{"text": "A", "type": "callback"}]]},
        "message_id": 1,
    }
    other_message = dict(base, message_id=999)
    assert state_key(base) == state_key(other_message)
    changed = dict(base, keyboard={"rows": [[{"text": "B", "type": "callback"}]]})
    assert state_key(base) != state_key(changed)


def test_layout_key_collapses_toggle_markers_but_state_keeps_them():
    before = {
        "text": "تنظیمات", "media": None,
        "keyboard": {"flat": [{"row": 0, "column": 0, "text": "مدرن (✖️)", "type": "callback"}]},
    }
    after = {
        "text": "تنظیمات", "media": None,
        "keyboard": {"flat": [{"row": 0, "column": 0, "text": "مدرن (✔️)", "type": "callback"}]},
    }
    assert state_key(before) != state_key(after)
    assert layout_key(before) == layout_key(after)
    analysis = transition_analysis(before, after, before["keyboard"]["flat"][0])
    assert analysis["effect"]["kind"] == "toggle_or_setting"
    assert analysis["presentation"]["ordering"] == "row 0, column 0"


def test_no_change_callback_needs_no_back_or_root_replay():
    settings = SimpleNamespace(
        menu_poll_interval=0.01, menu_action_timeout=0.1,
        menu_action_delay=0.01, menu_root_timeout=0.1,
    )
    crawler = MenuCrawler(SimpleNamespace(client=object(), settings=settings))
    snap = {"text": "menu", "media": None, "keyboard": {"flat": []}}
    message = SimpleNamespace(id=1)
    restored_message, restored, method = asyncio.run(crawler._restore_parent(
        None, "پنل", (), snap, message, dict(snap), (0, 0),
    ))
    assert restored_message is message
    assert restored == snap
    assert method == "no_visible_change"
    assert crawler.replay_fallbacks == 0
