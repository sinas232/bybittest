"""Recursive menu crawler policy and state identity tests."""
from app.audit.menu_crawler import button_policy, state_key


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
