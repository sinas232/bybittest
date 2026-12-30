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
import json
import sys

from app.config import get_settings
from app.database.session import get_session, init_db
from app.logging_config import setup_logging


def cmd_setup(_args) -> int:
    from app.setup import interactive_setup
    return 0 if interactive_setup() else 1


def cmd_doctor(_args) -> int:
    from app.setup import print_doctor
    return 0 if print_doctor() else 1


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


def _run_async(coro):
    return asyncio.run(coro)


def cmd_target(args) -> int:
    from app.audit import AuditService

    async def work():
        async with AuditService() as service:
            info = await service.set_target(args.peer)
            print(f"✅ target: {info.title} (id={info.peer_id})")
    _run_async(work())
    return 0


def cmd_channel_scan(args) -> int:
    from app.audit import AuditService

    async def work():
        async with AuditService() as service:
            run_id = await service.scan_channel(args.channel, args.start_year, args.end_year)
            print(f"✅ live channel scan completed: run #{run_id}")
    _run_async(work())
    return 0


def cmd_probe(args) -> int:
    from app.audit import AuditService

    async def work():
        async with AuditService() as service:
            result = await service.probe(args.command, safety_class="MANUAL")
            print(f"{result.status} — probe #{result.probe_id} — {result.latency_ms or 0} ms")
            if result.response_text:
                print(result.response_text)
            if result.error:
                print(result.error, file=sys.stderr)
    _run_async(work())
    return 0


def cmd_crawl_menus(args) -> int:
    from app.audit import AuditService

    async def progress(states, edges, label):
        print(f"[states={states} edges={edges}] {label}")

    async def work():
        async with AuditService() as service:
            result = await service.crawl_menus(
                args.command, max_depth=args.max_depth,
                max_states=args.max_states, progress=progress,
            )
            print(
                f"✅ menu crawl #{result.run_id}: states={result.states} "
                f"edges={result.edges} clicked={result.clicked} "
                f"blocked={result.blocked} failed={result.failed} "
                f"back={result.back_restores} replay={result.replay_fallbacks}"
            )
    _run_async(work())
    return 0


def cmd_audit_catalogue(args) -> int:
    from app.audit import AuditService

    async def progress(done, total, result):
        print(f"[{done}/{total}] {result.command_text}: {result.status}")

    async def work():
        async with AuditService() as service:
            run_id = await service.run_catalogue(
                approve_state_changing=args.approve_state_changing,
                include_unknown=args.include_unknown,
                progress=progress,
            )
            print(f"✅ complete catalogue accounting: run #{run_id}")
    _run_async(work())
    return 0


def cmd_semantic_check(_args) -> int:
    """Run one visible end-to-end model analysis without Telegram traffic."""
    from app.analyzer.intelligence import IntelligenceEngine

    async def work():
        settings = get_settings()
        engine = IntelligenceEngine(settings)
        print(
            f"🧠 semantic check started: provider={engine.provider} model={engine.model}; "
            "CPU inference may take a few minutes...",
            flush=True,
        )
        result = await engine.analyze_feature(
            "ماشین حساب با فعال بودن این گزینه تمام معادلات و محاسبات ریاضی را پاسخ می‌دهد",
            {"row": 1, "column": 0, "text": "✅ ماشین حساب", "type": "callback", "style": "success"},
            {"phase": "cli_semantic_check", "toggle_state": True},
        )
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2), flush=True)
        return result.status == "ANALYZED"

    return 0 if _run_async(work()) else 1


def cmd_full_audit(args) -> int:
    """Channel → every command → every discovered keyboard → final package."""
    from app.audit import AuditService

    async def command_progress(done, total, result):
        print(f"[command {done}/{total}] {result.command_text}: {result.status}")

    async def menu_progress(states, edges, label):
        print(f"[menu states={states} edges={edges}] {label}")

    async def crawl_roots(service, roots, phase):
        print(f"🌳 {phase} menu roots: {len(roots)}")
        completed = set()
        for index, root in enumerate(roots, 1):
            print(f"\n[{phase} root {index}/{len(roots)}] {root}")
            try:
                result = await service.crawl_menus(
                    root, max_depth=args.max_depth,
                    max_states=args.max_states_per_root,
                    progress=menu_progress,
                )
                completed.add(root)
                print(
                    f"✅ menu #{result.run_id}: states={result.states} edges={result.edges} "
                    f"feature_verified={result.feature_verified} "
                    f"feature_no_response={result.feature_no_response} "
                    f"feature_skipped={result.feature_skipped} "
                    f"back={result.back_restores} replay={result.replay_fallbacks}"
                )
            except Exception as exc:
                print(f"⚠️ root {root}: {type(exc).__name__}: {exc}", file=sys.stderr)
        return completed

    async def work():
        async with AuditService() as service:
            if not args.skip_channel_scan:
                scan_id = await service.scan_channel(
                    args.channel, args.start_year, args.end_year,
                )
                print(f"✅ channel scan #{scan_id}")

            # Crawl branded roots BEFORE hundreds of catalogue probes. This
            # preserves menus and verifies enabled features before settings,
            # cooldowns, or command traffic can alter their state.
            explicit_roots = list(dict.fromkeys(args.root or ["پنل", "راهنما"]))
            crawled = await crawl_roots(service, explicit_roots, "initial")

            catalogue_run = await service.run_catalogue(
                approve_state_changing=args.approve_state_changing,
                include_unknown=args.include_unknown,
                progress=command_progress,
            )
            print(f"✅ catalogue audit #{catalogue_run}")

            # Every command response that exposed a keyboard becomes an
            # additional root. Explicit roots were already crawled first.
            from sqlalchemy import select
            from app.database.base import AuditProbe
            discovered = []
            with get_session() as db:
                probes = list(db.execute(select(AuditProbe).where(
                    AuditProbe.run_id == catalogue_run,
                )).scalars().all())
            for probe in probes:
                try:
                    snapshots = json.loads(probe.snapshots_json or "[]")
                except Exception:
                    snapshots = []
                if any((s.get("keyboard") or {}).get("buttons_total", 0) for s in snapshots):
                    if probe.command_text and probe.command_text not in crawled and probe.command_text not in discovered:
                        discovered.append(probe.command_text)
            if discovered:
                await crawl_roots(service, discovered, "discovered")

        from app.exports.exporter import export_zip
        print(f"✅ final package: {export_zip()}")

    _run_async(work())
    return 0


