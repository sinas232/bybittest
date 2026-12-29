"""CLI entry point.

Usage:
    python -m app.cli connect      # secure terminal connection wizard
    python -m app.cli migrate      # create tables
    python -m app.cli seed         # seed command catalogue from public docs
    python -m app.cli export [html|json|csv|zip]
    python -m app.cli monitor      # print live monitor snapshot
    python -m app.cli db-info      # stats + version
    python -m app.cli run          # start the management bot
"""
from __future__ import annotations

import argparse
import asyncio
import sys

from app.config import get_settings
from app.database.session import get_session, init_db
from app.logging_config import setup_logging


def cmd_connect(args) -> int:
    from app.mtproto.wizard import run_wizard_sync
    ok = run_wizard_sync(args.phone)
    return 0 if ok else 1


def cmd_migrate(_args) -> int:
    init_db()
    print("✅ done")
    return 0


def cmd_seed(_args) -> int:
    from app.discovery.collector import seed_database
    report = seed_database()
    print(f"✅ catalogue seeded: {report.commands_stored} commands")
    return 0


def cmd_export(args) -> int:
    from app.exports.exporter import export_json, export_csv, export_html, export_zip
    fmt = args.format
    if fmt == "json":
        print(f"✅ {export_json()}")
    elif fmt == "html":
        print(f"✅ {export_html()}")
    elif fmt == "csv":
        paths = export_csv()
        for p in paths.values():
            print(f"✅ {p}")
    else:
        print(f"✅ {export_zip()}")
    return 0


def cmd_monitor(_args) -> int:
    from app.monitoring import monitor
    with get_session() as db:
        snap = monitor.status_snapshot(db)
    print("📊 Monitor snapshot")
    print(f"  account: {snap['account']}")
    print(f"  session: {snap['session']}")
    print(f"  last event: {snap['last_event']}")
    print(f"  sessions recorded: {snap['recorded_sessions']}")
    return 0


def cmd_history_seed(_args) -> int:
    from app.discovery.history_seed import seed_history, seed_summary
    report = seed_history()
    summary = seed_summary()
    print(f"✅ history seeded: {report}")
    print(f"📊 publications={summary['publications']} versions={summary['versions']} "
          f"commands={summary['publication_commands']} sources={summary['source_references']} "
          f"latest=#{summary['latest_post']}")
    return 0


def cmd_db_info(_args) -> int:
    from app.database import crud
    from sqlalchemy import select
    from app.database.base import DatabaseVersion
    with get_session() as db:
        stats = crud.stats(db)
        version = db.execute(select(DatabaseVersion.schema_version).limit(1)).scalars().first()
    print("🗄  Database info")
    print(f"  version: {version or '1'}")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    return 0


def cmd_run(_args) -> int:
    from app.bot.main import main as run_bot
    run_bot()
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Telegram Selfbot / Midline Manager")
    sub = parser.add_subparsers(dest="cmd")
    p = sub.add_parser("connect", help="secure terminal connection wizard")
    p.add_argument("phone", nargs="?", default=None)
    p = sub.add_parser("migrate", help="create tables")
    p = sub.add_parser("seed", help="seed catalogue from public documentation")
    p = sub.add_parser("export", help="export reports")
    p.add_argument("format", nargs="?", default="zip", choices=["json", "html", "csv", "zip"])
    p = sub.add_parser("monitor", help="show live monitor snapshot")
    p = sub.add_parser("db-info", help="show database info")
    p = sub.add_parser("run", help="start the management bot")
    p = sub.add_parser("history-seed", help="seed the 10-year @AroxSelf publication timeline")

    args = parser.parse_args(argv)
    setup_logging()

    handlers = {
        "connect": cmd_connect,
        "migrate": cmd_migrate,
        "seed": cmd_seed,
        "export": cmd_export,
        "monitor": cmd_monitor,
        "db-info": cmd_db_info,
        "run": cmd_run,
        "history-seed": cmd_history_seed,
    }
    if not args.cmd:
        parser.print_help()
        return 0
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
