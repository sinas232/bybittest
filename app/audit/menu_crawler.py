"""Stateful recursive crawler for inline selfbot menus.

It prefers the menu's own Back button and reversible same-layout toggles. The
root command is replayed only when navigation cannot restore the parent. This
keeps traffic low while preserving every observed state and transition.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select

from app.analyzer.extraction import extract_message
from app.archive.response import archive_message
from app.database import crud
from app.database.base import AuditRun, MenuCrawlEdge, MenuCrawlState
from app.database.session import get_session
from app.audit.feature_scenarios import FeatureScenario, plan_feature_scenario, visible_toggle_state
from app.analyzer.intelligence import IntelligenceEngine, IntelligenceResult

logger = logging.getLogger(__name__)

_BLOCKED_LABEL = re.compile(
    r"(خرید|پرداخت|کارت|فاکتور|حذف حساب|پاکسازی کامل|خروج از حساب|بن|"
    r"ریپورت|اتک|حمله|دشمن|اسپم|تأیید همه|accept all|delete account|"
    r"ban|report|attack|payment|buy|logout|revoke)", re.I,
)
_BACK_LABEL = re.compile(r"(^|\s)(بازگشت|برگشت|قبلی|back|return|previous)(\s|$)", re.I)
_STATE_MARKERS = re.compile(r"[\s()（）\[\]]*(?:✔️|✅|✖️|❌|☑️|🔘|⚪|🟢|🔴|on|off)[\s()（）\[\]]*", re.I)
_NON_FEATURE_CONTROL = re.compile(
    r"^\s*(?:\d{2,4}[/.-]\d{1,2}[/.-]\d{1,2}|[\d.]+\s*روز|"
    r"region\s*:.*|منطقه\s*:.*|صفحه\s*\d+|page\s*\d+)\s*$", re.I,
)
_SEMANTIC_FEATURE_HINT = re.compile(
    r"(فعال|قابلیت|راهنما|پاسخ|تبدیل|خودکار|ماشین.?حساب|ترجمه|فونت|"
    r"واکنش|هوا|قیمت|جستجو|enable|feature|auto|calculator|translate|"
    r"reaction|weather|search|format)", re.I,
)


@dataclass(slots=True)
class CrawlResult:
    run_id: int
    states: int
    edges: int
    clicked: int
    blocked: int
    failed: int
    feature_verified: int = 0
    feature_no_response: int = 0
    feature_skipped: int = 0
    back_restores: int = 0
    replay_fallbacks: int = 0


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def state_key(snapshot: dict) -> str:
    stable = {
        "text": snapshot.get("text", ""),
        "keyboard": snapshot.get("keyboard", {}),
        "media": snapshot.get("media"),
    }
    return hashlib.sha256(_json(stable).encode("utf-8")).hexdigest()


def _normalized_label(text: str) -> str:
    return " ".join(_STATE_MARKERS.sub(" ", text or "").split()).casefold()


def layout_key(snapshot: dict) -> str:
    """Identity of a page layout, ignoring on/off/checkmark state changes."""
    keyboard = snapshot.get("keyboard", {})
    buttons = [{
        "row": b.get("row"), "column": b.get("column"),
        "text": _normalized_label(str(b.get("text", ""))),
        "type": b.get("type"), "style": b.get("style", ""),
    } for b in keyboard.get("flat", [])]
    # The first line usually identifies the page while later lines may contain
    # volatile status values.
    title = (snapshot.get("text") or "").strip().splitlines()[:1]
    payload = {"title": title, "buttons": buttons}
    return hashlib.sha256(_json(payload).encode("utf-8")).hexdigest()


def button_policy(button: dict) -> tuple[bool, str]:
    kind = (button.get("type") or "other").lower()
    label = button.get("text") or ""
    if kind in {"url", "webapp", "switch_inline", "userbot"}:
        return False, f"EXTERNAL_{kind.upper()}"
    if kind != "callback":
        return False, "NON_CALLBACK"
    if _BLOCKED_LABEL.search(label):
        return False, "BLOCKED_STATE_CHANGE"
    return True, "CALLBACK"


def transition_analysis(source: dict, destination: dict | None, button: dict,
                        restore_method: str = "") -> dict:
    """Agent-ready semantic description derived only from observed evidence."""
    source_text = source.get("text", "") or ""
    destination = destination or {}
    dest_text = destination.get("text", "") or ""
    same_layout = bool(destination) and layout_key(source) == layout_key(destination)
    same_state = bool(destination) and state_key(source) == state_key(destination)
    return {
        "activation": {
            "action": "click_callback" if button.get("type") == "callback" else "open_external",
            "row": button.get("row", 0),
            "column": button.get("column", 0),
            "label": button.get("text", ""),
            "callback_data": button.get("data_ref", ""),
        },
        "presentation": {
            "button_style": button.get("style", "default/unspecified"),
            "text_length": button.get("text_length", len(str(button.get("text", "")))),
            "ordering": f"row {button.get('row', 0)}, column {button.get('column', 0)}",
            "pixel_size": "client-rendered; not exposed by Telegram MTProto",
            "rgb_color": "not exposed; semantic style retained when Telegram provides it",
        },
        "effect": {
            "kind": "no_change" if same_state else ("toggle_or_setting" if same_layout else "navigate"),
            "source_first_line": source_text.splitlines()[0] if source_text else "",
            "destination_first_line": dest_text.splitlines()[0] if dest_text else "",
            "text_changed": source_text != dest_text,
            "keyboard_changed": source.get("keyboard", {}) != destination.get("keyboard", {}),
            "same_layout": same_layout,
            "restore_method": restore_method,
        },
    }


class MenuCrawler:
    def __init__(self, service):
        self.service = service
        self.client = service.client
        self.settings = service.settings
        self.back_restores = 0
        self.replay_fallbacks = 0
        self.intelligence = IntelligenceEngine(self.settings)

    async def _wait_state(self, peer, message_id: int, *, baseline: str = "",
                          timeout: float = 12.0):
        """Fast adaptive wait for an edit/reply.

        Inline callbacks usually edit the same message in milliseconds. Poll
        that cheap path first and inspect recent messages only periodically,
        returning on the first complete Telegram message instead of imposing
        the old two-poll + one-second stability delay.
        """
        deadline = time.monotonic() + timeout
        poll = 0
        while time.monotonic() < deadline:
            poll += 1
            current = await self.client.get_messages(peer, ids=message_id)
            candidates = [current] if current else []
            # New-message responses are less common than edit-in-place. This
            # reduces MTProto calls by roughly half while checking them within
            # < 0.6 s at default settings.
            if current is None or poll % 4 == 0:
                recent = await self.client.get_messages(
                    peer, limit=10, min_id=max(0, message_id - 1),
                )
                candidates.extend(list(recent or []))
            for msg in reversed(candidates):
                if not msg:
                    continue
                snap = extract_message(msg)
                mid = int(snap.get("message_id") or 0)
                reply = int(snap.get("reply_to_message_id") or 0)
                if mid != message_id and mid < message_id and reply != message_id:
                    continue
                key = state_key(snap)
                if key != baseline:
                    return msg, snap, key
            await asyncio.sleep(max(0.05, float(self.settings.menu_poll_interval)))
        return None

    async def _start_root(self, peer, command: str):
        """Open a root with one evidence-preserving retry for slow/cooldown UIs."""
        last = None
        for attempt in range(1, 3):
            sent = await self.client.send_message(peer, command)
            initial = extract_message(sent)
            result = await self._wait_state(
                peer, int(sent.id), baseline=state_key(initial),
                timeout=max(2.0, float(self.settings.menu_root_timeout)),
            )
            if result:
                logger.info(
                    "menu root %r observed on attempt %d: buttons=%d",
                    command, attempt,
                    int((result[1].get("keyboard") or {}).get("buttons_total", 0)),
                )
                return result[0], result[1]
            if int((initial.get("keyboard") or {}).get("buttons_total", 0)):
                return sent, initial
            last = (sent, initial)
            logger.warning("menu root %r had no response on attempt %d/2", command, attempt)
            if attempt == 1:
                await asyncio.sleep(0.75)
        return last

    async def _click(self, peer, message, snapshot: dict, row: int, column: int):
        buttons = getattr(message, "buttons", None)
        if not buttons:
            message = await self.client.get_messages(peer, ids=int(message.id))
            buttons = getattr(message, "buttons", None)
        if not buttons or row >= len(buttons) or column >= len(buttons[row]):
            raise RuntimeError(f"button [{row},{column}] no longer exists")
        baseline = state_key(snapshot)
        callback_answer = await buttons[row][column].click()

        # click() returns after Telegram has processed the callback. In the
        # common edit-in-place case the very first fetch already contains the
        # new menu, so avoid entering a timeout loop at all.
        refreshed = await self.client.get_messages(peer, ids=int(message.id))
        refreshed = refreshed or message
        immediate = extract_message(refreshed)
        if state_key(immediate) != baseline:
            return refreshed, immediate

        answer_meta = {
            "message": getattr(callback_answer, "message", "") or "" if callback_answer else "",
            "alert": bool(getattr(callback_answer, "alert", False)) if callback_answer else False,
            "url": getattr(callback_answer, "url", "") or "" if callback_answer else "",
            "cache_time": getattr(callback_answer, "cache_time", None) if callback_answer else None,
        }
        # A toast/alert/URL is a complete observable response and cannot edit
        # later; return immediately rather than spending the no-change budget.
        if answer_meta["message"] or answer_meta["alert"] or answer_meta["url"]:
            immediate["callback_answer"] = answer_meta
            immediate["callback_no_visible_change"] = True
            return refreshed, immediate

        result = await self._wait_state(
            peer, int(message.id), baseline=baseline,
            timeout=max(0.12, float(self.settings.menu_action_timeout)),
        )
        if result is not None:
            return result[0], result[1]

        # Some buttons deliberately perform no visible mutation. That is valid
        # evidence, not a failure and not a reason to reopen the root menu.
        immediate["callback_answer"] = answer_meta
        immediate["callback_no_visible_change"] = True
        return refreshed, immediate

    async def _replay(self, peer, command: str, path: tuple[tuple[int, int], ...]):
        self.replay_fallbacks += 1
        message, snapshot = await self._start_root(peer, command)
        for row, column in path:
            message, snapshot = await self._click(peer, message, snapshot, row, column)
            await asyncio.sleep(max(0.05, float(self.settings.menu_action_delay)))
        return message, snapshot

    async def _restore_parent(self, peer, command: str, parent_path,
                              parent_snapshot: dict, child_message, child_snapshot,
                              original_step: tuple[int, int]):
        parent_layout = layout_key(parent_snapshot)
        # Callback acknowledged but did not alter the message: we are already
        # at the parent and must not click/replay anything.
        if state_key(child_snapshot) == state_key(parent_snapshot):
            return child_message, child_snapshot, "no_visible_change"
        child_buttons = child_snapshot.get("keyboard", {}).get("flat", [])

        # Preferred: use the UI's own explicit Back button.
        for button in child_buttons:
            if button.get("type") == "callback" and _BACK_LABEL.search(button.get("text", "")):
                try:
                    msg, snap = await self._click(
                        peer, child_message, child_snapshot,
                        int(button.get("row", 0)), int(button.get("column", 0)),
                    )
                    if layout_key(snap) == parent_layout:
                        self.back_restores += 1
                        return msg, snap, "back_button"
                except Exception:
                    pass

        # A same-layout state is usually an on/off selector; clicking the same
        # button again reverts it without reopening the panel.
        if layout_key(child_snapshot) == parent_layout:
            try:
                msg, snap = await self._click(
                    peer, child_message, child_snapshot, *original_step,
                )
                if layout_key(snap) == parent_layout:
                    return msg, snap, "toggle_revert"
            except Exception:
                pass

        # Last resort only: reopen root and replay the path.
        msg, snap = await self._replay(peer, command, parent_path)
        return msg, snap, "root_replay"

    @staticmethod
    def _store_state(run_id: int, snapshot: dict, depth: int, path) -> tuple[MenuCrawlState, bool]:
        key = state_key(snapshot)
        keyboard = snapshot.get("keyboard", {})
        title = (snapshot.get("text") or "").strip().splitlines()[0][:256] or f"menu-{key[:8]}"
        with get_session() as db:
            existing = db.execute(select(MenuCrawlState).where(
                MenuCrawlState.run_id == run_id,
                MenuCrawlState.state_key == key,
            )).scalar_one_or_none()
            if existing:
                return existing, False
            row = MenuCrawlState(
                run_id=run_id, state_key=key, title=title,
                text=snapshot.get("text", ""), depth=depth,
                path_json=_json(path), snapshot_json=_json(snapshot),
                buttons_json=_json(keyboard.get("flat", [])),
            )
            db.add(row)
            db.commit()
            db.refresh(row)
            return row, True

    @staticmethod
    def _store_edge(run_id: int, from_id: int, button: dict, status: str,
                    to_id: int | None = None, analysis: dict | None = None,
                    error: str = "") -> None:
        # analysis is embedded in error_info as structured JSON only for
        # successful rows too, avoiding a schema break on existing SQLite DBs.
        evidence = {"analysis": analysis or {}}
        if error:
            evidence["error"] = error
        with get_session() as db:
            db.add(MenuCrawlEdge(
                run_id=run_id, from_state_id=from_id, to_state_id=to_id,
                row_index=int(button.get("row", 0)),
                column_index=int(button.get("column", 0)),
                label=str(button.get("text", ""))[:256],
                button_type=str(button.get("type", "other"))[:32],
                data_ref=str(button.get("data_ref", ""))[:512],
                status=status, error_info=_json(evidence),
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
                options_json=_json({"root_command": root_command, "max_depth": max_depth,
                                    "max_states": max_states, "navigation": "back-first"}),
            )
            db.add(run)
            db.commit()
            run_id, session_id = run.id, session.id

        counters = {
            "states": 0, "edges": 0, "clicked": 0, "blocked": 0, "failed": 0,
            "feature_verified": 0, "feature_no_response": 0, "feature_skipped": 0,
        }
        expanded_layouts: set[str] = set()
        verified_scenarios: set[str] = set()

        async def verify_feature(snapshot: dict, button: dict, phase: str) -> dict:
            """Exercise an enabled capability, not merely its menu callback."""
            corpus = "\n".join([
                str(snapshot.get("text", "")), str(button.get("text", "")),
            ])
            label = str(button.get("text", ""))
            if _NON_FEATURE_CONTROL.search(label):
                counters["feature_skipped"] += 1
                return {
                    "status": "NOT_A_FEATURE_CONTROL",
                    "reason": "date/region/page/status selector has no behaviour scenario",
                    "phase": phase,
                }

            # Fast deterministic rules cover known capabilities immediately.
            # The CPU model is reserved for genuinely unknown feature/help
            # pages instead of spending minutes analysing dates and selectors.
            scenario, unavailable_reason = plan_feature_scenario(corpus)
            intelligence = IntelligenceResult(
                status="RULE_ENGINE_MATCH" if scenario else "NOT_REQUESTED",
                feature_id=scenario.feature_id if scenario else "",
                feature_name=scenario.feature_id if scenario else "",
                purpose=scenario.description if scenario else "",
                risk="safe" if scenario else "unknown",
                confidence=1.0 if scenario else 0.0,
                input_kind="text" if scenario else "none",
                test_input=scenario.input_text if scenario else "",
                expected_observation=scenario.expected if scenario else "",
            )
            if scenario is None and _SEMANTIC_FEATURE_HINT.search(corpus):
                intelligence = await self.intelligence.analyze_feature(
                    corpus, button, {"phase": phase, "toggle_state": visible_toggle_state(
                        snapshot, int(button.get("row", 0)), int(button.get("column", 0)),
                    )},
                )
                # A grounded, high-confidence local model may cover a feature
                # absent from deterministic rules. Other media requirements
                # remain documented until a concrete fixture is available.
                if intelligence.status == "ANALYZED" and intelligence.input_kind == "text" and intelligence.test_input:
                    scenario = FeatureScenario(
                        intelligence.feature_id or "model_inferred_feature",
                        intelligence.test_input,
                        intelligence.expected_observation,
                        intelligence.purpose or "local model generated safe behavioural test",
                    )
            if scenario is None:
                counters["feature_skipped"] += 1
                reason = unavailable_reason or intelligence.skip_reason or intelligence.error
                if intelligence.input_kind not in {"", "none", "text"}:
                    reason = f"requires concrete {intelligence.input_kind} fixture; {reason}".strip("; ")
                return {
                    "status": "SKIPPED_NO_SAFE_SCENARIO",
                    "reason": reason,
                    "phase": phase,
                    "intelligence": intelligence.as_dict(),
                }
            page = (snapshot.get("text") or "").strip().splitlines()[:1]
            identity = "|".join([
                scenario.feature_id, page[0] if page else "",
                _normalized_label(str(button.get("text", ""))),
            ])
            if identity in verified_scenarios:
                return {
                    "status": "ALREADY_VERIFIED_IN_THIS_CRAWL",
                    "feature_id": scenario.feature_id,
                    "phase": phase,
                }
            verified_scenarios.add(identity)
            payload = {
                "kind": "menu_feature_behaviour_test",
                "menu_run_id": run_id,
                "menu_state_key": state_key(snapshot),
                "phase": phase,
                "feature_id": scenario.feature_id,
                "description": scenario.description,
                "test_input": scenario.input_text,
                "expected_observation": scenario.expected,
                "intelligence": intelligence.as_dict(),
                "activation_button": {
                    "row": button.get("row"), "column": button.get("column"),
                    "label": button.get("text", ""),
                },
            }
            try:
                logger.info(
                    "FEATURE_TEST start feature=%s phase=%s input=%r expected=%s",
                    scenario.feature_id, phase, scenario.input_text, scenario.expected,
                )
                result = await self.service.probe(
                    scenario.input_text,
                    safety_class="SAFE",
                    scenario=payload,
                    observe_seconds=float(self.settings.menu_feature_observe_seconds),
                    poll_interval=float(self.settings.catalogue_poll_interval),
                    fast_observation=True,
                )
                if result.status == "OBSERVED":
                    counters["feature_verified"] += 1
                else:
                    counters["feature_no_response"] += 1
                logger.info(
                    "FEATURE_TEST result feature=%s probe=%s status=%s response=%r",
                    scenario.feature_id, result.probe_id, result.status,
                    (result.response_text or "")[:300],
                )
                return {
                    **payload,
                    "status": result.status,
                    "probe_id": result.probe_id,
                    "response_text": result.response_text,
                    "error": result.error,
                    "snapshots": len(result.snapshots or []),
                }
            except Exception as exc:
                counters["feature_no_response"] += 1
                return {
                    **payload,
                    "status": "FEATURE_TEST_FAILED",
                    "error": f"{type(exc).__name__}: {exc}",
                }

        async def record_state(message, snapshot, depth, path):
            await self.service.enrich_media(message, snapshot, f"menu-run-{run_id}")
            node, created = self._store_state(run_id, snapshot, depth, path)
            if created:
                counters["states"] += 1
                with get_session() as db:
                    archive_message(db, session_id, "account", snapshot)
            return node

        async def explore(message, snapshot, path, depth):
            node = await record_state(message, snapshot, depth, path)
            current_layout = layout_key(snapshot)
            if current_layout in expanded_layouts or depth >= max_depth or counters["states"] >= max_states:
                return message, snapshot
            expanded_layouts.add(current_layout)
            original_buttons = list(snapshot.get("keyboard", {}).get("flat", []))
            current_message, current_snapshot = message, snapshot

            for original_button in original_buttons:
                if counters["states"] >= max_states:
                    break
                step = (int(original_button.get("row", 0)), int(original_button.get("column", 0)))
                # Toggle labels may change ✔️/✖️ while their coordinates stay
                # stable. Use the currently visible metadata for exact evidence.
                visible = current_snapshot.get("keyboard", {}).get("flat", [])
                button = next((b for b in visible if (
                    int(b.get("row", 0)), int(b.get("column", 0))
                ) == step), original_button)
                source_snapshot = current_snapshot
                source_node = await record_state(current_message, source_snapshot, depth, path)
                source_layout = layout_key(source_snapshot)
                counters["edges"] += 1
                may_click, policy = button_policy(button)
                if not may_click:
                    counters["blocked"] += 1
                    self._store_edge(
                        run_id, source_node.id, button, policy,
                        analysis=transition_analysis(source_snapshot, None, button),
                    )
                    continue
                try:
                    feature_verification = None
                    # If the exact toggle is already enabled, verify behaviour
                    # before this traversal click potentially turns it off.
                    if (
                        self.settings.menu_feature_tests_enabled
                        and visible_toggle_state(source_snapshot, *step) is True
                    ):
                        feature_verification = await verify_feature(
                            source_snapshot, button, "before_click_already_enabled",
                        )

                    child_message, child_snapshot = await self._click(
                        peer, current_message, source_snapshot, *step,
                    )
                    counters["clicked"] += 1
                    child = await record_state(child_message, child_snapshot, depth + 1, path + (step,))
                    analysis = transition_analysis(source_snapshot, child_snapshot, button)
                    same_layout = layout_key(child_snapshot) == source_layout
                    destination_toggle = visible_toggle_state(child_snapshot, *step)
                    # A same-layout mutation is normally a selector/toggle. If
                    # the resulting label is enabled (or Telegram exposes no
                    # reliable marker), send the deterministic feature input
                    # and capture its real response as a separate AuditProbe.
                    if (
                        self.settings.menu_feature_tests_enabled
                        and feature_verification is None
                        and same_layout
                        and destination_toggle is not False
                    ):
                        feature_verification = await verify_feature(
                            child_snapshot, button, "after_click_enabled_or_unmarked",
                        )
                    analysis["feature_verification"] = feature_verification or {
                        "status": "NOT_RUN",
                        "reason": (
                            "navigation callback, not an observed activation"
                            if not same_layout else
                            "resulting toggle is visibly disabled"
                        ),
                    }

                    if same_layout:
                        # Keep walking the same page after a selector/toggle.
                        # Reverting every toggle doubled callback traffic and
                        # provided no additional menu coverage.
                        current_message, current_snapshot = child_message, child_snapshot
                        restore = "continue_same_layout"
                    else:
                        child_message, child_snapshot = await explore(
                            child_message, child_snapshot, path + (step,), depth + 1,
                        )
                        current_message, current_snapshot, restore = await self._restore_parent(
                            peer, root_command, path, source_snapshot,
                            child_message, child_snapshot, step,
                        )
                    analysis["effect"]["restore_method"] = restore
                    self._store_edge(run_id, source_node.id, button, "CLICKED", child.id, analysis)
                except Exception as exc:
                    counters["failed"] += 1
                    self._store_edge(
                        run_id, source_node.id, button, "CLICK_FAILED",
                        analysis=transition_analysis(source_snapshot, None, button),
                        error=f"{type(exc).__name__}: {exc}",
                    )
                    current_message, current_snapshot = await self._replay(peer, root_command, path)
                if progress:
                    await progress(counters["states"], counters["edges"], button.get("text", ""))
                await asyncio.sleep(max(0.01, float(self.settings.menu_action_delay)))
            return current_message, current_snapshot

        try:
            root_message, root_snapshot = await self._start_root(peer, root_command)
            await explore(root_message, root_snapshot, (), 0)
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "COMPLETED"
                run.total_items = counters["edges"]
                run.completed_items = counters["edges"]
                run.succeeded_items = counters["clicked"]
                run.failed_items = counters["failed"]
                run.skipped_items = counters["blocked"]
                run.summary_json = _json({**counters, "back_restores": self.back_restores,
                                          "replay_fallbacks": self.replay_fallbacks})
                run.finished_at = datetime.utcnow()
                crud.close_session(db, session_id, f"menu crawl #{run_id}: {counters['states']} states")
                db.commit()
            return CrawlResult(run_id, **counters, back_restores=self.back_restores,
                               replay_fallbacks=self.replay_fallbacks)
        except BaseException as exc:
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "INTERRUPTED" if isinstance(exc, (KeyboardInterrupt, asyncio.CancelledError)) else "FAILED"
                run.error_info = f"{type(exc).__name__}: {exc}"
                run.summary_json = _json({**counters, "back_restores": self.back_restores,
                                          "replay_fallbacks": self.replay_fallbacks})
                run.finished_at = datetime.utcnow()
                crud.close_session(db, session_id, run.error_info)
                db.commit()
            raise