def cmd_audit_safe(_args) -> int:
    from app.audit import AuditService

    async def progress(done, total, result):
        print(f"[{done}/{total}] {result.command_text}: {result.status}")

    async def work():
        async with AuditService() as service:
            run_id = await service.run_safe_catalogue(progress=progress)
            print(f"✅ safe audit completed: run #{run_id}")
    _run_async(work())
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Telegram Selfbot / Midline Manager")
    sub = parser.add_subparsers(dest="cmd")
    p = sub.add_parser("setup", help="interactively create/update .env without overwriting existing values")
    p = sub.add_parser("doctor", help="check deployment configuration without printing secrets")
    p = sub.add_parser("connect", help="secure terminal connection wizard")
    p.add_argument("phone", nargs="?", default=None)
    p = sub.add_parser("migrate", help="create tables")
    p = sub.add_parser("seed", help="seed catalogue from public documentation")
    p = sub.add_parser("export", help="export reports")
    p.add_argument("format", nargs="?", default="zip", choices=["json", "html", "csv", "zip"])
    p = sub.add_parser("monitor", help="show live monitor snapshot")
    p = sub.add_parser("semantic-check", help="run one visible end-to-end local model analysis")
    p = sub.add_parser("db-info", help="show database info")
    p = sub.add_parser("run", help="start the management bot")
    p = sub.add_parser("history-seed", help="seed the bundled historical reference (offline)")
    p = sub.add_parser("target", help="verify and save the laboratory group")
    p.add_argument("peer", help="group username, numeric id or invite link")
    p = sub.add_parser("channel-scan", help="live-scan every available @AroxSelf post")
    p.add_argument("--channel", default="AroxSelf")
    p.add_argument("--start-year", type=int, default=2016)
    p.add_argument("--end-year", type=int, default=2026)
    p = sub.add_parser("probe", help="send one exact command and archive its observed result")
    p.add_argument("command")
    p = sub.add_parser("crawl-menus", help="recursively click and document inline menu branches")
    p.add_argument("command", nargs="?", default="پنل", help="root command that opens the menu")
    p.add_argument("--max-depth", type=int, default=8)
    p.add_argument("--max-states", type=int, default=250)
    p = sub.add_parser("audit-catalogue", help="account for every command; optionally run approved classes")
    p.add_argument("--approve-state-changing", action="store_true",
                   help="explicitly send REQUIRES_APPROVAL commands")
    p.add_argument("--include-unknown", action="store_true",
                   help="explicitly send UNKNOWN discovered commands")
    p = sub.add_parser("audit-safe", help="probe all argument-free SAFE catalogue commands")
    p = sub.add_parser("full-audit", help="scan channel, test commands, crawl every discovered menu, export")
    p.add_argument("--channel", default="AroxSelf")
    p.add_argument("--start-year", type=int, default=2016)
    p.add_argument("--end-year", type=int, default=2026)
    p.add_argument("--skip-channel-scan", action="store_true")
    p.add_argument("--include-unknown", action="store_true")
    p.add_argument("--approve-state-changing", action="store_true")
    p.add_argument("--root", action="append", help="extra/override menu root; may be repeated")
    p.add_argument("--max-depth", type=int, default=20)
    p.add_argument("--max-states-per-root", type=int, default=2000)

    args = parser.parse_args(argv)
    setup_logging()

    handlers = {
        "setup": cmd_setup,
        "doctor": cmd_doctor,
        "connect": cmd_connect,
        "migrate": cmd_migrate,
        "seed": cmd_seed,
        "export": cmd_export,
        "monitor": cmd_monitor,
        "semantic-check": cmd_semantic_check,
        "db-info": cmd_db_info,
        "run": cmd_run,
        "history-seed": cmd_history_seed,
        "target": cmd_target,
        "channel-scan": cmd_channel_scan,
        "probe": cmd_probe,
        "crawl-menus": cmd_crawl_menus,
        "audit-catalogue": cmd_audit_catalogue,
        "audit-safe": cmd_audit_safe,
        "full-audit": cmd_full_audit,
    }
    if not args.cmd:
        parser.print_help()
        return 0
    try:
        return handlers[args.cmd](args)
    except (RuntimeError, ValueError) as exc:
        # Expected operator/configuration errors should be actionable, not a
        # multi-page traceback. Unexpected programming errors still surface.
        print(f"✗ {exc}", file=sys.stderr)
        print("راهنما: python -m app.cli doctor", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\n⏸ عملیات توسط کاربر متوقف شد؛ پیشرفت ثبت‌شده حفظ شد.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
