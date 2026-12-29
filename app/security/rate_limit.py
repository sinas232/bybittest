"""Simple in-memory rate limiter (per key).

Used by the management bot to throttle commands. Returns remaining quota.
"""
from __future__ import annotations

import time
from collections import deque


class RateLimiter:
    def __init__(self, max_events: int, window_seconds: float = 60.0):
        self.max_events = max_events
        self.window = window_seconds
        self._events: dict[str, deque] = {}

    def _prune(self, key: str, now: float) -> deque:
        dq = self._events.get(key)
        if dq is None:
            dq = deque()
            self._events[key] = dq
        while dq and dq[0] < now - self.window:
            dq.popleft()
        return dq

    def allow(self, key: str) -> bool:
        now = time.time()
        dq = self._prune(key, now)
        if len(dq) >= self.max_events:
            return False
        dq.append(now)
        return True

    def remaining(self, key: str) -> int:
        now = time.time()
        dq = self._prune(key, now)
        return max(0, self.max_events - len(dq))

    def reset(self, key: str | None = None) -> None:
        if key is None:
            self._events.clear()
        else:
            self._events.pop(key, None)
