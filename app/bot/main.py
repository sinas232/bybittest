"""Management bot — Telegram Bot API (aiogram 3).

Persian-first admin UI. Everything external is gated by admin auth and
rate limits. The connected Telegram account is NEVER exposed via this bot,
and secrets never appear in it.
"""
from __future__ import annotations

import asyncio
import html
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.dispatcher.middlewares.base import BaseMiddleware
from aiogram.types import Update
from sqlalchemy import select

from app.config import get_settings
from app.core.pagination import paginate
from app.database import crud
from app.database.base import (
    ConnectedBots, Commands, Menus, Messages, MediaFiles, SystemLogs, DatabaseVersion,
    InteractionSessions, ChannelPublication, HistoricalVersion, PublicationCommand, SourceReference,
    AuditTarget, AuditRun, AuditProbe,
)
from app.database.session import get_session, init_db
from app.security.auth import is_authorized, record_seen
from app.security.rate_limit import RateLimiter
from app.bot.keyboards import main_menu_keyboard, pagination_keyboard, export_keyboard
from app.bot.texts import (APP_NAME, SECTIONS, SECTION_TITLES, BUTTONS, S,
                          CONNECTION_STATUS_LABELS, UNAUTHORIZED, RATE_LIMITED,
                          MAIN_MENU_TITLE)
from app.menus.builder import build_tree_from_records, menu_tree_to_text
from app.exports.exporter import export_zip, export_json, export_csv, export_html

logger = logging.getLogger(__name__)

PER_PAGE = 8
APPROVAL_SET: set[tuple[int, int]] = set()  # (admin user id, command id), one-shot
BACKGROUND_AUDITS: set[asyncio.Task] = set()


def _track_task(task: asyncio.Task) -> None:
    """Keep background audits alive and surface failures in the application log."""
    BACKGROUND_AUDITS.add(task)

    def done(completed: asyncio.Task):
        BACKGROUND_AUDITS.discard(completed)
        try:
            completed.result()
        except asyncio.CancelledError:
            pass
        except Exception:
            logger.exception("background audit failed")

    task.add_done_callback(done)


class BotState:
    def __init__(self):
        self.last_section = ""
        self.pending_admin_action = ""


_state = BotState()


def _status_label(status: str) -> str:
    return CONNECTION_STATUS_LABELS.get(status, status)


def _back_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text=BUTTONS["back"], callback_data="back"),
           InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu"))
    return kb.as_markup()


