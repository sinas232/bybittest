"""Telethon runner — connects the authorized MTProto account and responds in
the authorized private group only.

Safety contract:
  * Never connects outside the authorized group.
  * Only responds to messages sent by the authorized account itself.
  * SAFE commands auto-run (read-only). GATED commands require the admin's
    explicit approval in-group (inline Approve button or `approve <id>`) —
    never auto-run. EXCLUDED commands are never executed.
  * Respects Telegram flood limits — FloodWait sleeps are honored, never
    bypassed.
  * Every response is a single message in the authorized group.
  * Admin-initiated commands (from the management bot) use the exact same
    dispatch path as in-group commands — everything happens in the group.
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
from app.selfbot.panel import panel_text, panel_keyboard, approval_keyboard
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

    # -- unified dispatch ----------------------------------------------------

    async def execute(self, text: str, event=None) -> str:
        """Dispatch a command text. Sends the result to the group and returns it.

        Safe for two callers:
          * group listener (event is set), and
          * management bot (event is None — same behavior, same group).
        """
        text = (text or "").strip()
        if not text:
            return "⚠️ دستور خالی است."

        # panel shortcut
        if text.lower() in ("panel", "پنل"):
            await self._send_to_group(panel_text(fa=self.fa), buttons=panel_keyboard())
            return "پنل در گروه ارسال شد."

        # approval flow: approve/confirm <command-id>
        m = re.match(r"^(approve|confirm|تأیید|تایید|اجرا|اجازه)\s+(\S+)", text, re.IGNORECASE)
        if m:
            cmd_id = m.group(2).strip().lower()
            result = await self._run_gated(cmd_id)
            await self._send_to_group(result)
            return result

        cmd, args = find_command_args(text)
        if cmd is None:
            result = f"⚠️ دستور شناسایی نشد: <code>{text}</code>"
            await self._send_to_group(result)
            return result

        if cmd.safety == EXCLUDED:
            result = f"⛔ <b>{cmd.name}</b> — این دستور حذف شده است و اجرا نمی‌شود.\n<i>{cmd.notes[:200]}</i>"
            await self._send_to_group(result)
            return result

        if cmd.safety == GATED:
            self._approval_pending[cmd.id] = (args, event)
            result = (f"🛡 <b>{cmd.name}</b> — این دستور روی حساب/گروه شما اثر می‌گذارد.\n"
                      "تأیید صریح لازم است.\n"
                      f"برای تأیید: <code>approve {cmd.id}</code>\n"
                      "یا دکمه زیر را بزنید.")
            await self._send_to_group(result, buttons=approval_keyboard(cmd.id))
            return result

        # SAFE — auto-run
        result = await self._dispatch_safe(cmd, args)
        await self._send_to_group(result, buttons=panel_keyboard())
        return result

    # -- callbacks ----------------------------------------------------------

    async def _handle_callback(self, event):
        try:
            data = event.data
            if isinstance(data, bytes):
                data = data.decode("utf-8", "ignore")
        except Exception:
            return
        if not data:
            return
        if data.startswith("approve:"):
            cmd_id = data.split(":", 1)[1]
            result = await self._run_gated(cmd_id)
            name = self._gated_name(cmd_id)
            await event.answer(f"تأیید شد: {name}")
            await self._send_to_group(result)
            return
        if data.startswith("cancel:"):
            await event.answer("لغو شد.")
            return
        # panel button → run the SAFE command
        cmd = next((c for c in SAFE_COMMANDS if c.id == data), None)
        if cmd is not None:
            result = await self._dispatch_safe(cmd, "")
            await event.answer()
            await self._send_to_group(result, buttons=panel_keyboard())
            return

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
            await self.client.send_message(self.group, text, buttons=buttons)
        except Exception as e:
            logger.exception("failed to send to group: %s", e)

    async def _send_panel(self):
        await self._send_to_group(panel_text(fa=self.fa), buttons=panel_keyboard())
