"""Deep extraction of a message's content.

Works on telethon-like message objects or plain dicts (for tests).
Captures content, entities, inline keyboards, media metadata and structure.
"""
from __future__ import annotations

import re
from datetime import datetime

# friendly names for telethon entity types (best-effort)
_ENTITY_NAMES = {
    "bold": "bold",
    "italic": "italic",
    "code": "inline_code",
    "pre": "preformatted",
    "underline": "underline",
    "strike": "strikethrough",
    "link": "url_text_link",
    "url": "url",
    "mention": "mention",
    "phone": "phone",
    "email": "email",
    "hashtag": "hashtag",
    "cashtag": "cashtag",
    "custom_emoji": "custom_emoji",
    "block_quote": "block_quote",
    "spoiler": "spoiler",
    "text_link": "text_link",
    "rtl_text": "rtl",
    "strong": "bold",
}


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def extract_text(msg) -> str:
    return _get(msg, "message", _get(msg, "text", "")) or ""


def extract_entities(msg) -> list:
    raw = _get(msg, "entities", []) or []
    out = []
    for e in raw:
        try:
            etype = getattr(e, "type", None)
            ename = getattr(etype, "name", None) or str(etype)
            # telethon entities: TypedMessageEntity with .type == TypedMessageEntity.BOLD
            simple = ename.split(".")[-1].lower() if ename else "other"
            name = _ENTITY_NAMES.get(simple, simple if simple != "other" else "other")
            entry = {
                "type": name,
                "offset": getattr(e, "offset", None),
                "length": getattr(e, "length", None),
            }
            url = getattr(e, "url", None)
            if url:
                entry["url"] = url
            user_id = getattr(e, "user_id", None)
            if user_id:
                entry["user_id"] = int(user_id)
            out.append(entry)
        except Exception:
            continue
    return out


def _flatten_buttons(buttons, row: int = 0) -> list:
    """Flatten telethon-like inline-keyboard buttons."""
    out = []
    if not buttons:
        return out
    idx = 0
    try:
        for r_idx, row_buttons in enumerate(buttons or []):
            for c_idx, btn in enumerate(row_buttons or []):
                entry = {
                    "row": r_idx,
                    "column": c_idx,
                    "text": _get(btn, "text", ""),
                    "type": "unknown",
                    "data_ref": "",
                }
                # Telethon exposes a MessageButton wrapper whose low-level
                # button carries the useful class/data.  Synthetic test
                # objects generally expose those fields directly.
                inner = _get(btn, "button", None)
                btn_name = type(btn).__name__.lower()
                inner_name = type(inner).__name__.lower() if inner is not None else ""
                attr_kind = str(_get(btn, "kind", _get(btn, "type", ""))).lower()
                combined = f"{btn_name} {inner_name} {attr_kind}"
                url = _get(btn, "url", "") or _get(inner, "url", "")
                data = _get(btn, "data", None) or _get(inner, "data", None) or _get(btn, "callback", None)
                if "url" in combined and "switch" not in combined:
                    entry["type"] = "url"
                    entry["data_ref"] = url
                elif "callback" in combined or "query" in combined or data is not None:
                    entry["type"] = "callback"
                    # Callback payloads can disclose internal implementation
                    # details; keep a non-secret hex representation for exact
                    # menu reconstruction rather than executing it.
                    if isinstance(data, bytes):
                        entry["data_ref"] = data.hex()
                    else:
                        entry["data_ref"] = str(data or "[callback]")
                elif "web" in combined:
                    entry["type"] = "webapp"
                    entry["data_ref"] = url
                elif "switch" in combined and "inline" in combined:
                    entry["type"] = "switch_inline"
                    entry["data_ref"] = str(_get(inner, "query", "") or "[switch_inline]")
                elif "user" in combined:
                    entry["type"] = "userbot"
                else:
                    entry["type"] = "other"
                # Telegram clients determine actual pixel dimensions. MTProto
                # exposes row/column and, on newer button constructors, a
                # semantic style (default/primary/success/danger). Preserve it
                # when available rather than inventing RGB values.
                style = _get(btn, "style", None) or _get(inner, "style", None)
                if style is not None:
                    entry["style"] = getattr(style, "name", None) or str(style)
                entry["text_length"] = len(str(entry["text"] or ""))
                entry["requires_password"] = bool(
                    _get(btn, "requires_password", False)
                    or _get(inner, "requires_password", False)
                )
                out.append(entry)
            idx += 1
    except Exception:
        pass
    return out


