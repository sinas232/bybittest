"""Live Arox observer: channel history ingestion and group command probing.

The account is assumed to already have the target selfbot attached by its
provider.  We never register command handlers on the account and never try to
re-create the selfbot here.  A probe is an outgoing message followed by a
bounded observation window which captures edits, replies, new messages,
entities, keyboards, media metadata and timing.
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
from typing import Awaitable, Callable, Iterable

from sqlalchemy import select

from app.analyzer.extraction import extract_message
from app.archive.response import archive_message
from app.config import get_settings
from app.database import crud
from app.database.base import (
    AuditProbe, AuditRun, AuditTarget, ChannelPublication, Commands,
)
from app.database.session import get_session
from app.discovery.extractor import extract_commands_from_text
from app.mtproto.client import TelegramAccountClient

logger = logging.getLogger(__name__)

AUTO_SAFE = {"SAFE"}
NEVER_BULK = {"DESTRUCTIVE", "SPAM", "UNSUPPORTED", "UNKNOWN"}
_INVITE_RE = re.compile(r"(?:https?://)?t\.me/(?:joinchat/|\+)([A-Za-z0-9_-]+)", re.I)
_VERSION_RE = re.compile(r"(?<!\d)(\d{1,3}(?:\.\d{1,3}){1,3})(?!\d)")
_URL_RE = re.compile(r"https?://[^\s<>]+", re.I)


@dataclass(slots=True)
class TargetInfo:
    peer_ref: str
    peer_id: int
    title: str


@dataclass(slots=True)
class ProbeResult:
    probe_id: int
    command_text: str
    status: str
    response_text: str = ""
    latency_ms: int | None = None
    snapshots: list[dict] | None = None
    error: str = ""


def _utcnow() -> datetime:
    return datetime.utcnow()


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def _fingerprint(snapshot: dict) -> str:
    """Stable identity for an observed state; excludes volatile timestamps."""
    stable = {
        "message_id": snapshot.get("message_id"),
        "text": snapshot.get("text", ""),
        "entities": snapshot.get("entities", []),
        "keyboard": snapshot.get("keyboard", {}),
        "media": snapshot.get("media"),
        "edited_at": snapshot.get("edited_at"),
        "reply_to_message_id": snapshot.get("reply_to_message_id"),
        "reactions": snapshot.get("reactions", []),
    }
    return hashlib.sha256(_json(stable).encode("utf-8")).hexdigest()


def command_text_for(cmd: Commands) -> str | None:
    """Return a directly runnable documented syntax, or None for placeholders.

    Bulk runs must not guess user ids, links, text or permissions.  Commands
    requiring arguments remain available as explicit one-off probes.
    """
    syntax = (cmd.original_syntax or cmd.command_key or "").strip()
    if not syntax:
        return None
    args = cmd.arguments_list
    if any(bool(a.get("required", True)) for a in args):
        return None
    if re.search(r"[<>{}\[\]]|\b(?:username|userid|chatid|link|text|متن|آیدی)\b", syntax, re.I):
        return None
    # alternatives and long prose are documentation, not a single command.
    if " / " in syntax or "\n" in syntax or len(syntax) > 180:
        return None
    return syntax


class AuditService:
    """Owns one restored MTProto connection for a finite audit operation."""

    def __init__(self, account_client: TelegramAccountClient | None = None):
        self.settings = get_settings()
        self.account = account_client
        self.client = getattr(account_client, "client", None)
        # Invite links are expensive to resolve and Telegram rate-limits
        # CheckChatInviteRequest aggressively. Cache entities for the lifetime
        # of a complete audit so hundreds of probes perform one lookup.
        self._peer_cache: dict[str, object] = {}

    async def connect(self) -> None:
        if self.account is None:
            if not self.settings.has_telegram_credentials:
                raise RuntimeError("TELEGRAM_API_ID / TELEGRAM_API_HASH / TELEGRAM_PHONE تنظیم نشده است")
            if not self.settings.session_secret:
                raise RuntimeError("SESSION_SECRET تنظیم نشده است")
            self.account = TelegramAccountClient(
                self.settings.telegram_api_id,
                self.settings.telegram_api_hash,
                self.settings.telegram_phone,
                self.settings.session_secret,
            )
            if not self.account.restore_from_db():
                raise RuntimeError("نشست حساب موجود نیست؛ ابتدا python -m app.cli connect را اجرا کنید")
        await self.account.connect()
        if not await self.account.is_authorized():
            raise RuntimeError("نشست حساب معتبر نیست؛ دوباره connect را اجرا کنید")
        self.client = self.account.client

    async def close(self) -> None:
        if self.account:
            await self.account.disconnect()

    async def enrich_media(self, message, snapshot: dict, namespace: str = "audit") -> dict:
        """Download the exact observed media file and attach its local path."""
        if not snapshot.get("media") or not self.client:
            return snapshot
        media = snapshot["media"]
        if media.get("stored_path"):
            return snapshot
        target_dir = self.settings.data_dir / "media" / namespace
        target_dir.mkdir(parents=True, exist_ok=True)
        message_id = int(snapshot.get("message_id") or 0)
        prefix = target_dir / f"message-{message_id}"
        try:
            downloaded = await self.client.download_media(message, file=str(prefix))
            if downloaded:
                path = str(downloaded)
                media["stored_path"] = path
                try:
                    media["size_bytes"] = __import__("pathlib").Path(path).stat().st_size
                except OSError:
                    pass
        except Exception as exc:
            media["download_error"] = f"{type(exc).__name__}: {exc}"
        return snapshot

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *_exc):
        await self.close()

    async def resolve_peer(self, peer_ref: str):
        """Resolve usernames, ids and private invite links without joining."""
        if not self.client:
            await self.connect()
        ref = (peer_ref or "").strip()
        if not ref:
            raise ValueError("لینک یا شناسه گروه خالی است")
        if ref in self._peer_cache:
            return self._peer_cache[ref]

        async def flood_safe(call):
            try:
                return await call()
            except Exception as exc:
                if type(exc).__name__ != "FloodWaitError":
                    raise
                seconds = int(getattr(exc, "seconds", 0) or 0)
                logger.warning("Telegram FloodWait: honoring %s seconds", seconds)
                await asyncio.sleep(seconds + 1)
                return await call()

        if re.fullmatch(r"-?\d+", ref):
            peer = await flood_safe(lambda: self.client.get_entity(int(ref)))
            self._peer_cache[ref] = peer
            return peer
        invite = _INVITE_RE.search(ref)
        if invite:
            from telethon.tl.functions.messages import CheckChatInviteRequest
            result = await flood_safe(
                lambda: self.client(CheckChatInviteRequest(invite.group(1)))
            )
            chat = getattr(result, "chat", None)
            if chat is None:
                raise RuntimeError("حساب هنوز عضو این گروه خصوصی نیست؛ ابتدا با Telegram وارد گروه شوید")
            self._peer_cache[ref] = chat
            return chat
        clean = ref
        if "t.me/" in clean:
            clean = clean.rstrip("/").rsplit("/", 1)[-1]
        peer = await flood_safe(lambda: self.client.get_entity(clean))
        self._peer_cache[ref] = peer
        return peer

    async def set_target(self, peer_ref: str, created_by: int | None = None) -> TargetInfo:
        """Save a writable group as the command laboratory.

        Documentation channels such as @AroxSelf are read-only sources and
        must be passed to ``channel-scan`` instead. Accepting one as the probe
        target used to produce a confusing ChatWriteForbiddenError for every
        command.
        """
        peer = await self.resolve_peer(peer_ref)
        peer_id = int(getattr(peer, "id"))
        title = str(getattr(peer, "title", "") or getattr(peer, "username", "") or peer_id)

        is_broadcast = bool(getattr(peer, "broadcast", False))
        is_megagroup = bool(getattr(peer, "megagroup", False))
        type_name = type(peer).__name__.lower()
        is_group = is_megagroup or "chat" in type_name
        if is_broadcast and not is_megagroup:
            raise ValueError(
                "این آدرس یک کانال فقط‌خواندنی است، نه گروه آزمایش. "
                "@AroxSelf را فقط با channel-scan بخوانید و برای target لینک گروهی را بدهید "
                "که حساب بتواند داخل آن پیام بفرستد."
            )
        if not is_group:
            raise ValueError("TARGET باید گروه یا سوپرگروه باشد؛ کانال و کاربر خصوصی پذیرفته نمی‌شود")

        # Validate effective send permission without writing a verification
        # message into the user's laboratory group.
        get_permissions = getattr(self.client, "get_permissions", None)
        if callable(get_permissions):
            try:
                permissions = await get_permissions(peer, "me")
                can_send = getattr(permissions, "send_messages", None)
                if can_send is False:
                    raise ValueError("حساب در این گروه اجازه ارسال پیام ندارد")
            except ValueError:
                raise
            except Exception as exc:
                logger.info("could not preflight target permissions: %s", exc)

        with get_session() as db:
            for row in db.execute(select(AuditTarget).where(AuditTarget.is_active.is_(True))).scalars():
                row.is_active = False
            row = AuditTarget(
                peer_ref=peer_ref.strip(), peer_id=peer_id, title=title,
                is_active=True, verified_at=_utcnow(), created_by=created_by,
            )
            db.add(row)
            db.commit()
        return TargetInfo(peer_ref.strip(), peer_id, title)

    @staticmethod
    def active_target(db=None) -> AuditTarget | None:
        own = db is None
        if own:
            db = get_session()
        try:
            return db.execute(
                select(AuditTarget).where(AuditTarget.is_active.is_(True)).order_by(AuditTarget.id.desc())
            ).scalars().first()
        finally:
            if own:
                db.close()

    async def scan_channel(
        self,
        channel_ref: str = "AroxSelf",
        start_year: int = 2016,
        end_year: int = 2026,
        requested_by: int | None = None,
        progress: Callable[[int], Awaitable[None]] | None = None,
    ) -> int:
        """Read every available channel post in the requested inclusive years."""
        if not self.client:
            await self.connect()
        if start_year > end_year:
            raise ValueError("start_year cannot be after end_year")
        channel = await self.resolve_peer(channel_ref)
        with get_session() as db:
            run = AuditRun(
                run_type="channel_scan", status="RUNNING", requested_by=requested_by,
                options_json=_json({"channel": channel_ref, "start_year": start_year, "end_year": end_year}),
                started_at=_utcnow(),
            )
            db.add(run)
            db.commit()
            run_id = run.id

        seen = stored = commands_found = 0
        try:
            async for message in self.client.iter_messages(channel, reverse=True):
                date = getattr(message, "date", None)
                if date is None:
                    continue
                year = date.year
                if year < start_year:
                    continue
                if year > end_year:
                    break
                seen += 1
                text = getattr(message, "message", "") or ""
                post_id = str(getattr(message, "id", ""))
                media = extract_message(message).get("media")
                category = (media or {}).get("type", "text")
                version = (_VERSION_RE.search(text).group(1) if _VERSION_RE.search(text) else "")
                source_url = f"https://t.me/{channel_ref.lstrip('@')}/{post_id}"
                with get_session() as db:
                    pub = db.execute(
                        select(ChannelPublication).where(ChannelPublication.post_id == post_id)
                    ).scalar_one_or_none()
                    values = dict(
                        channel=channel_ref.lstrip("@"), published_at=date.isoformat(),
                        published_date_iso=date.date().isoformat(), category=category,
                        text=text, version=version, is_update=bool(version),
                        links_json=_json(_URL_RE.findall(text)), source_url=source_url,
                        verified=True, notes="live MTProto channel scan",
                    )
                    if pub:
                        for key, value in values.items():
                            setattr(pub, key, value)
                    else:
                        pub = ChannelPublication(post_id=post_id, **values)
                        db.add(pub)
                    bot = crud.get_or_create_bot(db, self.settings.target_bot_username, "AroxSelf")
                    for record in extract_commands_from_text(text, post_id):
                        crud.upsert_command(
                            db, bot.id, record.key(), name=record.name,
                            original_syntax=record.syntax or record.name,
                            persian_description=record.persian_description,
                            category=record.category, evidence="live-channel-scan",
                            source_post_id=post_id, test_status="DOCUMENTED",
                        )
                        commands_found += 1
                    db.commit()
                stored += 1
                if progress and seen % 50 == 0:
                    await progress(seen)

            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "COMPLETED"
                run.total_items = seen
                run.completed_items = seen
                run.succeeded_items = stored
                run.summary_json = _json({"posts_seen": seen, "posts_stored": stored, "command_mentions": commands_found})
                run.finished_at = _utcnow()
                db.commit()
            return run_id
        except Exception as exc:
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "FAILED"
                run.error_info = f"{type(exc).__name__}: {exc}"
                run.finished_at = _utcnow()
                db.commit()
            raise

    async def probe(self, command_text: str, *, run_id: int | None = None,
                    command_id: int | None = None, safety_class: str = "UNKNOWN",
                    requested_by: int | None = None, observe_seconds: float | None = None,
                    reply_to_message=None, scenario: dict | None = None,
                    poll_interval: float | None = None,
                    fast_observation: bool = False) -> ProbeResult:
        """Send exactly one command and record all observable output."""
        if not self.client:
            await self.connect()
        target = self.active_target()
        if not target:
            raise RuntimeError("گروه آزمایش تعیین نشده؛ /target <link-or-id> را اجرا کنید")
        peer = await self.resolve_peer(target.peer_ref)
        observe = float(observe_seconds or self.settings.audit_observe_seconds)
        observe = max(0.1, min(observe, 120.0))
        poll = max(0.05, float(poll_interval or self.settings.audit_poll_interval))

        with get_session() as db:
            if run_id is None:
                run = AuditRun(
                    run_type="probe", status="RUNNING", target_id=target.id,
                    requested_by=requested_by, total_items=1, started_at=_utcnow(),
                    options_json=_json({"observe_seconds": observe}),
                )
                db.add(run)
                db.commit()
                run_id = run.id
            probe = AuditProbe(
                run_id=run_id, command_id=command_id, command_text=command_text,
                safety_class=safety_class.upper(), status="RUNNING", started_at=_utcnow(),
            )
            db.add(probe)
            db.commit()
            probe_id = probe.id

        started = time.monotonic()
        snapshots: list[dict] = []
        fingerprints: set[str] = set()
        session_id: int | None = None
        try:
            with get_session() as db:
                account = crud.get_account(db)
                session = crud.create_session(db, account.id if account else None)
                session_id = session.id
                crud.add_event(db, session.id, "PROBE_SENT", {
                    "probe_id": probe_id, "command": command_text,
                    "safety_class": safety_class,
                    "reply_to_message_id": getattr(reply_to_message, "id", None),
                    "scenario": scenario or {},
                })

            send_kwargs = {}
            if reply_to_message is not None:
                send_kwargs["reply_to"] = int(reply_to_message.id)
            sent = await self.client.send_message(peer, command_text, **send_kwargs)
            sent_id = int(sent.id)
            deadline = time.monotonic() + observe
            response_seen = False
            poll_count = 0
            while time.monotonic() < deadline:
                poll_count += 1
                current = await self.client.get_messages(peer, ids=sent_id)
                candidates = [current] if current else []
                # Most selfbots edit the outgoing command. Check extra messages
                # periodically instead of doubling RPC traffic every 100 ms.
                if poll_count % 3 == 0:
                    recent = await self.client.get_messages(peer, limit=20, min_id=max(0, sent_id - 1))
                    candidates.extend(list(recent or []))
                for message in candidates:
                    if not message:
                        continue
                    snap = extract_message(message)
                    # Capture the probe message itself (including edits), direct
                    # replies, and messages created after the probe.
                    mid = int(snap.get("message_id") or 0)
                    reply_id = int(snap.get("reply_to_message_id") or 0)
                    if mid != sent_id and mid < sent_id and reply_id != sent_id:
                        continue
                    fp = _fingerprint(snap)
                    if fp in fingerprints:
                        continue
                    fingerprints.add(fp)
                    snap["observed_at"] = datetime.now(timezone.utc).isoformat()
                    await self.enrich_media(message, snap, f"probe-{probe_id}")
                    snapshots.append(snap)
                    visibly_changed = (
                        mid != sent_id
                        or snap.get("text", "") != command_text
                        or bool((snap.get("keyboard") or {}).get("buttons_total"))
                        or bool(snap.get("media"))
                        or bool(snap.get("edited_at"))
                    )
                    if visibly_changed and fast_observation and not response_seen:
                        response_seen = True
                        # Keep a short settling window for a follow-up edit or
                        # media message, then move to the next catalogue item.
                        deadline = min(deadline, time.monotonic() + 0.35)
                    with get_session() as db:
                        archive_message(db, session_id, "account", snap)
                await asyncio.sleep(poll)

            sent_states = [s for s in snapshots if int(s.get("message_id") or 0) == sent_id]
            baseline_fp = _fingerprint(sent_states[0]) if sent_states else ""
            changed = [
                s for s in snapshots
                if int(s.get("message_id") or 0) != sent_id
                or s.get("text", "") != command_text
                or (baseline_fp and _fingerprint(s) != baseline_fp)
            ]
            response = "\n\n".join(s.get("text", "") for s in changed if s.get("text"))
            status = "OBSERVED" if changed else "NO_RESPONSE"
            latency = int((time.monotonic() - started) * 1000)
            with get_session() as db:
                row = db.get(AuditProbe, probe_id)
                row.status = status
                row.sent_message_id = sent_id
                row.latency_ms = latency
                row.response_text = response
                evidence_snapshots = ([{
                    "observation_type": "probe_scenario",
                    "scenario": scenario or {},
                    "reply_to_message_id": getattr(reply_to_message, "id", None),
                }] if scenario or reply_to_message is not None else []) + snapshots
                row.snapshots_json = _json(evidence_snapshots)
                row.finished_at = _utcnow()
                if command_id:
                    cmd = db.get(Commands, command_id)
                    if cmd:
                        cmd.test_status = "TESTED_OK" if changed else "TESTED_NO_RESPONSE"
                        cmd.actual_response = response
                        cmd.actual_behavior = f"{len(snapshots)} observable state(s)"
                        cmd.last_tested_at = _utcnow()
                run = db.get(AuditRun, run_id)
                if run and run.total_items <= 1:
                    run.status = "COMPLETED"
                    run.completed_items = 1
                    run.succeeded_items = 1 if changed else 0
                    run.failed_items = 0 if changed else 1
                    run.finished_at = _utcnow()
                crud.close_session(db, session_id, f"probe #{probe_id}: {status}")
                db.commit()
            return ProbeResult(probe_id, command_text, status, response, latency, snapshots)
        except Exception as exc:
            if type(exc).__name__ in {"ChatWriteForbiddenError", "ChatAdminRequiredError"}:
                error = (
                    f"{type(exc).__name__}: گروه هدف قابل نوشتن نیست. "
                    "@AroxSelf کانال مستندات است و نباید target باشد؛ "
                    "با دستور target لینک گروه آزمایشی واقعی را ثبت کنید."
                )
            else:
                error = f"{type(exc).__name__}: {exc}"
            with get_session() as db:
                row = db.get(AuditProbe, probe_id)
                if row:
                    row.status = "FAILED"
                    row.error_info = error
                    row.finished_at = _utcnow()
                run = db.get(AuditRun, run_id)
                if run and run.total_items <= 1:
                    run.status = "FAILED"
                    run.failed_items = 1
                    run.error_info = error
                    run.finished_at = _utcnow()
                if session_id:
                    crud.close_session(db, session_id, error)
                db.commit()
            return ProbeResult(probe_id, command_text, "FAILED", error=error, snapshots=snapshots)

    async def crawl_menus(self, root_command: str = "پنل", *, max_depth: int = 8,
                          max_states: int = 250, requested_by: int | None = None,
                          progress=None):
        """Recursively click and document every safe callback menu branch."""
        if not self.client:
            await self.connect()
        from app.audit.menu_crawler import MenuCrawler
        crawler = MenuCrawler(self)
        return await crawler.crawl(
            root_command, max_depth=max_depth, max_states=max_states,
            requested_by=requested_by, progress=progress,
        )

    async def run_catalogue(self, *, approve_state_changing: bool = False,
                            include_unknown: bool = False,
                            requested_by: int | None = None,
                            progress: Callable[[int, int, ProbeResult], Awaitable[None]] | None = None) -> int:
        """Account-driven, per-command audit with an explicit result for every row.

        SAFE commands run by default. REQUIRES_APPROVAL and UNKNOWN run only
        with the corresponding explicit CLI switches. Destructive/spam and
        syntaxes needing real arguments are retained as policy/argument skips,
        so the final report still accounts for the whole catalogue.
        """
        from app.audit.scenarios import FixtureManager, automatic_policy_block, plan_command

        with get_session() as db:
            commands = list(db.execute(select(Commands).order_by(Commands.id)).scalars())
            target = self.active_target(db)
            if not target:
                raise RuntimeError("گروه آزمایش تعیین نشده است")

        # Resolve the private invite exactly once. Reusing this entity prevents
        # CheckChatInviteRequest FloodWait during hundreds of probes.
        peer = await self.resolve_peer(target.peer_ref)
        fixtures = FixtureManager(self, peer, f"catalogue-{int(time.time())}")
        entries = []
        seen_scenarios: set[tuple[str, str]] = set()
        for cmd in commands:
            safety = (cmd.safety_class or "UNKNOWN").upper()
            policy_reason = automatic_policy_block(cmd)
            if safety in {"DESTRUCTIVE", "SPAM", "UNSUPPORTED"}:
                policy_reason = f"BLOCKED_{safety}"
            elif not policy_reason and safety == "REQUIRES_APPROVAL" and not approve_state_changing:
                policy_reason = "REQUIRES_EXPLICIT_APPROVAL"
            elif not policy_reason and safety == "UNKNOWN" and not include_unknown:
                policy_reason = "UNKNOWN_NOT_APPROVED"
            scenarios = plan_command(cmd) if not policy_reason else []
            if policy_reason:
                entries.append((cmd, None, policy_reason))
            elif not scenarios:
                entries.append((cmd, None, "NEEDS_REAL_ARGUMENT_OR_FIXTURE"))
            else:
                for scenario in scenarios:
                    identity = (scenario.command_text.casefold(), scenario.reply_kind)
                    if identity in seen_scenarios:
                        entries.append((cmd, scenario, "DUPLICATE_SCENARIO"))
                    else:
                        seen_scenarios.add(identity)
                        entries.append((cmd, scenario, ""))

        with get_session() as db:
            run = AuditRun(
                run_type="catalogue_audit", status="RUNNING", target_id=target.id,
                requested_by=requested_by, total_items=len(entries), started_at=_utcnow(),
                options_json=_json({
                    "approve_state_changing": approve_state_changing,
                    "include_unknown": include_unknown,
                    "context_aware": True,
                }),
            )
            db.add(run)
            db.commit()
            run_id = run.id

        observed = failed = skipped = 0
        try:
            for index, (cmd, scenario, reason) in enumerate(entries, 1):
                safety = (cmd.safety_class or "UNKNOWN").upper()
                reply_message = None
                if not reason and scenario.reply_kind:
                    reply_message = await fixtures.get(scenario.reply_kind)
                    if reply_message is None:
                        reason = f"MISSING_{scenario.reply_kind.upper()}_FIXTURE"

                command_text = scenario.command_text if scenario else (cmd.original_syntax or cmd.command_key)
                scenario_payload = ({
                    "description": scenario.description,
                    "reply_kind": scenario.reply_kind,
                    "command_text": scenario.command_text,
                } if scenario else {})
                if reason:
                    skipped += 1
                    with get_session() as db:
                        row = AuditProbe(
                            run_id=run_id, command_id=cmd.id,
                            command_text=command_text,
                            safety_class=safety, status=reason,
                            error_info="Not sent: scenario/policy requirement",
                            started_at=_utcnow(), finished_at=_utcnow(),
                            snapshots_json=_json([{
                                "observation_type": "probe_scenario",
                                "scenario": scenario_payload,
                                "skip_reason": reason,
                            }]),
                        )
                        db.add(row)
                        cmd.test_status = reason
                        db.commit()
                    result = ProbeResult(0, command_text, reason)
                else:
                    result = await self.probe(
                        command_text, run_id=run_id, command_id=cmd.id,
                        safety_class=safety, requested_by=requested_by,
                        reply_to_message=reply_message, scenario=scenario_payload,
                        observe_seconds=self.settings.catalogue_observe_seconds,
                        poll_interval=self.settings.catalogue_poll_interval,
                        fast_observation=True,
                    )
                    if result.status == "OBSERVED":
                        observed += 1
                    else:
                        failed += 1

                with get_session() as db:
                    run = db.get(AuditRun, run_id)
                    run.completed_items = index
                    run.succeeded_items = observed
                    run.failed_items = failed
                    run.skipped_items = skipped
                    db.commit()
                if progress:
                    await progress(index, len(entries), result)
                if not reason:
                    await asyncio.sleep(self.settings.catalogue_command_delay)

            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "COMPLETED"
                run.summary_json = _json({
                    "catalogue_rows": len(commands), "scenarios": len(entries),
                    "observed": observed, "no_response_or_failed": failed,
                    "skipped_with_reason": skipped,
                })
                run.finished_at = _utcnow()
                db.commit()
            return run_id
        except Exception as exc:
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "FAILED"
                run.error_info = f"{type(exc).__name__}: {exc}"
                run.finished_at = _utcnow()
                db.commit()
            raise

    async def run_safe_catalogue(self, *, requested_by: int | None = None,
                                 progress: Callable[[int, int, ProbeResult], Awaitable[None]] | None = None) -> int:
        """Probe only argument-free SAFE commands, sequentially and rate-limited."""
        with get_session() as db:
            commands = list(db.execute(select(Commands).order_by(Commands.id)).scalars())
            runnable: list[tuple[Commands, str]] = []
            skipped = 0
            for cmd in commands:
                safety = (cmd.safety_class or "UNKNOWN").upper()
                text = command_text_for(cmd)
                if safety in AUTO_SAFE and text:
                    runnable.append((cmd, text))
                else:
                    skipped += 1
            target = self.active_target(db)
            if not target:
                raise RuntimeError("گروه آزمایش تعیین نشده است")
            run = AuditRun(
                run_type="probe", status="RUNNING", target_id=target.id,
                requested_by=requested_by, total_items=len(runnable), skipped_items=skipped,
                started_at=_utcnow(), options_json=_json({"mode": "safe_catalogue"}),
            )
            db.add(run)
            db.commit()
            run_id = run.id

        ok = failed = 0
        try:
            for index, (cmd, text) in enumerate(runnable, 1):
                result = await self.probe(
                    text, run_id=run_id, command_id=cmd.id,
                    safety_class=cmd.safety_class, requested_by=requested_by,
                )
                if result.status == "OBSERVED":
                    ok += 1
                else:
                    failed += 1
                with get_session() as db:
                    run = db.get(AuditRun, run_id)
                    run.completed_items = index
                    run.succeeded_items = ok
                    run.failed_items = failed
                    db.commit()
                if progress:
                    await progress(index, len(runnable), result)
                await asyncio.sleep(self.settings.audit_command_delay)
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "COMPLETED"
                run.summary_json = _json({"observed": ok, "no_response_or_failed": failed, "skipped": skipped})
                run.finished_at = _utcnow()
                db.commit()
            return run_id
        except Exception as exc:
            with get_session() as db:
                run = db.get(AuditRun, run_id)
                run.status = "FAILED"
                run.error_info = f"{type(exc).__name__}: {exc}"
                run.finished_at = _utcnow()
                db.commit()
            raise
