"""MTProto client / encrypted session tests (NO real Telegram access).

All session manipulation uses a synthetic in-memory session string and a
fresh, isolated database. Nothing is sent over the network.
"""
from __future__ import annotations

import pytest


def _make_valid_session_string() -> str:
    """Build a structurally valid StringSession.save() output (synthetic)."""
    from telethon.sessions import StringSession
    from telethon.crypto import AuthKey
    sess = StringSession()
    sess._dc_id = 2
    sess._server_address = "149.154.175.50"
    sess._port = 443
    sess._auth_key = AuthKey(b"\x01" * 256)
    s = sess.save()
    assert s.startswith("1")
    return s


def test_client_constructs():
    from app.mtproto.client import TelegramAccountClient
    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret")
    assert client.phone == "+980000000000"
    assert client.connected is False


def test_encrypted_session_persistence_roundtrip(isolated_db):
    from app.mtproto.client import TelegramAccountClient
    from app.database import crud
    plain = _make_valid_session_string()
    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret",
                                   session_string=plain)
    ciphertext = client.save_to_db(name="main", phone_masked="**0000", two_step=True)
    assert ciphertext, "expected a ciphertext"
    # DB holds only ciphertext
    acc = crud.get_account(isolated_db)
    assert acc is not None
    assert acc.encrypted_session == ciphertext
    assert "a" * 32 not in acc.encrypted_session  # no api hash in DB
    assert acc.status == "connected"

    # restore into a new client
    restored = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret")
    ok = restored.restore_from_db()
    assert ok is True
    assert restored._session_string == plain


def test_wrong_secret_fails_to_restore(isolated_db):
    from app.mtproto.client import TelegramAccountClient
    from app.database import crud
    plain = _make_valid_session_string()
    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret",
                                   session_string=plain)
    client.save_to_db(name="main", phone_masked="**0000")

    wrong = TelegramAccountClient(123456, "a" * 32, "+980000000000", "WRONG-SECRET")
    ok = wrong.restore_from_db()
    assert ok is False


def test_revoke_clears_session(isolated_db):
    from app.mtproto.client import TelegramAccountClient
    from app.database import crud
    plain = _make_valid_session_string()
    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret",
                                   session_string=plain)
    client.save_to_db(name="main", phone_masked="**0000")
    client.revoke()
    acc = crud.get_account(isolated_db)
    assert acc.status == "revoked"
    assert acc.encrypted_session == ""
    assert client._session_string == ""


def test_auth_wizard_already_authorized():
    """If the session is already valid, start() returns immediately."""
    from app.mtproto.client import TelegramAccountClient

    class FakeClient:
        def __init__(self):
            self.connected = False

        def is_connected(self):
            return self.connected

        async def connect(self):
            self.connected = True

        async def is_user_authorized(self):
            return True

    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret")
    client.client = FakeClient()

    import asyncio
    success, message = asyncio.run(client.start(lambda: "00000", None))
    assert success is True
    assert message == "authorized"


def test_auth_wizard_two_step_flow():
    """The 2FA branch requests the password and signs in with it."""
    from telethon.errors import SessionPasswordNeededError
    from app.mtproto.client import TelegramAccountClient

    class FakeSession:
        def save(self):
            return _make_valid_session_string()

    class FakeClient:
        def __init__(self):
            self.passed_password = None
            self.session = FakeSession()
            self.connected = False

        def is_connected(self):
            return self.connected

        async def connect(self):
            self.connected = True

        async def send_code_request(self, phone):
            assert self.connected, "transport must connect before requesting a login code"
            return True

        async def sign_in(self, *args, **kwargs):
            if kwargs.get("password") is None:
                raise SessionPasswordNeededError(None)
            self.passed_password = kwargs["password"]
            return True

        async def is_user_authorized(self):
            return self.passed_password == "correct-password"

    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret")
    fake = FakeClient()
    client.client = fake

    import asyncio
    success, message = asyncio.run(
        client.start(lambda: "12345", lambda: "correct-password"))
    assert fake.passed_password == "correct-password"
    assert success is True


def test_auth_wizard_no_password_callback_blocks():
    """If 2FA is enabled but no password callback is supplied, we stop."""
    from telethon.errors import SessionPasswordNeededError
    from app.mtproto.client import TelegramAccountClient

    class FakeClient:
        def __init__(self):
            self.connected = False

        def is_connected(self):
            return self.connected

        async def connect(self):
            self.connected = True

        async def send_code_request(self, phone):
            assert self.connected, "transport must connect before requesting a login code"
            return True

        async def sign_in(self, *args, **kwargs):
            if kwargs.get("password") is None:
                raise SessionPasswordNeededError(None)
            return True

        async def is_user_authorized(self):
            return False

    client = TelegramAccountClient(123456, "a" * 32, "+980000000000", "test-secret")
    client.client = FakeClient()

    import asyncio
    success, message = asyncio.run(
        client.start(lambda: "12345", None))
    assert success is False
    assert message == "two_step_required"
