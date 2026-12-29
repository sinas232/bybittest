"""Telethon runner — Linear + Inline (the AroxSelf copy).

Architecture (modeled on https://github.com/MhdiTaheri/TelegramSelf):
  * Linear  = NewMessage command handlers (commands typed in the authorized group).
  * Inline  = interactive inline-keyboard glass menus — hub / help /
             approval — that the SAME account sends or edits.

Safety contract:
  * Never connects outside the authorized group.
  * Only responds to messages sent by the authorized account itself.
  * SAFE commands auto-run (read-only). GATED commands require the admin's
    explicit approval — shown as glass buttons — never auto-run.
  * EXCLUDED commands are never executed.
  * FloodWait is honored, never bypassed.
  * All replies go to the authorized group via the same account.
"""
from __future__ import annotations

import asyncio
import logging
import re
import time
from typing import Optional

from app.config import get_settings
from app.selfbot.commands import (
    Command, CommandContext, SAFE_COMMANDS, GATED_COMMANDS, EXCLUDED_COMMANDS,
    find_command, find_command_args, SAFE, GATED, EXCLUDED,
)
from app.selfbot.panel import (
    panel_text, panel_keyboard, approval_keyboard, help_page, help_keyboard,
    gated_notice, excluded_notice, HELP_PAGES,
)
from app.mtproto.client import TelegramAccountClient

logger = logging.getLogger(__name__)