def _page_keyboard(section: str, page: int, total: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    row = []
    if page > 1:
        row.append(InlineKeyboardButton(text="⬅️ قبلی", callback_data=f"section:{section}:{page-1}"))
    row.append(InlineKeyboardButton(text=f"📄 {page}/{total}", callback_data="noop"))
    if page < total:
        row.append(InlineKeyboardButton(text="بعدی ➡️", callback_data=f"section:{section}:{page+1}"))
    for b in row:
        kb.add(b)
    kb.adjust(len(row))
    kb.row(InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu"))
    return kb.as_markup()


def _command_list_lines(commands, maxlen=110):
    lines = []
    for c in commands:
        lines.append(
            f"• <b>{html.escape(c.name)}</b> <code>{html.escape(c.original_syntax)}</code>\n"
            f"   <i>{html.escape((c.persian_description or '')[:maxlen])}</i>"
        )
    return "\n".join(lines)


def _section_text(section: str, db, page: int = 1):
    """Return (text, keyboard) for a section."""
    from app.monitoring import monitor

    if section == "account_connection":
        account = crud.get_account(db)
        status = account.status if account else "not_connected"
        text = S["account_connection"].format(
            status=_status_label(status),
            phone=(account.phone_masked if account else "—"),
        )
        return text, _back_keyboard()
    if section == "account_status":
        snap = monitor.status_snapshot(db)
        a = snap["account"]
        sessions = db.execute(select(InteractionSessions)).scalars().all()
        text = S["account_status"].format(
            status=_status_label(a["status"]),
            two_step="✅" if a["two_step_enabled"] else "❌",
            last_seen=a["last_seen_at"] or "—",
            sessions=len(sessions),
            account=f"<b>نام:</b> {html.escape(a['name'] or '—')}",
        )
        return text, _back_keyboard()
    if section == "bot_info":
        bot = db.execute(select(ConnectedBots).limit(1)).scalars().first()
        commands = list(db.execute(select(Commands)).scalars().all())
        categories = sorted({c.category for c in commands})
        text = S["bot_info"].format(
            username=bot.bot_username if bot else "—",
            title=bot.title if bot else "—",
            commands=len(commands),
            categories=", ".join(categories) if categories else "—",
        )
        return text, _back_keyboard()
    if section == "command_explorer":
        commands = list(db.execute(select(Commands).order_by(Commands.id)).scalars().all())
        pg = paginate(commands, page, PER_PAGE)
        text = S["command_explorer"].format(
            page=pg.page, total_pages=pg.total_pages,
            list=_command_list_lines(pg.items) or "—",
        )
        return text, _page_keyboard(section, pg.page, pg.total_pages)
    if section == "command_testing":
        commands = list(db.execute(select(Commands).order_by(Commands.id)).scalars().all())
        per_page = max(1, PER_PAGE // 2)
        pg = paginate(commands, page, per_page)
        text = S["command_testing"].format(
            page=pg.page, total_pages=pg.total_pages,
            list=_command_list_lines(pg.items) or "—",
        )
        kb = InlineKeyboardBuilder()
        for c in pg.items:
            kb.row(InlineKeyboardButton(text=f"▶ {c.name}", callback_data=f"test:{c.id}"))
        kb.row(InlineKeyboardButton(text="⬅️ قبلی" if pg.page > 1 else "▪️",
                                    callback_data=f"section:command_testing:{max(1, pg.page-1)}"),
               InlineKeyboardButton(text=f"📄 {pg.page}/{pg.total_pages}", callback_data="noop"),
               InlineKeyboardButton(text="بعدی ➡️" if pg.page < pg.total_pages else "▪️",
                                    callback_data=f"section:command_testing:{min(pg.total_pages, pg.page+1)}"))
        kb.row(InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu"))
        return text, kb.as_markup()
    if section == "menu_explorer":
        menus = list(db.execute(select(Menus).order_by(Menus.level, Menus.order_index)).scalars().all())
        records = [{"id": m.id, "name": m.name, "parent_id": m.parent_id,
                    "level": m.level, "order_index": m.order_index, "buttons": []} for m in menus]
        tree = build_tree_from_records(records)
        tree_text = menu_tree_to_text(tree) if records else "— (هنوز منو‌ای کشف نشده است)"
        text = S["menu_explorer"].format(tree=tree_text)
        return text, _back_keyboard()
    if section == "response_archive":
        msgs = list(db.execute(select(Messages).order_by(Messages.created_at.desc())).scalars().all())
        pg = paginate(msgs, page, PER_PAGE)
        lines = "\n".join(f"• [{m.source}] {html.escape((m.text or '')[:120])}" for m in pg.items)
        text = S["response_archive"].format(page=pg.page, total_pages=pg.total_pages,
                                          list=lines or "—")
        return text, _page_keyboard(section, pg.page, pg.total_pages)
    if section == "media_archive":
        medias = list(db.execute(select(MediaFiles).order_by(MediaFiles.created_at.desc())).scalars().all())
        pg = paginate(medias, page, PER_PAGE)
        lines = "\n".join(f"• {html.escape(m.media_type)} — {html.escape(m.dimensions or '—')} ({m.size_bytes} B)" for m in pg.items)
        text = S["media_archive"].format(page=pg.page, total_pages=pg.total_pages,
                                       list=lines or "—")
        return text, _page_keyboard(section, pg.page, pg.total_pages)
    if section == "analysis_reports":
        stats = crud.stats(db)
        status_counts: dict[str, int] = {}
        for c in list(db.execute(select(Commands)).scalars().all()):
            status_counts[c.test_status] = status_counts.get(c.test_status, 0) + 1
        breakdown = "\n".join(f"<b>{k}</b>: {v}" for k, v in status_counts.items()) or "—"
        stats_text = "\n".join(f"<b>{k}</b>: {v}" for k, v in stats.items())
        text = S["analysis_reports"].format(stats=stats_text, status_breakdown=breakdown)
        return text, _back_keyboard()
    if section == "live_monitor":
        snap = monitor.status_snapshot(db)
        a = snap["account"]
        session_info = snap["session"]
        text = S["live_monitor"].format(
            account=_status_label(a["status"]),
            session=f"#{session_info['id']} — {session_info['status']}" if session_info else "—",
            event=(snap["last_event"]["event_type"] if snap["last_event"] else "—"),
            sessions=snap["recorded_sessions"],
        )
        return text, _back_keyboard()
    if section == "database_mgmt":
        stats = crud.stats(db)
        stats_text = "\n".join(f"<b>{k}</b>: {v}" for k, v in stats.items())
        version = db.execute(select(DatabaseVersion.schema_version).limit(1)).scalars().first()
        text = S["database_mgmt"].format(
            database_type="SQLite (dev) / PostgreSQL (production)",
            stats=stats_text,
            version=version or "1",
        )
        return text, _back_keyboard()
    if section == "export_center":
        exports = crud.list_exports(db, limit=10)
        rows = "\n".join(f"• <b>{e.format.upper()}</b> — {html.escape(e.file_path[:90])}" for e in exports) or "—"
        text = S["export_center"].format(exports=rows)
        kb = InlineKeyboardBuilder()
        for b in export_keyboard():
            kb.add(b)
        kb.adjust(2, 2)
        kb.row(InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu"))
        return text, kb.as_markup()
    if section == "system_settings":
        settings = get_settings()
        text = S["system_settings"].format(
            log_level=settings.log_level,
            rate=f"{settings.rate_limit_commands}/دقیقه",
            data_dir=str(settings.data_dir),
            target_bot=settings.target_bot_username,
            target_channel=settings.target_channel_username,
        )
        return text, _back_keyboard()
    if section == "security":
        admins = crud.list_administrators(db)
        ids = "\n".join(f"<code>{a.telegram_id}</code> — {html.escape(a.label or a.role)}" for a in admins) or "—"
        text = S["security"].format(admins=ids, count=len(admins))
        kb = InlineKeyboardBuilder()
        kb.row(InlineKeyboardButton(text="➕ افزودن ادمین", callback_data="admin:add"),
               InlineKeyboardButton(text="➖ حذف ادمین", callback_data="admin:remove"))
        kb.row(InlineKeyboardButton(text=BUTTONS["main"], callback_data="menu"))
        return text, kb.as_markup()
    if section == "logs":
        logs = crud.list_logs(db, limit=20)
        rows = "\n".join(f"• <b>{e.level}</b> <i>{e.source}</i> — {html.escape(e.message[:120])}" for e in logs) or "—"
        text = S["logs"].format(logs=rows)
        return text, _back_keyboard()
    if section == "history":
        pubs = list(db.execute(
            select(ChannelPublication).order_by(ChannelPublication.published_date_iso)
        ).scalars().all())
        versions = list(db.execute(
            select(HistoricalVersion).order_by(HistoricalVersion.first_seen_date)
        ).scalars().all())
        cmd_links = list(db.execute(select(PublicationCommand)).scalars().all())
        sources = list(db.execute(select(SourceReference)).scalars().all())
        timeline = "\n".join(
            f"• #{p.post_id} <i>{html.escape(p.published_date_iso)}</i> — {html.escape((p.text or '')[:90])}"
            for p in pubs[-12:]
        ) or "—"
        text = S["history"].format(
            publications=len(pubs),
            versions=len(versions),
            commands=len(cmd_links),
            sources=len(sources),
            latest_post=(pubs[-1].post_id if pubs else "—"),
            timeline=timeline,
        )
        return text, _back_keyboard()
    if section == "version_history":
        versions = list(db.execute(
            select(HistoricalVersion).order_by(HistoricalVersion.first_seen_date)
        ).scalars().all())
        rows = "\n".join(
            f"• <b>v{html.escape(v.version)}</b> <i>{html.escape(v.first_seen_date)}</i> — {html.escape((v.summary or '')[:100])}"
            for v in versions
        ) or "—"
        text = S["version_history"].format(versions=rows)
        return text, _back_keyboard()
    if section == "help":
        return S["help"], _back_keyboard()
    return "Section not found", _back_keyboard()


def _main_menu_text():
    return MAIN_MENU_TITLE


# ----------------------------------------------------------------------
# Bot app creation
# ----------------------------------------------------------------------

class AdminGateMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        uid = await _event_user_id(event, data)
        if uid is None:
            return await handler(event, data)
        with get_session() as db:
            allowed = is_authorized(uid, db)
            if allowed:
                record_seen(uid, db)
        if not allowed:
            await _deny(event)
            return None
        return await handler(event, data)


class RateLimitMiddleware(BaseMiddleware):
    def __init__(self, limiter: RateLimiter):
        self.limiter = limiter

    async def __call__(self, handler, event, data):
        uid = await _event_user_id(event, data)
        if uid is None:
            return await handler(event, data)
        if not self.limiter.allow(str(uid)):
            await _deny(event, RATE_LIMITED)
            return None
        return await handler(event, data)


async def _event_user_id(event, data) -> int | None:
    """Extract the user id from an Update (or any handler-context event)."""
    if isinstance(event, Update):
        if event.message:
            return event.message.from_user.id if event.message.from_user else None
        if event.edited_message:
            return event.edited_message.from_user.id if event.edited_message.from_user else None
        if event.callback_query:
            return event.callback_query.from_user.id if event.callback_query.from_user else None
        if event.my_chat_member:
            return event.my_chat_member.from_user.id if event.my_chat_member.from_user else None
        return None
    user = data.get("event_from_user")
    if user is not None:
        return user.id
    if hasattr(event, "from_user") and event.from_user:
        return event.from_user.id
    return None


async def _deny(event, message_text: str = UNAUTHORIZED):
    """Answer an unauthorized event with the refusal message (best effort)."""
    try:
        if isinstance(event, Update):
            if event.message:
                await event.message.answer(message_text)
            elif event.callback_query:
                await event.callback_query.answer(message_text, show_alert=True)
        elif isinstance(event, CallbackQuery):
            await event.answer(message_text, show_alert=True)
        elif isinstance(event, Message):
            await event.answer(message_text)
    except Exception:
        pass


def create_dispatcher(rate_limiter: RateLimiter | None = None):
    settings = get_settings()
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN is not set. Please configure .env")

    bot = Bot(settings.bot_token)
    dp = Dispatcher()
    dp.update.outer_middleware.register(AdminGateMiddleware())
    limiter = rate_limiter or RateLimiter(
        max_events=settings.rate_limit_contacts, window_seconds=60)
    dp.update.outer_middleware.register(RateLimitMiddleware(limiter))

    @dp.message(CommandStart())
    async def cmd_start(message: Message):
        await message.answer(_main_menu_text(), reply_markup=main_menu_keyboard())

    @dp.message(F.text == "/help")
    async def cmd_help(message: Message):
        await message.answer(S["help"], reply_markup=_back_keyboard(), parse_mode="HTML")

    @dp.message(F.text == "/stats")
    async def cmd_stats(message: Message):
        with get_session() as db:
            stats = crud.stats(db)
        lines = "\n".join(f"<b>{k}</b>: {v}" for k, v in stats.items())
        await message.answer(f"📈 <b>آمار</b>\n\n{lines}", parse_mode="HTML")

    @dp.message(F.text == "/status")
    async def cmd_status(message: Message):
        with get_session() as db:
            account = crud.get_account(db)
            status = account.status if account else "not_connected"
        await message.answer(f"📊 وضعیت حساب: <b>{_status_label(status)}</b>", parse_mode="HTML")

    @dp.message(F.text == "/export")
    async def cmd_export(message: Message):
        await message.answer("📤 برای تولید خروجی کامل، از منو «مرکز خروجی» استفاده کنید.")

    @dp.message(F.text == "/seed")
    async def cmd_seed(message: Message):
        from app.discovery.collector import seed_database
        report = seed_database()
        await message.answer(
            f"✅ کاتالوگ پر شد.\n\nکشف‌شدنی: {report.commands_found}\nذخیره‌شده: {report.commands_stored}\n\n"
            "<i>همه دستورات DOCUMENTED هستند — تست واقعی انجام نشده است.</i>",
            parse_mode="HTML",
        )

    @dp.message(F.text == "/monitor")
    async def cmd_monitor(message: Message):
        with get_session() as db:
            from app.monitoring import monitor
            snap = monitor.status_snapshot(db)
        await message.answer(
            f"👁 اتصال: {_status_label(snap['account']['status'])}\nنشست‌ها: {snap['recorded_sessions']}",
            parse_mode="HTML",
        )

    @dp.message(F.text == "/admins")
    async def cmd_admins(message: Message):
        with get_session() as db:
            admins = crud.list_administrators(db)
        ids = "\n".join(f"<code>{a.telegram_id}</code> — {a.role}" for a in admins) or "—"
        await message.answer(f"🛡 مدیران ({len(admins)})\n\n{ids}", parse_mode="HTML")

    # ------------------------------------------------------------------
    # Live observer.  It controls the connected account; it does NOT run a
    # second/self-made selfbot.  The existing Arox service reacts in the lab
    # group and this controller records the result.
    # ------------------------------------------------------------------

    @dp.message(F.text.startswith("/target ") | (F.text == "/target"))
    async def cmd_target(message: Message):
        text = (message.text or "").strip()
        if text == "/target":
            await message.answer("فرمت: <code>/target &lt;group-link-or-id&gt;</code>", parse_mode="HTML")
            return
        peer = text[len("/target"):].strip()
        try:
            from app.audit import AuditService
            async with AuditService() as service:
                info = await service.set_target(peer, created_by=message.from_user.id)
            await message.answer(
                f"✅ گروه آزمایش تأیید شد: <b>{html.escape(info.title)}</b>\n"
                f"شناسه: <code>{info.peer_id}</code>", parse_mode="HTML",
            )
        except Exception as exc:
            await message.answer(f"⚠️ تعیین گروه ناموفق بود: {html.escape(str(exc))}", parse_mode="HTML")

    @dp.message(F.text.startswith("/run ") | (F.text == "/run"))
    async def cmd_run(message: Message):
        text = (message.text or "").strip()
        if text == "/run":
            await message.answer(
                "🔬 <b>پروب زنده</b>\n\n"
                "فرمت: <code>/run &lt;دستور دقیق&gt;</code>\n"
                "پیام توسط همان حساب در گروه آزمایش ارسال می‌شود؛ ویرایش‌ها، پاسخ‌ها، دکمه‌ها، رسانه و زمان ثبت می‌شوند.\n\n"
                "⚠️ این اجرای دستی است؛ دستور تغییردهنده یا مخرب را فقط اگر اثرش را می‌دانید ارسال کنید.",
                reply_markup=_back_keyboard(), parse_mode="HTML",
            )
            return
        command = text[len("/run"):].strip()
        from app.audit import AuditService
        try:
            async with AuditService() as service:
                result = await service.probe(
                    command, safety_class="MANUAL", requested_by=message.from_user.id,
                )
            body = result.response_text or result.error or "در بازه مشاهده پاسخی دیده نشد."
            await message.answer(
                f"🔬 <b>پروب #{result.probe_id}</b> — {result.status}\n"
                f"زمان مشاهده: {result.latency_ms or 0} ms\n"
                f"تعداد وضعیت‌های ثبت‌شده: {len(result.snapshots or [])}\n\n"
                f"{html.escape(body)[:2500]}", parse_mode="HTML",
            )
        except Exception as exc:
            await message.answer(f"⚠️ پروب اجرا نشد: {html.escape(str(exc))}", parse_mode="HTML")

    @dp.message(F.text.startswith("/crawl_menus"))
    async def cmd_crawl_menus(message: Message):
        parts = (message.text or "").split(maxsplit=1)
        root_command = parts[1].strip() if len(parts) > 1 else "پنل"
        await message.answer(
            f"🌳 خزش بازگشتی منو از دستور <code>{html.escape(root_command)}</code> شروع شد. "
            "هر شاخه callback از ریشه بازپخش و مستند می‌شود؛ لینک‌ها و عملیات مخرب فقط ثبت و کلیک نمی‌شوند.",
            parse_mode="HTML",
        )

        async def work():
            from app.audit import AuditService
            try:
                async with AuditService() as service:
                    result = await service.crawl_menus(
                        root_command, requested_by=message.from_user.id,
                    )
                await message.answer(
                    f"✅ خزش منو #{result.run_id} کامل شد\n"
                    f"صفحه‌ها: {result.states}\nدکمه‌ها: {result.edges}\n"
                    f"کلیک‌شده: {result.clicked}\nثبت بدون کلیک: {result.blocked}\n"
                    f"بازگشت با دکمه: {result.back_restores}\nبازپخش ریشه: {result.replay_fallbacks}\n"
                    f"خطا: {result.failed}"
                )
            except Exception as exc:
                await message.answer(f"⚠️ خزش منو شکست خورد: {html.escape(str(exc))}", parse_mode="HTML")

        _track_task(asyncio.create_task(work()))

    @dp.message(F.text == "/scan_channel")
    async def cmd_scan_channel(message: Message):
        await message.answer("🕰 اسکن زندهٔ همه پست‌های قابل‌دسترسی @AroxSelf از ۲۰۱۶ تا ۲۰۲۶ شروع شد.")

        async def work():
            from app.audit import AuditService
            try:
                async with AuditService() as service:
                    run_id = await service.scan_channel(
                        get_settings().target_channel_username, 2016, 2026,
                        requested_by=message.from_user.id,
                    )
                await message.answer(f"✅ اسکن کانال کامل شد — اجرای <code>#{run_id}</code>", parse_mode="HTML")
            except Exception as exc:
                await message.answer(f"⚠️ اسکن کانال شکست خورد: {html.escape(str(exc))}", parse_mode="HTML")

        _track_task(asyncio.create_task(work()))

    @dp.message(F.text == "/audit_safe")
    async def cmd_audit_safe(message: Message):
        await message.answer(
            "🧪 تست ترتیبی فقط برای دستورات SAFE و بدون آرگومان شروع شد. "
            "دستورات ناشناخته، تغییردهنده، مخرب و نیازمند آرگومان خودکار اجرا نمی‌شوند."
        )

        async def work():
            from app.audit import AuditService
            try:
                async with AuditService() as service:
                    run_id = await service.run_safe_catalogue(requested_by=message.from_user.id)
                await message.answer(f"✅ تست ایمن کامل شد — اجرای <code>#{run_id}</code>", parse_mode="HTML")
            except Exception as exc:
                await message.answer(f"⚠️ تست ایمن شکست خورد: {html.escape(str(exc))}", parse_mode="HTML")

        _track_task(asyncio.create_task(work()))

    @dp.message((F.text == "/audit_status") | (F.text == "/selfbot_status"))
    async def cmd_audit_status(message: Message):
        with get_session() as db:
            target = db.execute(
                select(AuditTarget).where(AuditTarget.is_active.is_(True)).order_by(AuditTarget.id.desc())
            ).scalars().first()
            run = db.execute(select(AuditRun).order_by(AuditRun.id.desc())).scalars().first()
        target_line = f"{html.escape(target.title)} (<code>{target.peer_id}</code>)" if target else "—"
        run_line = (f"#{run.id} {run.run_type} — {run.status} — "
                    f"{run.completed_items}/{run.total_items}") if run else "—"
        await message.answer(
            f"🔬 <b>وضعیت مشاهده‌گر</b>\nگروه آزمایش: {target_line}\nآخرین اجرا: {run_line}",
            parse_mode="HTML",
        )

    @dp.message(F.text == "/selfbot_panel")
    async def cmd_selfbot_panel(message: Message):
        # Backwards-compatible alias: observe the real panel command instead
        # of rendering the local imitation that older revisions shipped.
        from app.audit import AuditService
        try:
            async with AuditService() as service:
                result = await service.probe("panel", safety_class="MANUAL", requested_by=message.from_user.id)
            body = result.response_text or "پنل در بازه مشاهده پاسخ متنی نداشت؛ جزئیات در آرشیو ذخیره شد."
            await message.answer(
                f"🔬 <b>پنل واقعی — پروب #{result.probe_id}</b>\n\n{html.escape(body)[:2500]}",
                parse_mode="HTML",
            )
        except Exception as exc:
            await message.answer(f"⚠️ پروب پنل اجرا نشد: {html.escape(str(exc))}", parse_mode="HTML")

    @dp.callback_query(F.data.startswith("section:"))
    async def section_cb(query: CallbackQuery):
        parts = query.data.split(":")
        key = parts[1] if len(parts) >= 2 else ""
        try:
            page = int(parts[2]) if len(parts) >= 3 else 1
        except ValueError:
            page = 1
        if key not in SECTION_TITLES:
            await query.answer("Section not found", show_alert=True)
            return
        _state.last_section = key
        with get_session() as db:
            text, kb = _section_text(key, db, page)
        await query.message.answer(text, reply_markup=kb, parse_mode="HTML")
        await query.answer()

    @dp.callback_query(F.data == "back")
    async def back_cb(query: CallbackQuery):
        if _state.last_section:
            with get_session() as db:
                text, kb = _section_text(_state.last_section, db, 1)
            await query.message.answer(text, reply_markup=kb, parse_mode="HTML")
        else:
            await query.message.answer(_main_menu_text(), reply_markup=main_menu_keyboard())
        await query.answer()

    @dp.callback_query(F.data == "menu")
    async def menu_cb(query: CallbackQuery):
        await query.message.answer(_main_menu_text(), reply_markup=main_menu_keyboard())
        await query.answer()

    @dp.callback_query(F.data == "noop")
    async def noop_cb(query: CallbackQuery):
        await query.answer()

    @dp.callback_query(F.data.startswith("export:"))
    async def export_cb(query: CallbackQuery):
        fmt = query.data.split(":")[1]
        await query.answer("📤 در حال تولید خروجی...")
        with get_session() as db:
            if fmt == "json":
                path = export_json(db)
            elif fmt == "html":
                path = export_html(db)
            elif fmt == "csv":
                paths = export_csv(db)
                path = paths["commands"]
            else:
                path = export_zip(db)
        try:
            from aiogram.types import FSInputFile
            await query.message.answer_document(
                FSInputFile(str(path)), caption="📦 خروجی تولید شد")
        except Exception as e:
            await query.message.answer(f"⚠️ ارسال فایل ممکن نشد: {e}")
        await query.answer()

    @dp.callback_query(F.data.startswith("test:approve:"))
    async def test_approve_cb(query: CallbackQuery):
        try:
            cmd_id = int(query.data.split(":")[2])
        except ValueError:
            await query.answer()
            return
        APPROVAL_SET.add((query.from_user.id, cmd_id))
        await _run_test(query, cmd_id)

    @dp.callback_query(F.data.startswith("test:"))
    async def test_cb(query: CallbackQuery):
        try:
            cmd_id = int(query.data.split(":", 1)[1])
        except ValueError:
            await query.answer("❌ شناسه نامعتبر", show_alert=True)
            return
        with get_session() as db:
            cmd = db.get(Commands, cmd_id)
        if not cmd:
            await query.answer("❌ دستور یافت نشد", show_alert=True)
            return
        safety = (cmd.safety_class or "UNKNOWN").upper()
        if any(bool(a.get("required", True)) for a in cmd.arguments_list):
            await query.answer("این دستور آرگومان لازم دارد؛ با /run و مقدار دقیق اجرا کنید", show_alert=True)
            return
        if safety in ("DESTRUCTIVE", "SPAM", "UNSUPPORTED"):
            await query.answer("⛔ این دستور هرگز به‌صورت خودکار اجرا نمی‌شود", show_alert=True)
            return
        if safety in ("REQUIRES_APPROVAL", "UNKNOWN") and (query.from_user.id, cmd_id) not in APPROVAL_SET:
            await query.message.answer(
                f"⚠️ دستور <b>{html.escape(cmd.name)}</b> تغییردهنده حساب است.\n"
                "آیا مطمئن هستید؟ (این تأیید فقط برای این دستور است)",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="✅ تأیید و اجرا", callback_data=f"test:approve:{cmd_id}"),
                     InlineKeyboardButton(text="⛔ لغو", callback_data="test:cancel")],
                ]),
                parse_mode="HTML",
            )
            await query.answer()
            return
        await _run_test(query, cmd_id)

    @dp.callback_query(F.data == "test:cancel")
    async def test_cancel_cb(query: CallbackQuery):
        await query.answer("⛔ لغو شد", show_alert=True)

    async def _run_test(query, cmd_id):
        from app.testing.engine import run_command_test
        with get_session() as db:
            cmd = db.get(Commands, cmd_id)
            if not cmd:
                await query.answer("❌ دستور یافت نشد", show_alert=True)
                return
            APPROVAL_SET.discard((query.from_user.id, cmd_id))

            async def live_executor(key, args):
                from app.audit import AuditService
                # The catalogue UI supplies exact syntax. Required arguments
                # are not guessed; those commands remain manual /run probes.
                command_text = cmd.original_syntax or key
                async with AuditService() as service:
                    result = await service.probe(
                        command_text, command_id=cmd.id,
                        safety_class=cmd.safety_class,
                        requested_by=query.from_user.id,
                    )
                return {
                    "ok": result.status == "OBSERVED",
                    "text": result.response_text,
                    "error": result.error or ("No response observed" if result.status == "NO_RESPONSE" else ""),
                }

            outcome = await run_command_test(db, cmd, live_executor,
                                             approved=True, executed_by=query.from_user.id)
            await query.message.answer(
                f"🧪 نتیجه تست <b>{html.escape(cmd.name)}</b>\n\n"
                f"وضعیت: <b>{outcome.result}</b>\n\n"
                f"{html.escape(outcome.response_text or outcome.error or outcome.skipped_reason or '')[:1500]}",
                parse_mode="HTML",
                reply_markup=_back_keyboard(),
            )
            await query.answer()

    @dp.callback_query(F.data.startswith("admin:"))
    async def admin_action_cb(query: CallbackQuery):
        action = query.data.split(":")[1]
        _state.pending_admin_action = action
        await query.message.answer("✏️ شناسه عددی تلگرام مدیر را وارد کنید:",
                                   reply_markup=_back_keyboard())
        await query.answer()

    @dp.message(F.text.regexp(r"^\d+$"))
    async def admin_id_input(message: Message):
        action = _state.pending_admin_action
        if not action:
            return
        try:
            uid = int(message.text.strip())
        except ValueError:
            await message.answer("⚠️ شناسه نامعتبر")
            return
        _state.pending_admin_action = ""
        with get_session() as db:
            if action == "add":
                crud.add_administrator(db, uid, label="admin", role="secondary",
                                       added_by=message.from_user.id)
                await message.answer(f"✅ مدیر <code>{uid}</code> اضافه شد.", parse_mode="HTML")
            else:
                if not crud.remove_administrator(db, uid):
                    await message.answer("⚠️ مدیر یافت نشد")
                    return
                await message.answer(f"⛔ مدیر <code>{uid}</code> غیرفعال شد.", parse_mode="HTML")

    return dp, bot


def is_configured() -> bool:
    s = get_settings()
    return bool(s.bot_token and s.admin_id)


def main():
    from app.logging_config import setup_logging
    from app.security.auth import env_admin_ids
    import asyncio as _asyncio

    setup_logging()
    settings = get_settings()
    init_db()
    with get_session() as db:
        for uid in env_admin_ids():
            crud.add_administrator(db, uid, label="primary", role="primary")

    if not is_configured():
        print("⚠️  BOT_TOKEN/ADMIN_ID not configured — see .env.example")
        return

    dp, bot = create_dispatcher()

    async def _setup():
        await bot.delete_webhook(drop_pending_updates=True)
        await bot.set_my_commands([
            {"command": "start", "description": "منوی اصلی"},
            {"command": "help", "description": "راهنما"},
            {"command": "target", "description": "تعیین گروه آزمایش"},
            {"command": "run", "description": "پروب یک دستور واقعی"},
            {"command": "scan_channel", "description": "اسکن زنده کانال ۲۰۱۶ تا ۲۰۲۶"},
            {"command": "crawl_menus", "description": "خزش همه صفحه‌ها و دکمه‌های منو"},
            {"command": "audit_safe", "description": "تست خودکار دستورات ایمن"},
            {"command": "audit_status", "description": "وضعیت آخرین بررسی"},
            {"command": "selfbot_panel", "description": "بررسی پنل واقعی"},
            {"command": "status", "description": "وضعیت حساب"},
            {"command": "stats", "description": "آمار"},
            {"command": "export", "description": "خروجی کامل"},
            {"command": "seed", "description": "پر کردن کاتالوگ از مستندات عمومی"},
            {"command": "monitor", "description": "مانیتور زنده"},
            {"command": "admins", "description": "مشاهده مدیران"},
        ])
        # Important: no local selfbot runner is started.  The connected account
        # already has the service under examination attached; this process is
        # only its controller/observer.
        await dp.start_polling(bot)

    _asyncio.run(_setup())


if __name__ == "__main__":
    main()
