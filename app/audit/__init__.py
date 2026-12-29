"""Live observer for an already-attached Telegram selfbot.

This package deliberately does not implement or emulate Arox.  The connected
user account is the probe, the configured group is the laboratory, and every
observable mutation/response is archived as evidence.
"""

from .service import AuditService, ProbeResult, TargetInfo

__all__ = ["AuditService", "ProbeResult", "TargetInfo"]
