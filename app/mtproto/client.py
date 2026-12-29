"""MTProto (Telegram user-account) client wrapper.

Wraps Telethon. This is the ONLY module allowed to hold Telegram user
credentials. The session string is stored encrypted at rest (see
security/encryption); nothing plaintext is ever written to disk or logged.

Designed for an explicitly authorized account. It performs no actions on
behalf of the account other than what the administrator explicitly requests
(and never fetches or replays secrets into logs).
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Callable

from app.database import crud
from app.database.session import get_session
from app.security.encryption import EncryptedStore

logger = logging.getLogger(__name__)

try:
    from telethon import TelegramClient
    from telethon.sessions import StringSession
    from telethon.errors import (
        SessionPasswordNeededError, FloodWaitError, PasswordHashInvalidError,
        PhoneCodeInvalidError, PhoneCodeExpiredError,
    )
    _TELETHON_AVAILABLE = True
except ImportError:  # pragma: no cover - telethon is a hard dependency
    _TELETHON_AVAILABLE = False
    TelegramClient = None  # type: ignore
    StringSession = None  # type: ignore
    SessionPasswordNeededError = FloodWaitError = PasswordHashInvalidError = Exception  # noqa: F811
    PhoneCodeInvalidError = PhoneCodeExpiredError = Exception  # noqa: F811


def mask_phone(phone: str) -> str:
    if not phone:
        return ""
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) <= 4:
        return "*" * len(digits)
    return f"**{digits[-4:]}"


class TelegramAccountClient:
    """Encapsulates connection, auth, encrypted session storage and reconnect."""

    def __init__(self, api_id: int, api_hash: str, phone: str,
                 session_secret: str, session_string: str = ""):
        if not _TELETHON_AVAILABLE:
            raise RuntimeError("Telethon is not installed")
        self.api_id = api_id
        self.api_hash = api_hash
        self.phone = phone
        self._store = EncryptedStore(session_secret)
        self._session_string = session_string  # plaintext in-memory only
        self.client: TelegramClient | None = None

    # -- lifecycle ----------------------------------------------------------
    def _new_client(self, session_string: str = "") -> TelegramClient:
        session = StringSession(session_string) if session_string else StringSession("")
        client = TelegramClient(
            session, self.api_id, self.api_hash,
            device_model="TelegramManager",
            app_version="1.0.0",
        )
        self.client = client
        return client

    @property
    def connected(self) -> bool:
        return bool(self.client and self.client.is_connected())

    async def connect(self) -> bool:
        if self.client is None:
            self._new_client(self._session_string)
        if not self.client.is_connected():
            await self.client.connect()
        return self.connected

    async def disconnect(self) -> None:
        if self.client:
            try:
                await self.client.disconnect()
            except Exception:
                pass
            finally:
                self.client = None

    # -- authentication ------------------------------------------------------
    async def is_authorized(self) -> bool:
        if self.client is None:
            self._new_client(self._session_string)
        try:
            return bool(await self.client.is_user_authorized())
        except Exception:
            return False

    async def start(self, code_callback: Callable,
                    password_callback: Callable | None = None,
                    attempts_limit: int = 3) -> tuple[bool, str]:
        """Full interactive wizard flow.

        code_callback() -> str            # called when Telegram asks for a login code
        password_callback() -> str|None   # called only when 2FA is enabled
        Returns (success, message).
        """
        if self.client is None:
            self._new_client(self._session_string)
        # Telethon does not implicitly connect before send_code_request().
        # The previous flow called is_user_authorized() while disconnected,
        # swallowed that error as False, then failed with
        # "Cannot send requests while disconnected".
        try:
            await self.connect()
        except FloodWaitError as e:
            return False, f"flood_wait:{getattr(e, 'seconds', '?')}"
        except Exception as e:
            logger.warning("telegram transport connection failed: %s", e)
            return False, "connection_failed"
        if await self.is_authorized():
            return True, "authorized"

        try:
            await self.client.send_code_request(self.phone)
        except PhoneCodeExpiredError:
            return False, "expired_code"
        except PhoneCodeInvalidError:
            return False, "invalid_code"
        except FloodWaitError as e:
            return False, f"flood_wait:{getattr(e, 'seconds', '?')}"
        except Exception as e:
            logger.warning("code request failed: %s", e)
            return False, "code_request_failed"

        for _attempt in range(attempts_limit):
            code = code_callback()
            try:
                await self.client.sign_in(self.phone, code)
                break
            except SessionPasswordNeededError:
                if not password_callback:
                    return False, "two_step_required"
                password = password_callback()
                try:
                    await self.client.sign_in(password=password or "")
                    break
                except PasswordHashInvalidError:
                    return False, "invalid_password"
                except Exception as e:
                    logger.warning("2FA sign-in failed: %s", e)
                    return False, "2fa_error"
            except PhoneCodeInvalidError:
                continue
            except PhoneCodeExpiredError:
                return False, "expired_code"
            except FloodWaitError as e:
                return False, f"flood_wait:{getattr(e, 'seconds', '?')}"
            except Exception as e:
                logger.warning("sign-in failed: %s", e)
                return False, "sign_in_failed"
        else:
            return False, "too_many_attempts"

        if await self.is_authorized():
            session_str = self.client.session.save()
            self._session_string = session_str
            return True, "authorized"
        return False, "not_authorized"

    # -- persistence helpers ------------------------------------------------
    def save_to_db(self, name: str = "main", phone_masked: str = "",
                    two_step: bool = False) -> str:
        """Mirror the encrypted session into the DB (ciphertext only)."""
        try:
            session_str = self._session_string or self.client.session.save()
            ciphertext = self._store.encrypt(session_str)
            with get_session() as db:
                existing = crud.get_account(db)
                if existing:
                    existing.name = name
                    existing.phone_masked = phone_masked or existing.phone_masked
                    existing.api_id = self.api_id
                    existing.encrypted_session = ciphertext
                    existing.status = "connected"
                    existing.two_step_enabled = two_step
                    existing.revoked_at = None
                    existing.last_seen_at = datetime.utcnow()
                    db.commit()
                else:
                    crud.create_account(db, name=name,
                                         phone_masked=phone_masked,
                                         api_id=self.api_id,
                                         encrypted_session=ciphertext,
                                         two_step_enabled=two_step)
            return ciphertext
        except Exception as e:
            logger.warning("failed to mirror session to DB: %s", e)
            return ""

    def restore_from_db(self) -> bool:
        """Decrypt the DB-stored session into memory and build the client."""
        try:
            with get_session() as db:
                acc = crud.get_account(db)
                if not acc or not acc.encrypted_session:
                    return False
                plain = self._store.decrypt(acc.encrypted_session)
            self._session_string = plain
            self.client = None
            self._new_client(plain)
            return True
        except Exception as e:
            logger.warning("failed to restore session: %s", e)
            return False

    def revoke(self) -> None:
        """Mark the account revoked and clear the encrypted session."""
        try:
            with get_session() as db:
                acc = crud.get_account(db)
                if acc:
                    acc.status = "revoked"
                    acc.revoked_at = datetime.utcnow()
                    acc.encrypted_session = ""
                    db.commit()
        except Exception:
            pass
        self._session_string = ""
        if self.client:
            try:
                self.client = None
            except Exception:
                pass

    # -- messages -----------------------------------------------------------
    async def send_text(self, peer, text: str, **kwargs):
        if self.client is None:
            self._new_client(self._session_string)
        await self.connect()
        return await self.client.send_message(peer, text, **kwargs)

    async def get_messages(self, peer, limit: int = 50):
        if self.client is None:
            self._new_client(self._session_string)
        await self.connect()
        return await self.client.get_messages(peer, limit=limit)
