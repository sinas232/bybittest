"""Structured extraction of commands from free-text channel posts.

Works on any text (Telegram post, bot help message) and returns a list of
structured command records. Pure functions — safe to use for tests.

Documented-in-channel behavior is recorded as DOCUMENTATION, not verified
runtime behavior.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

# A command token: 2-64 chars of a-zA-Z0-9_- with an optional leading slash,
# or a Persian command line like "command - Persian text".
_CODE_RE = re.compile(r"`([^`\n]+)`")
_FENCE_RE = re.compile(r"```([^`]*)```", re.DOTALL)


@dataclass
class CommandRecord:
    name: str
    syntax: str = ""
    persian_description: str = ""
    english_description: str = ""
    category: str = "Other"
    evidence: str = ""
    source_post_id: str = ""
    arguments: list = field(default_factory=list)

    def key(self) -> str:
        return self.name.lower().lstrip("/")


def extract_code_blocks(text: str) -> list[str]:
    """Return the content of every ``` fenced block."""
    return [m.group(1).strip() for m in _FENCE_RE.finditer(text or "")]


def extract_inline_codes(text: str) -> list[str]:
    """Return every backtick-wrapped literal."""
    return [m.group(1).strip() for m in _CODE_RE.finditer(text or "") if m.group(1).strip()]


def _split_persian(text: str) -> tuple[str, str]:
    """Split a 'command - description' line. Returns (desc, rest)."""
    if "-" in text:
        head, tail = text.split("-", 1)
        return tail.strip(), head.strip()
    if ":" in text:
        head, tail = text.split(":", 1)
        return tail.strip(), head.strip()
    return text.strip(), ""


def parse_command_line(line: str, source_post_id: str = "") -> CommandRecord | None:
    """Parse a single line into a command record, or None if not a command."""
    line = line.strip()
    if not line:
        return None
    # drop emoji bullets and decorations
    m = re.match(r"^[\s🔺🔹●●✖✖]*([A-Za-z0-9_-]{2,64})\b(.*)$", line)
    if not m:
        return None
    name = m.group(1).strip()
    rest = (m.group(2) or "").strip()
    # remove Persian command suffix like "تنظیم واکنش" after an em-dash
    persian_desc = ""
    syntax = name
    if "-" in rest or "→" in rest:
        desc, syntax_extra = _split_persian(rest)
        persian_desc = desc
        syntax = syntax_extra or name
    elif rest:
        persian_desc = rest
    # clean the name into a canonical key
    key = name.lower().lstrip("/")
    return CommandRecord(
        name=name,
        syntax=syntax,
        persian_description=persian_desc,
        category="Other",
        evidence=line[:256],
        source_post_id=source_post_id,
    )


def extract_commands_from_text(text: str, source_post_id: str = "") -> list[CommandRecord]:
    """Extract all commands documented in a post."""
    text = text or ""
    records: list[CommandRecord] = []
    # 1) fenced code blocks (often lines of commands)
    for block in extract_code_blocks(text):
        for line in block.splitlines():
            rec = parse_command_line(line, source_post_id)
            if rec:
                records.append(rec)
    # 2) inline codes with an adjacent Persian description
    for inline in extract_inline_codes(text):
        rec = parse_command_line(inline, source_post_id)
        if rec and all(r.key() != rec.key() for r in records):
            records.append(rec)
    # dedupe by key (keep first)
    seen = set()
    out = []
    for r in records:
        k = r.key()
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def merge_records(*groups: Iterable[CommandRecord]) -> list[CommandRecord]:
    seen = {}
    for group in groups:
        for r in group:
            k = r.key()
            if k in seen:
                # keep the richer record
                if (r.persian_description and not seen[k].persian_description) or (
                        r.syntax and not seen[k].syntax):
                    seen[k] = r
            else:
                seen[k] = r
    return list(seen.values())
