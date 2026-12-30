"""Concrete command scenarios and reply/media fixtures for live auditing."""
from __future__ import annotations

import base64
import re
import wave
from dataclasses import dataclass
from pathlib import Path

from app.analyzer.extraction import extract_message


@dataclass(slots=True)
class CommandScenario:
    command_text: str
    reply_kind: str = ""  # text|photo|video|audio|voice|document|sticker
    description: str = "plain command"


_REPLY_TEXT = re.compile(r"(reply|ریپل|پاسخ|با ریپلی|دشمن|دعوت به گروه)", re.I)
_PHOTO = re.compile(r"(ocr|image|photo|عکس|تصویر)", re.I)
_VIDEO = re.compile(r"(reply.*video|video.*reply|ریپل.*ویدیو|ویدیو.*ریپل)", re.I)
_VOICE = re.compile(r"(stext|voice to text|ویس به متن|تبدیل ویس)", re.I)
_AUDIO = re.compile(r"(reply.*music|music.*reply|ریپل.*آهنگ|audio.*reply)", re.I)
_STICKER = re.compile(r"(reply.*sticker|sticker.*reply|ریپل.*استیکر)", re.I)
_DOCUMENT = re.compile(r"(pdf|zip|document|فایل.*ریپل|ریپل.*فایل)", re.I)
# Approval allows ordinary reversible settings, never these action classes.
_DANGEROUS_AUTOMATION = re.compile(
    r"(attack|flood|spam|report|payment|purchase|buy|shop|invoice|"
    r"forcejoin|joinrequest|approvejoin|promote|admin|ban|kick|block|"
    r"حمله|فلاود|اسپم|ریپورت|پرداخت|خرید|عضویت اجباری|درخواست عضویت|"
    r"ادمین|بن|اخراج|بلاک)", re.I,
)


def automatic_policy_block(command) -> str:
    corpus = " ".join([
        command.original_syntax or "", command.command_key or "", command.name or "",
        command.persian_description or "", command.english_description or "",
        command.category or "", command.notes or "",
    ])
    return "BLOCKED_DANGEROUS_ACTION_CLASS" if _DANGEROUS_AUTOMATION.search(corpus) else ""


def _concrete_variants(syntax: str) -> list[str]:
    """Turn documented placeholders into deterministic, harmless examples."""
    alternatives = [part.strip() for part in re.split(r"\s+/\s+", syntax or "") if part.strip()]
    variants: list[str] = []
    for value in alternatives or [syntax.strip()]:
        if not value:
            continue
        value = re.sub(r"<min>\s*-\s*<max>", "100-200", value, flags=re.I)
        replacements = {
            r"<query>": "Imagine Dragons Believer",
            r"<text>": "Arox audit test",
            r"<name>": "audit-item",
            r"<num>": "1",
            r"<id>": "1",
            r"<time>": "1",
            r"<address>": "8.8.8.8",
            r"<code>": "404",
            r"\bTEXT\b": "Arox audit test",
            r"\bQUERY\b": "Imagine Dragons Believer",
            r"\bNUM\b": "1",
            r"\bNAME\b": "audit-file",
            r"\bANS\b": "audit-answer",
            r"\bCMD\b": "audit-command",
            r"\bUSER(?:NAME|ID)?\b": "@self",
            r"\bEMOJI\b": "❤️",
        }
        for pattern, replacement in replacements.items():
            value = re.sub(pattern, replacement, value, flags=re.I)
        # Link/file placeholders require real operator-controlled resources;
        # leaving them concrete-looking would generate invalid external calls.
        if re.search(r"<[^>]+>|\b(?:LINK|FILE|CHATID)\b", value, re.I):
            continue
        if re.search(r"\bOn-Off\b", value, re.I):
            variants.extend([
                re.sub(r"\bOn-Off\b", "on", value, flags=re.I),
                re.sub(r"\bOn-Off\b", "off", value, flags=re.I),
            ])
        else:
            variants.append(value.strip())
    return list(dict.fromkeys(v for v in variants if v))