class SelfbotRunner:
    """The runner — one per authorized group."""

    def __init__(self, group: Optional[str] = None, fa: bool = True):
        self.settings = get_settings()
        self.target_group = group or self.settings.target_group
        self.fa = fa
        self.account_client: TelegramAccountClient | None = None
        self.client = None
        self.group = None
        self.own_user_id: int | None = None
        self._is_started = False
        # pending approvals: cmd_id -> (args, event)
        self._approval_pending: dict[str, tuple[str, object]] = {}
        self._last_joins: list[str] = []
        self._last_leaves: list[str] = []

    # -- lifecycle --------------------------------------------------------

    async def setup(self) -> bool:
        if not self.target_group:
            logger.error("TARGET_GROUP is not set — needs the authorized private group (invite link or id).")
            return False
        if not self.settings.has_telegram_credentials:
            logger.error("Missing TELEGRAM_API_ID / TELEGRAM_API_HASH / TELEGRAM_PHONE")
            return False

        self.account_client = TelegramAccountClient(
            self.settings.telegram_api_id, self.settings.telegram_api_hash,
            self.settings.telegram_phone, self.settings.session_secret,
        )

        restored = self.account_client.restore_from_db()
        if not restored:
            import getpass
            ok = await self.account_client.start(
                code_callback=lambda: input("Telegram login code: ").strip(),
                password_callback=lambda: getpass.getpass("2FA password: ").strip(),
            )
            if not ok[0]:
                logger.error("connection failed: %s", ok[1])
                return False
            self.account_client.save_to_db(
                name="main",
                phone_masked=self.account_client.phone_masked(),
                two_step=False,
            )

        self.client = self.account_client.client
        try:
            self.client.parse_mode = "html"
        except Exception:
            pass
        connected = await self.account_client.connect()
        if not connected:
            logger.error("failed to connect")
            return False

        me = await self.client.get_me()
        self.own_user_id = me.id

        try:
            self.group = await self.client.get_entity(self.target_group)
            logger.info("self-bot authorized group: %s (id=%s)", getattr(self.group, "title", None), self.group.id)
        except Exception as e:
            logger.error("could not resolve group %r: %s", self.target_group, e)
            return False
        return True

    async def run(self):
        if not self.client:
            raise RuntimeError("setup() has not completed")
        self._is_started = True
        await self._register_handlers()
        await self.client.run_until_disconnected()

    async def _register_handlers(self):
        from telethon import events

        @self.client.on(events.NewMessage)
        async def on_message(event):
            try:
                await self._handle_message(event)
            except Exception as e:
                logger.exception("message handler failed: %s", e)

        @self.client.on(events.CallbackQuery)
        async def on_callback(event):
            try:
                await self._handle_callback(event)
            except Exception as e:
                logger.exception("callback handler failed: %s", e)

    # -- group listener -----------------------------------------------------

    async def _handle_message(self, event):
        msg = event.message
        if event.chat_id != self.group.id:
            return
        if not msg.text:
            return
        if not self._is_own_message(event):
            return
        await self.execute(msg.text.strip(), event=event)

    def _is_own_message(self, event) -> bool:
        if self.own_user_id is None:
            return False
        return event.sender_id == self.own_user_id

    # -- Linear dispatch ----------------------------------------------------

    async def execute(self, text: str, event=None) -> str:
        """Dispatch a command text. Returns the result text; sends/edits the reply.

        Safe for two callers:
          * group listener (event is set), and
          * management bot (event is None — same behavior, same group).
        """
        text = (text or "").strip()
        if not text:
            result = "⚠️ دستور خالی است."
            await self._reply(event, result, panel_keyboard())
            return result

        # panel shortcut
        if text.lower() in ("panel", "پنل", "پنل AROX"):
            await self._reply(event, panel_text(fa=self.fa), panel_keyboard())
            return "پنل در گروه ارسال شد."

        # help shortcut
        if text.lower() in ("help", "راهنما", "راهنمای پنل"):
            await self._reply(event, help_page(1, fa=self.fa), help_keyboard(1, fa=self.fa))
            return "راهنما در گروه ارسال شد."

        # verify shortcut — full catalogue readiness report
        if text.lower() in ("verify", "چک", "کنترل", "تأیید کامل", "تایید کامل"):
            result = self._verify_catalogue()
            await self._reply(event, result, panel_keyboard())
            return "بررسی کامل کاتالوگ"

        # approval flow: approve/confirm <command-id>
        m = re.match(r"^(approve|confirm|تأیید|تایید|اجرا|اجازه)\s+(\S+)", text, re.IGNORECASE)
        if m:
            cmd_id = m.group(2).strip().lower()
            result = await self._run_gated(cmd_id)
            await self._reply(event, result, panel_keyboard())
            return result

        cmd, args = find_command_args(text)
        if cmd is None:
            result = f"⚠️ دستور شناسایی نشد: <code>{text}</code>"
            await self._reply(event, result, panel_keyboard())
            return result

        if cmd.safety == EXCLUDED:
            result = (f"⛔ <b>{cmd.name}</b> — این دستور حذف شده است و اجرا نمی‌شود.\n"
                      f"<i>{cmd.notes[:200]}</i>")
            await self._reply(event, result, panel_keyboard())
            return result

        if cmd.safety == GATED:
            return await self._arm_gated(cmd, args, event)

        # SAFE — auto-run
        result = await self._dispatch_safe(cmd, args)
        await self._reply(event, result, panel_keyboard())
        return result

    async def _arm_gated(self, cmd, args, event=None) -> str:
        """Show the glass approval menu for a GATED command (edits the command message)."""
        self._approval_pending[cmd.id] = (args, event)
        result = (
            f"🛡 <b>{cmd.name}</b> — این دستور روی حساب یا گروه شما اثر می‌گذارد.\n"
            + gated_notice(cmd.name) + "\n"
            f"برای تأیید: <code>approve {cmd.id}</code>"
        )
        await self._reply(event, result, approval_keyboard(cmd.id))
        return result

    # -- replies (edit-in-place preferred, new message fallback) ------------

    async def _reply(self, event, text: str, buttons=None):
        """Send or edit the reply via the same account.

        Editing the command message into the menu is the preferred behavior
        (matches the reference inline panels). Falls back to a fresh message.
        """
        if not text:
            return
        if event is not None and getattr(event, "message", None) is not None:
            for attempt in ("buttons", "plain"):
                try:
                    if attempt == "buttons" and buttons:
                        await event.edit(text, buttons=buttons)
                    else:
                        await event.edit(text)
                    return
                except Exception as e:
                    logger.info("inline edit failed (%s) — retrying: %s", attempt, e)
        await self._send_to_group(text, buttons=buttons)

    # -- callbacks (the glass inline menus) ----------------------------------

    async def _handle_callback(self, event):
        try:
            data = event.data
            if isinstance(data, bytes):
                data = data.decode("utf-8", "ignore")
        except Exception:
            return
        if not data:
            return

        # approval buttons
        if data.startswith("approve:"):
            cmd_id = data.split(":", 1)[1]
            result = await self._run_gated(cmd_id)
            name = self._gated_name(cmd_id)
            await self._answer(event, f"تأیید شد: {name}")
            await self._reply(event, result, panel_keyboard())
            return
        if data.startswith("cancel:"):
            await self._answer(event, "لغو شد.")
            result = "⛔ <b>لغو شد</b> — دستور پوینده اجرا نشد."
            await self._reply(event, result, panel_keyboard())
            return

        # help pagination
        if data == "help" or data.startswith("help:"):
            page = 1
            if data.startswith("help:page:"):
                try:
                    page = int(data.split(":")[-1])
                except ValueError:
                    page = 1
            page = max(1, min(HELP_PAGES, page))
            await self._answer(event)
            await self._reply(event, help_page(page, fa=self.fa), help_keyboard(page, fa=self.fa))
            return

        # hub buttons
        if data == "back":
            await self._answer(event)
            await self._reply(event, panel_text(fa=self.fa), panel_keyboard())
            return
        if data == "hub:stats":
            await self._answer(event)
            await self._reply(event, panel_text(fa=self.fa), panel_keyboard())
            return
        if data == "hub:help":
            await self._answer(event)
            await self._reply(event, help_page(1, fa=self.fa), help_keyboard(1, fa=self.fa))
            return
        if data == "hub:excluded":
            await self._answer(event)
            await self._reply(event, excluded_notice(), panel_keyboard())
            return
        if data == "hub:close":
            await self._answer(event, "بستن پنل...")
            result = "📌 پانل بسته شد — دستور «panel» برای بازگشاییش کافی است."
            await self._reply(event, result)
            return
        if data == "hub:time":
            await self._answer(event)
            await self._reply(event, await self._dispatch_safe(self._safe_by_id("time_en"), ""), panel_keyboard())
            return
        if data == "hub:profile":
            await self._answer(event)
            await self._reply(event, await self._dispatch_safe(self._safe_by_id("myprofile"), ""), panel_keyboard())
            return
        if data == "hub:lock":
            await self._answer(event)
            cmd = next((c for c in GATED_COMMANDS if c.id == "lockgroup"), None)
            if cmd is not None:
                await self._arm_gated(cmd, "", event)
            return
        if data == "hub:test":
            await self._answer(event)
            result = await self._test_all_safe()
            await self._reply(event, result, panel_keyboard())
            return
        if data == "hub:verify":
            await self._answer(event)
            await self._reply(event, self._verify_catalogue(), panel_keyboard())
            return

        # direct SAFE callback (legacy/backwards compatibility)
        cmd = next((c for c in SAFE_COMMANDS if c.id == data), None)
        if cmd is not None:
            result = await self._dispatch_safe(cmd, "")
            await self._answer(event)
            await self._reply(event, result, panel_keyboard())
            return

    async def _answer(self, event, message=None):
        try:
            if hasattr(event, "answer"):
                await event.answer(message)
        except Exception:
            pass

    def _safe_by_id(self, cmd_id):
        return next((c for c in SAFE_COMMANDS if c.id == cmd_id), None)

    def _gated_name(self, cmd_id: str) -> str:
        cmd = next((c for c in GATED_COMMANDS if c.id == cmd_id), None)
        return cmd.name if cmd else cmd_id

    # -- safe dispatch ------------------------------------------------------

    def _build_ctx(self) -> CommandContext:
        return CommandContext(
            client=self.client,
            group=self.group,
            admin_id=self.settings.admin_id or 0,
            fa=self.fa,
            is_24h=True,
            last_joins=list(self._last_joins[-10:]),
            last_leaves=list(self._last_leaves[-10:]),
        )

    async def _dispatch_safe(self, cmd, args) -> str:
        """Run a SAFE command and return the result text (no sending)."""
        ctx = self._build_ctx()
        started = time.time()
        try:
            text = await cmd.handler(ctx, args)
        except Exception as e:
            logger.exception("safe command failed: %s", e)
            text = f"⚠️ خطا در اجرای دستور: {e}"
        if cmd.id == "ping":
            elapsed = int((time.time() - started) * 1000)
            text = f"🏓 pong — {elapsed} ms"
        if not text:
            text = "✅ انجام شد."
        return text

    # -- gated commands ------------------------------------------------------

    async def _run_gated(self, cmd_id: str) -> str:
        cmd = next((c for c in GATED_COMMANDS if c.id == cmd_id), None)
        if cmd is None:
            return "⚠️ دستور شناسایی نشد."
        pending = self._approval_pending.get(cmd.id)
        if pending is None:
            return "⚠️ این دستور نیاز به تأیید ابتدا دارد (ابتداً دستور را اجرا کنید)."
        args, _event = pending
        self._approval_pending.pop(cmd.id, None)
        if not cmd.implemented or cmd.handler is None:
            return (f"⏳ <b>{cmd.name}</b> — تأیید شد، اما این دستور در این نسخه "
                    f"پیاده‌سازی نشده است.\n<i>{cmd.notes or 'مستند فقط'}</i>")
        ctx = self._build_ctx()
        try:
            result = await cmd.handler(ctx, args)
        except Exception as e:
            logger.exception("gated command failed: %s", e)
            result = f"⚠️ خطا در اجرای دستور: {e}"
        return result or "✅ انجام شد."

    # -- send helpers ---------------------------------------------------------

    async def _send_to_group(self, text: str, buttons=None):
        if self.client is None or self.group is None:
            return
        if not text:
            return
        try:
            if buttons:
                await self.client.send_message(self.group, text, buttons=buttons)
                return
        except Exception as e:
            logger.info("send with buttons failed (%s) — sending plain text", e)
        try:
            await self.client.send_message(self.group, text)
        except Exception as e:
            logger.exception("failed to send to group: %s", e)

    def _verify_catalogue(self) -> str:
        """Full per-command readiness report — SAFE/GATED/EXCLUDED counts +
        which commands are real vs documented-only vs excluded.
        The full per-command list lives in the help pages (help/راهنما)."""
        from app.selfbot.commands import stats, safe_commands, gated_commands, excluded_commands
        s = stats()
        real = [c for c in gated_commands() if c.implemented]
        stubs = [c for c in gated_commands() if not c.implemented]
        safe = safe_commands()
        excl = excluded_commands()
        stub_names = [c.name for c in stubs]
        lines = [
            "✅ <b>بررسی کاتالوگ کامل</b>",
            "",
            f"📊 <b>کل: {s['total']} دستور</b> — ✅ SAFE: {s['safe']} · 🛡 GATED: {s['gated']} · ⛔ حذف‌شده: {s['excluded']}",
            "",
            f"🛡 <b>GATED واقعی با تأیید دستی ({len(real)})</b>",
            "  " + "، ".join(c.name for c in real),
            "",
            f"🛡 <b>GATED مستند فقط ({len(stubs)})</b> — بدون عمل روی حساب/گروه",
        ]
        lines.append("  " + "، ".join(stub_names[:30]) + ("…" if len(stub_names) > 30 else ""))
        lines.append(f"  (+ {len(stub_names) - 30} دستور مستند فقط دیگر — فهرست کامل در راهنما)" if len(stub_names) > 30 else "")
        lines.append("")
        lines.append(f"⛔ <b>EXCLUDED ({len(excl)})</b>")
        lines.append("  " + "، ".join(c.name for c in excl))
        lines.append("")
        lines.append(f"✅ <b>SAFE — خودکار ({len(safe)})</b>")
        lines.append("  " + "، ".join(c.name for c in safe))
        return "\n".join(l for l in lines if l is not None)

    async def _test_all_safe(self) -> str:
        """Run every SAFE command and report per-command results.

        Honest: real SAFE commands that need a live client show their real
        status; expected warnings (e.g. no client) are reported verbatim.
        """
        from app.selfbot.commands import safe_commands
        lines = ["🧪 <b>آزمایش همهٔ دستورات ایمن</b>", ""]
        lines += []
        for c in safe_commands():
            args = ""
            if c.id == "randnum":
                args = "100-200"
            elif c.id == "convertdate":
                args = "1401/9/11"
            elif c.id == "calc":
                args = "2+2*3"
            elif c.id == "age":
                args = "27/7/1378"
            elif c.id == "sinfo":
                args = "@self"
            try:
                result = await self._dispatch_safe(c, args)
                # a warning (⚠️) means the command could not complete honestly;
                # any other rendered response means it ran.
                if result.startswith("⚠️"):
                    status = result.splitlines()[0][:90]
                else:
                    status = "✅ اجرا شد"
            except Exception as e:
                status = f"❌ خطا: {e}"
            lines.append(f"• <b>{c.name}</b> — {status}")
        lines += [
            "",
            "🛡 دستورات پوینده — با تأیید دکمهٔ «تأیید و اجرا» اجرا می‌شوند (هیچ‌کدام خودکار نیستند).",
            "⛔ دستورات حذف‌شده — هرگز اجرا نمی‌شوند.",
        ]
        return "\n".join(lines)

    async def _send_panel(self):
        await self._send_to_group(panel_text(fa=self.fa), buttons=panel_keyboard())
