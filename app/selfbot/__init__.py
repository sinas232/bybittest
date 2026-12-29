"""Self-bot — runs on the authorized user account (MTProto).

Design contract:
  - Runs ONLY in the authorized private group (the one the account administrates).
  - Responds to the authorized admin only (this account) — never to other members.
  - Only documented, safe commands are auto-run. Sensitive/state-changing commands
    are gated with explicit manual approval. Harassment/attack commands are not
    implemented and are documented as excluded.
  - Never ignores FloodWait.
"""
from __future__ import annotations

__version__ = "1.0.0"