def extract_keyboard(msg) -> dict:
    """Return {rows:[[buttons]], flat:[buttons], buttons_total}."""
    raw = _get(msg, "buttons", None)
    if raw is None:
        raw = _get(msg, "reply_markup", None)
    if raw is None:
        return {"rows": [], "flat": [], "buttons_total": 0}
    flat = _flatten_buttons(raw)
    rows_map: dict[int, list] = {}
    for b in flat:
        rows_map.setdefault(b["row"], []).append(b)
    rows = [rows_map[i] for i in sorted(rows_map)]
    return {"rows": rows, "flat": flat, "buttons_total": len(flat)}


def extract_media(msg) -> dict | None:
    media = _get(msg, "media", None)
    if not media:
        return None
    mtype_obj = _get(media, "__class__", None)
    mtype = "unknown"
    try:
        mtype = media.__class__.__name__.lower()
    except Exception:
        pass
    entry = {
        "type": _media_friendly_type(mtype),
        "caption": _get(msg, "media_caption", _get(msg, "text", "")) or "",
        "file_id": _get(media, "file_id", _get(media, "id", None)) or "",
        "size_bytes": int(_get(media, "size", 0) or 0),
        "dimensions": _dimensions_str(media),
    }
    return entry


def _media_friendly_type(mtype: str) -> str:
    if "photo" in mtype:
        return "photo"
    if "video" in mtype:
        return "video"
    if "document" in mtype:
        return "document"
    if "audio" in mtype:
        return "audio"
    if "voice" in mtype:
        return "voice"
    if "sticker" in mtype:
        return "sticker"
    if "animation" in mtype:
        return "animation"
    return "other"


def _dimensions_str(media) -> str:
    w = _get(media, "width", None) or _get(media, "w", None)
    h = _get(media, "height", None) or _get(media, "h", None)
    if w and h:
        return f"{w}x{h}"
    return ""


def extract_reactions(msg) -> list[dict]:
    """Best-effort normalized reaction counters (Telethon or dict input)."""
    raw = _get(msg, "reactions", None)
    results = _get(raw, "results", raw if isinstance(raw, list) else []) or []
    out = []
    for item in results:
        reaction = _get(item, "reaction", item)
        emoticon = _get(reaction, "emoticon", "")
        document_id = _get(reaction, "document_id", None)
        out.append({
            "emoji": emoticon,
            "custom_emoji_id": int(document_id) if document_id else None,
            "count": int(_get(item, "count", 0) or 0),
            "chosen": bool(_get(item, "chosen", False)),
        })
    return out


def extract_message(msg) -> dict:
    result = {
        "text": extract_text(msg),
        "entities": extract_entities(msg),
        "keyboard": extract_keyboard(msg),
        "media": extract_media(msg),
        "reactions": extract_reactions(msg),
        "from_user_id": _get(msg, "sender_id", _get(msg, "author_id", None)),
        "chat_id": _get(msg, "chat_id", None),
        "message_id": _get(msg, "id", None),
        "timestamp": _get(msg, "date", None) or _get(msg, "created_at", None),
        "edited_at": _get(msg, "edit_date", None) or _get(msg, "edited_at", None) or _get(msg, "edited", None),
        "reply_to_message_id": _get(msg, "reply_to_msg_id", _get(msg, "reply_to", None)),
    }
    # serialize timestamps (may be datetime or epoch)
    for key in ("timestamp", "edited_at"):
        ts = result[key]
        if ts is not None and not isinstance(ts, str):
            try:
                result[key] = ts.isoformat()
            except Exception:
                result[key] = str(ts)
    return result


def message_to_snapshot(msg) -> dict:
    """Legacy alias kept for compatibility."""
    return extract_message(msg)
