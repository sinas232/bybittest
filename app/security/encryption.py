"""Encryption at rest for sensitive data (sessions, secrets).

Uses Fernet (AES-128-CBC + HMAC-SHA256 via cryptography).
The key is derived from SESSION_SECRET (env). Nothing is stored in plaintext.
"""
from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken


def _derive_key(secret: str) -> bytes:
    # derive a stable 32-byte Fernet key from an arbitrary secret string
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def _fernet(secret: str) -> Fernet:
    if not secret:
        raise ValueError("SESSION_SECRET is not set — cannot encrypt/decrypt")
    return Fernet(_derive_key(secret))


class EncryptedStore:
    """Encrypt/decrypt/store/load a single blob (e.g. a Telethon session)."""

    def __init__(self, secret: str):
        self._secret = secret

    def encrypt(self, plaintext: str) -> str:
        return _fernet(self._secret).encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        try:
            return _fernet(self._secret).decrypt(ciphertext.encode("utf-8")).decode("utf-8")
        except InvalidToken as exc:
            raise ValueError("Could not decrypt data (wrong key or corrupted blob)") from exc

    def store(self, path, plaintext: str, file_mode: str = "0600") -> None:
        import os
        from pathlib import Path
        path = Path(path)
        if path.parent:
            path.parent.mkdir(parents=True, exist_ok=True)
        mode = 0o600
        path.write_bytes(self.encrypt(plaintext).encode("utf-8"))
        try:
            os.chmod(path, mode)
        except Exception:
            pass

    def load(self, path) -> str:
        from pathlib import Path
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Encrypted store not found: {path}")
        return self.decrypt(path.read_bytes().decode("utf-8"))

    def delete(self, path) -> None:
        import os
        from pathlib import Path
        path = Path(path)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
