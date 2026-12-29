"""`python -m app.selfbot` — start the self-bot on the authorized account.

Reads TELEGRAM_API_ID / TELEGRAM_API_HASH / TELEGRAM_PHONE / TARGET_GROUP from
the .env file. The target group must be a private group whose admin is the
authorized account itself. No credentials are logged.
"""
from __future__ import annotations

import asyncio
import logging
import sys

from app.selfbot.runner import SelfbotRunner


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    runner = SelfbotRunner(fa=True)

    async def _run():
        ok = await runner.setup()
        if not ok:
            print("❌ Self-bot setup failed — see logs above.", file=sys.stderr)
            return 1
        print("✅ Self-bot ready. Listening in the authorized group.")
        await runner.run()
        return 0

    try:
        return asyncio.run(_run())
    except KeyboardInterrupt:
        print("\n⏹ Stopped.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
