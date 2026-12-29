"""Recursive, evidence-first crawler for inline selfbot menus.

Every callback branch is replayed from the root command so sibling branches
are not lost when a message is edited in place. URL/payment/destructive
buttons are documented but never activated automatically.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select

from app.analyzer.extraction import extract_message
from app.archive.response import archive_message
from app.database import crud
from app.database.base import (
    AuditRun, MenuCrawlEdge, MenuCrawlState,
)
from app.database.session import get_session

logger = logging.getLogger(__name__)

_BLOCKED_LABEL = re.compile(
    r"(خرید|پرداخت|کارت|فاکتور|حذف|پاکسازی|خروج|بن|مسدود|ریپورت|"
    r"اتک|حمله|دشمن|اسپم|جوین|عضویت|تأیید همه|accept all|delete|"
    r"remove|ban|report|attack|payment|buy|logout|revoke)",
    re.I,
)


@dataclass(slots=True)
class CrawlResult:
    run_id: int
    states: int
    edges: int
    clicked: int
    blocked: int
    failed: int


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def state_key(snapshot: dict) -> str:
    stable = {
        "text": snapshot.get("text", ""),
        "keyboard": snapshot.get("keyboard", {}),
        "media": snapshot.get("media"),
    }
    return hashlib.sha256(_json(stable).encode("utf-8")).hexdigest()


def button_policy(button: dict) -> tuple[bool, str]:
    """Return (may_click, reason); discovery is retained either way."""
    kind = (button.get("type") or "other").lower()
    label = button.get("text") or ""
    if kind in {"url", "webapp", "switch_inline", "userbot"}:
        return False, f"EXTERNAL_{kind.upper()}"
    if kind != "callback":
        return False, "NON_CALLBACK"
    if _BLOCKED_LABEL.search(label):
        return False, "BLOCKED_STATE_CHANGE"
    return True, "CALLBACK"


class MenuCrawler:
    def __init__(self, service):
        self.service = service
        self.client = service.client
        self.settings = service.settings

    async def _wait_state(self, peer, message_id: int, *, baseline: str = "",
                          timeout: float = 12.0):
        deadline = time.monotonic() + timeout
        last_key = ""
        stable_count = 0
        best = None
        while time.monotonic() < deadline:
            current = await self.client.get_messages(peer, ids=message_id)
            candidates = [current] if current else []
            recent = await self.client.get_messages(peer, limit=10, min_id=max(0, message_id - 1))
            candidates.extend(list(recent or []))
            for msg in candidates:
                if not msg:
                    continue
                snap = extract_message(msg)
                mid = int(snap.get("message_id") or 0)
                reply = int(snap.get("reply_to_message_id") or 0)
                if mid != message_id and mid < message_id and reply != message_id:
                    continue
                key = state_key(snap)
                changed = key != baseline
                if changed:
                    best = (msg, snap, key)
                    if key == last_key:
                        stable_count += 1
                    else:
                        last_key = key
                        stable_count = 1
                    if stable_count >= 2:
                        return best
            await asyncio.sleep(max(0.2, float(self.settings.audit_poll_interval)))
        return best

    async def _start_root(self, peer, command: str):
        sent = await self.client.send_message(peer, command)
        initial = extract_message(sent)
        result = await self._wait_state(
            peer, int(sent.id), baseline=state_key(initial),
            timeout=max(4.0, float(self.settings.audit_observe_seconds)),
        )
        if result is None:
            # Preserve the command itself as evidence even when no menu opens.
            return sent, initial
        message, snapshot, _key = result
        return message, snapshot

    async def _click(self, peer, message, snapshot: dict, row: int, column: int):
        buttons = getattr(message, "buttons", None)
        if not buttons:
            # Refetching populates Telethon's MessageButton wrappers.
            message = await self.client.get_messages(peer, ids=int(message.id))
            buttons = getattr(message, "buttons", None)
        if not buttons or row >= len(buttons) or column >= len(buttons[row]):
            raise RuntimeError(f"button [{row},{column}] no longer exists")
        wrapper = buttons[row][column]
        baseline = state_key(snapshot)
        await wrapper.click()
        result = await self._wait_state(
            peer, int(message.id), baseline=baseline,
            timeout=max(4.0, float(self.settings.audit_observe_seconds)),
        )
        if result is None:
            raise RuntimeError("callback produced no observable state change")
        next_message, next_snapshot, _key = result
        return next_message, next_snapshot

    async def _replay(self, peer, command: str, path: tuple[tuple[int, int], ...]):
        message, snapshot = await self._start_root(peer, command)
        for row, column in path:
            message, snapshot = await self._click(peer, message, snapshot, row, column)
            await asyncio.sleep(max(0.2, float(self.settings.audit_command_delay) / 2))
        return message, snapshot

    @staticmethod
    def _store_state(run_id: int, snapshot: dict, depth: int,
                     path: tuple[tuple[int, int], ...]) -> MenuCrawlState:
        key = state_key(snapshot)
        keyboard = snapshot.get("keyboard", {})
        title = (snapshot.get("text") or "").strip().splitlines()[0][:256] or f"menu-{key[:8]}"
        with get_session() as db:
            existing = db.execute(select(MenuCrawlState).where(
                MenuCrawlState.run_id == run_id,
                MenuCrawlState.state_key == key,
            )).scalar_one_or_none()
            if existing:
                return existing
            row = MenuCrawlState(
                run_id=run_id, state_key=key, title=title,
                text=snapshot.get("text", ""), depth=depth,
                path_json=_json(path), snapshot_json=_json(snapshot),
                buttons_json=_json(keyboard.get("flat", [])),
            )
            db.add(row)
            db.commit()
            db.refresh(row)
            return row

    @staticmethod
    def _store_edge(run_id: int, from_id: int, button: dict, status: str,
                    to_id: int | None = None, error: str = "") -> None:
        with get_session() as db:
            db.add(MenuCrawlEdge(
                run_id=run_id, from_state_id=from_id, to_state_id=to_id,
                row_index=int(button.get("row", 0)),
                column_index=int(button.get("column", 0)),
                label=str(button.get("text", ""))[:256],
                button_type=str(button.get("type", "other"))[:32],
                data_ref=str(button.get("data_ref", ""))[:512],
                status=status, error_info=error,
            ))
            db.commit()

    async def crawl(self, root_command: str = "پنل", *, max_depth: int = 8,
                    max_states: int = 250, requested_by: int | None = None,
                    progress=None) -> CrawlResult:
        target = self.service.active_target()
        if not target:
            raise RuntimeError("ابتدا یک گروه قابل‌نوشتن را با target تعیین کنید")
        peer = await self.service.resolve_peer(target.peer_ref)
        with get_session() as db:
            account = crud.get_account(db)
            session = crud.create_session(db, account.id if account else None)
            run = AuditRun(
                run_type="menu_crawl", status="RUNNING", target_id=target.id,
                requested_by=requested_by, started_at=datetime.utcnow(),
                options_json=_json({
                    "root_command": root_command,
                    "max_depth": max_depth, "max_states": max_states,
                }),
            )
            db.add(run)
            db.commit()
            run_id, session_id = run.id, session.id

        states = edges = clicked = blocked = failed = 0
        seen: dict[str, int] = {}
        queued: set[tuple[tuple[int, int], ...]] = {()}
        queue: list[tuple[tuple[int, int], ...]] = [()]
        try:
            while queue and states < max_states:
                path = queue.pop(0)
                message, snapshot = await self._replay(peer, root_command, path)
                key = state_key(snapshot)
                node = self._store_state(run_id, snapshot, len(path), path)
                if key not in seen:
                    seen[key] = node.id
                    states += 1
                    with get_session() as db:
                        archive_message(db, session_id, "account", snapshot)
                buttons = snapshot.get("keyboard", {}).get("flat", [])
                if len(path) >= max_depth:
                    for button in buttons:
                        self._store_edge(run_id, node.id, button, "MAX_DEPTH")
                        edges += 1
                    continue

                for button in buttons:
                    edges += 1
                    may_click, policy = button_policy(button)
                    if not may_click:
                        blocked += 1
                        self._store_edge(run_id, node.id, button, policy)
                        continue
                    step = (int(button.get("row", 0)), int(button.get("column", 0)))
                    child_path = path + (step,)
                    try:
                        # Replay for every edge because a callback commonly
                        # edits the current message and destroys sibling state.
                        branch_message, branch_snapshot = await self._replay(peer, root_command, path)
                        _next_message, next_snapshot = await self._click(
                            peer, branch_message, branch_snapshot, *step,
                        )
                        clicked += 1
                        child = self._store_state(run_id, next_snapshot, len(child_path), child_path)
                        child_key = state_key(next_snapshot)
                        self._store_edge(run_id, node.id, button, "CLICKED", child.id)
                        if child_key not in seen and child_path not in queued and len(seen) < max_states:
                            queued.add(child_path)
                            queue.append(child_path)
                        with get_session() as db:
                            archive_message(db, session_id, "account", next_snapshot)
                    except Exception as exc:
                        failed += 1
                        self._store_edge(
                            run_id, node.id, button, "CLICK_FAILED",
                            error=f"{type(exc).__name__}: {exc}",
                        )
                    if progress:
                        await progress(states, edges, button.get("text", ""))
                    await asyncio.sleep(max(0.2, float(self.settings.audit_command_delay)))

            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "COMPLETED"
                run.total_items = edges
                run.completed_items = edges
                run.succeeded_items = clicked
                run.failed_items = failed
                run.skipped_items = blocked
                run.summary_json = _json({
                    "states": states, "edges": edges, "clicked": clicked,
                    "blocked": blocked, "failed": failed,
                })
                run.finished_at = datetime.utcnow()
                crud.close_session(db, session_id, f"menu crawl #{run_id}: {states} states")
                db.commit()
            return CrawlResult(run_id, states, edges, clicked, blocked, failed)
        except Exception as exc:
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "FAILED"
                run.error_info = f"{type(exc).__name__}: {exc}"
                run.finished_at = datetime.utcnow()
                crud.close_session(db, session_id, run.error_info)
                db.commit()
            raise
