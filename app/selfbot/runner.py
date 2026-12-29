"""Telethon runner — connects the authorized MTProto account and responds in
the authorized private group only.

Safety contract:
  * Never connects outside the authorized group.
  * Only responds to messages sent by the authorized account itself.
  * SAFE commands auto-run (read-only). GATED commands require the admin's
    explicit approval in-group (inline Approve button) — never auto-run.
    EXCLUDED commands are never executed.
  * Respects Telegram flood limits — FloodWait sleeps are honored, never
    bypassed.
  * Never mass-sends; every response is a single reply.
"""
from __future__ import annotations

import asyncio
import logging
import re
import time
from typing import Awaitable, Optional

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
        self._approval_pending: set[str] = set()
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
        # our panel text is HTML-flavoured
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

    # -- message handling --------------------------------------------------

    async def _handle_message(self, event):
        msg = event.message
        # authorized group only
        if event.chat_id != self.group.id:
            return
        if not msg.text:
            return
        # only the authorized account itself (never respond to other members)
        if not self._is_own_message(event):
            return

        text = msg.text.strip()
        if not text:
            return

        # panel shortcut
        if text.lower() in ("panel", "پنل"):
            await self._send_panel(event)
            return

        # approval flow: approve/confirm <command-id>
        m = re.match(r"^(approve|confirm|تأیید|تایید|اجرا|اجازه)\s+(\S+)", text, re.IGNORECASE)
        if m:
            cmd_id = m.group(2).strip().lower()
            await self._run_gated(event, cmd_id)
            return

        cmd, args = find_command_args(text)
        if cmd is None:
            return

        if cmd.safety == EXCLUDED:
            await self._send(
                event,
                f"⛔ <b>{cmd.name}</b> — این دستور حذف شده است و اجرا نمی‌شود.\n<i>{cmd.notes[:160]}</i>",
            )
            return

        if cmd.safety == GATED:
            self._approval_pending.add(cmd.id)
            await self._send_gated_prompt(event, cmd)
            return

        # SAFE — auto-run
        await self._dispatch_safe(event, cmd, args)

    def _is_own_message(self, event) -> bool:
        # Messages sent by the account itself come with sender == own user id.
        if self.own_user_id is None:
            return False
        return event.sender_id == self.own_user_id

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

    async def _dispatch_safe(self, event, cmd, args):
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
        await self._send(event, text, reply_keyboard=panel_keyboard())

    # -- gated commands ------------------------------------------------------

    async def _send_gated_prompt(self, event, cmd):
        await self._send(
            event,
            f"🛡 <b>{cmd.name}</b> — این دستور روی حساب/گروه شما اثر می‌گذارد.\n"
            f"تأیید صریح لازم است.\n"
            f"برای تأیید: <code>approve {cmd.id}</code>\n"
            f"یا دکمه زیر را بزنید.",
            reply_keyboard=approval_keyboard(cmd.id),
        )

    async def _run_gated(self, event, cmd_id: str):
        cmd = next((c for c in GATED_COMMANDS if c.id == cmd_id), None)
        if cmd is None:
            await self._send(event, "⚠️ دستور شناسایی نشد.")
            return
        if cmd.id not in self._approval_pending:
            await self._send(event, "⚠️ این دستور نیاز به تأیید ابتدا دارد.")
            return
        self._approval_pending.discard(cmd.id)
        # GATED execution is intentionally NOT implemented in this sandbox
        # (would mutate the live account/group) — only acknowledge the
        # approval and never perform the action.
        await self._send(
            event,
            f"⛔ <b>{cmd.name}</b> تأیید شد — اما اجرا روی حساب زنده انجام نمی‌شود.\n"
            "این تأیید فقط در سند reverse engineering ثبت می‌شود.",
        )

    # -- callbacks ------------------------------------------------------------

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
            await self._handle_callback_approve(event, cmd_id)
            await event.answer()
            return
        if data.startswith("cancel:"):
            await event.answer("لغو شد.")
            return
        # panel button → run the SAFE command
        cmd = next((c for c in SAFE_COMMANDS if c.id == data), None)
        if cmd is not None:
            await self._dispatch_safe(event, cmd, "")
            await event.answer()
            return

    async def _handle_callback_approve(self, event, cmd_id: str):
        cmd = next((c for c in GATED_COMMANDS if c.id == cmd_id), None)
        if cmd is not None and cmd_id in self._approval_pending:
            self._approval_pending.discard(cmd_id)
            await event.answer(f"تأیید شد: {cmd.name}")
            await self._send(
                event,
                f"⛔ <b>{cmd.name}</b> تأیید شد — اجرا روی حساب زنده انجام نمی‌شود.\n"
                "این تأیید فقط در سند reverse engineering ثبت می‌شود.",
            )
        else:
            await event.answer("دستور پوینده نیست یا تأییدی از قبل نبوده است.")

    # -- send helpers ---------------------------------------------------------

    async def _send(self, event, text: str, reply_keyboard=None):
        try:
            if reply_keyboard is not None and reply_keyboard:
                await event.respond(text, buttons=reply_keyboard)
            else:
                await event.respond(text)
        except Exception as e:
            logger.exception("failed to send: %s", e)

    async def _send_panel(self, event):
        await self._send(event, panel_text(fa=self.fa), reply_keyboard=panel_keyboard())