def plan_command(command) -> list[CommandScenario]:
    syntax = (command.original_syntax or command.command_key or "").strip()
    corpus = " ".join([
        syntax, command.name or "", command.persian_description or "",
        command.english_description or "", command.notes or "",
    ])
    reply_kind = ""
    if _VOICE.search(corpus):
        reply_kind = "voice"
    elif _VIDEO.search(corpus):
        reply_kind = "video"
    elif _AUDIO.search(corpus):
        reply_kind = "audio"
    elif _STICKER.search(corpus):
        reply_kind = "sticker"
    elif _PHOTO.search(corpus) and ("ocr" in corpus.lower() or _REPLY_TEXT.search(corpus)):
        reply_kind = "photo"
    elif _DOCUMENT.search(corpus) and _REPLY_TEXT.search(corpus):
        reply_kind = "document"
    elif _REPLY_TEXT.search(corpus) or syntax.casefold() in {
        "setreaction", "delreaction", "enemy", "inv", "sinfo reply", "del num",
    }:
        reply_kind = "text"

    variants = _concrete_variants(syntax)
    folded = syntax.casefold()
    if folded == "setreaction":
        variants = ["setreaction ❤️"]
    elif folded in {"calc", "calculator", "ماشین حساب"}:
        variants = [f"{syntax} 2+2*3"]

    planned = [CommandScenario(
        command_text=value,
        reply_kind=reply_kind,
        description=(f"reply to {reply_kind} fixture" if reply_kind else "plain command with concrete sample arguments"),
    ) for value in variants]

    # Enabling a feature is not proof that it works. Follow a documented `on`
    # activation with a harmless real input tailored to that capability.
    if any(re.search(r"(?:^|\s)on$", value, re.I) for value in variants):
        from app.audit.feature_scenarios import plan_feature_scenario
        feature, _reason = plan_feature_scenario(corpus)
        if feature:
            test_input = feature.input_text
            if feature.feature_id in {"font_style", "text_transform", "auto_reaction", "auto_reply"}:
                test_input = f"{test_input} — {feature.feature_id}"
            planned.append(CommandScenario(
                command_text=test_input,
                description=(
                    f"post-activation behaviour test for {feature.feature_id}; "
                    f"expected: {feature.expected}"
                ),
            ))
    return planned


class FixtureManager:
    """Reuse existing group media first; generate safe local fixtures second."""

    def __init__(self, service, peer, namespace: str):
        self.service = service
        self.client = service.client
        self.peer = peer
        self.namespace = namespace
        self.cache: dict[str, object | None] = {}

    async def _find_recent(self, kind: str):
        messages = await self.client.get_messages(self.peer, limit=200)
        for message in messages or []:
            snap = extract_message(message)
            media_type = (snap.get("media") or {}).get("type", "")
            if kind == "text" and snap.get("text"):
                return message
            if kind == media_type:
                return message
            if kind == "audio" and media_type in {"audio", "voice"}:
                return message
            if kind == "document" and media_type == "document":
                return message
        return None

    def _fixture_dir(self) -> Path:
        path = self.service.settings.data_dir / "fixtures" / self.namespace
        path.mkdir(parents=True, exist_ok=True)
        return path

    async def _configured(self, kind: str):
        raw = getattr(self.service.settings, f"audit_fixture_{kind}", "") or ""
        if not raw:
            return None
        path = Path(raw).expanduser()
        if not path.is_absolute():
            path = Path.cwd() / path
        if not path.is_file():
            return None
        kwargs = {}
        if kind == "voice":
            kwargs["voice_note"] = True
        if kind == "sticker":
            kwargs["force_document"] = False
        return await self.client.send_file(self.peer, str(path), **kwargs)

    async def _generate(self, kind: str):
        directory = self._fixture_dir()
        if kind == "text":
            return await self.client.send_message(
                self.peer, "Arox audit fixture — متن آزمایشی برای دستورهای reply",
            )
        if kind == "photo":
            path = directory / "fixture.png"
            if not path.exists():
                path.write_bytes(base64.b64decode(
                    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
                ))
            return await self.client.send_file(self.peer, str(path), caption="Arox audit photo fixture")
        if kind in {"audio", "voice"}:
            path = directory / "fixture.wav"
            if not path.exists():
                with wave.open(str(path), "wb") as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(8000)
                    wav.writeframes(b"\x00\x00" * 8000)
            return await self.client.send_file(
                self.peer, str(path), voice_note=(kind == "voice"),
                caption="Arox audit audio fixture" if kind == "audio" else None,
            )
        if kind == "document":
            path = directory / "fixture.pdf"
            if not path.exists():
                path.write_bytes(
                    b"%PDF-1.1\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
                    b"2 0 obj<</Type/Pages/Count 0>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
                )
            return await self.client.send_file(self.peer, str(path), force_document=True)
        # Valid video/sticker encoding is intentionally not fabricated. Reuse
        # real group media or operator-provided fixtures in a later run.
        return None

    async def get(self, kind: str):
        if not kind:
            return None
        if kind in self.cache:
            return self.cache[kind]
        message = await self._find_recent(kind)
        if message is None:
            message = await self._configured(kind)
        if message is None:
            message = await self._generate(kind)
        self.cache[kind] = message
        return message
