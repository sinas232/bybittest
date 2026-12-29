"""Message/keyboard extraction tests."""
from __future__ import annotations

from app.analyzer.extraction import extract_message


def _msg(text="hi", **overrides):
    base = {
        "message": text,
        "entities": [],
        "buttons": [],
        "media": None,
        "sender_id": 111,
        "chat_id": 222,
        "id": 333,
        "date": None,
    }
    base.update(overrides)
    return base


def test_extract_plain_text():
    snap = extract_message(_msg("hello world"))
    assert snap["text"] == "hello world"
    assert snap["keyboard"]["buttons_total"] == 0
    assert snap["media"] is None


def test_extract_entities_and_keyboard():
    class Btn:
        def __init__(self, t, ty="url", url="", data=""):
            self.text = t
            self.type = ty
            self.url = url
            self.data = data

    # emulate a keyboard as nested rows of buttons
    msg = _msg("hello")
    msg["buttons"] = [
        [Btn("Menu", "url", url="https://example.com"), Btn("Done", "callback", data="cb_data")],
        [Btn("More", "url", url="https://example.com/2")],
    ]
    snap = extract_message(msg)
    assert snap["keyboard"]["buttons_total"] == 3
    assert len(snap["keyboard"]["rows"]) == 2
    flat = snap["keyboard"]["flat"]
    assert flat[0]["type"] == "url"
    assert flat[0]["data_ref"] == "https://example.com"
    assert flat[1]["type"] == "callback"
    # Live audits preserve the callback payload for exact menu reconstruction;
    # the observer never clicks it automatically.
    assert flat[1]["data_ref"] == "cb_data"


def test_extract_emoji_wording():
    # text with an emoji survives round-trip
    snap = extract_message(_msg("سلام 🤖 دنیا"))
    assert "سلام" in snap["text"]
    assert "🤖" in snap["text"]


def test_extract_media():
    class Media:
        __class__ = type("Photo", (), {})
        type = "photo"
        file_id = 123456
        size = 1024
        width = 800
        height = 600

    msg = _msg("")
    msg["media"] = Media()
    snap = extract_message(msg)
    assert snap["media"] is not None
    assert snap["media"]["type"] == "photo"
    assert snap["media"]["dimensions"] == "800x600"
    assert snap["media"]["size_bytes"] == 1024
