"""Export center — JSON / HTML / CSV / ZIP.

Security: no secrets, session data, passwords or verification codes are
eber included. Media files are referenced by path, not re-uploaded.
"""
from __future__ import annotations

import csv
import html
import io
import json
import logging
import zipfile
from datetime import datetime
from pathlib import Path

from sqlalchemy import select

from app.database import crud
from app.database.base import (
    Messages, KeyboardButtons, CommandTests, SystemLogs, MediaFiles,
    AuditTarget, AuditRun, AuditProbe, ChannelPublication,
    MenuCrawlState, MenuCrawlEdge,
)
from app.database.session import get_session

logger = logging.getLogger(__name__)

_EXPORT_DIR = None


def _exports_dir() -> Path:
    from app.config import get_settings
    d = get_settings().data_dir / "exports"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _export_payload(db) -> dict:
    stats = crud.stats(db)
    bots = []
    from app.database.base import ConnectedBots
    from sqlalchemy import select
    for bot in db.execute(select(ConnectedBots)).scalars().all():
        bots.append({
            "id": bot.id,
            "bot_username": bot.bot_username,
            "title": bot.title,
            "last_checked_at": bot.last_checked_at.isoformat() if bot.last_checked_at else None,
            "notes": bot.notes,
        })
    commands = []
    from app.database.base import Commands
    for cmd in db.execute(select(Commands)).scalars().all():
        commands.append({
            "id": cmd.id,
            "bot_id": cmd.bot_id,
            "command_key": cmd.command_key,
            "name": cmd.name,
            "original_syntax": cmd.original_syntax,
            "persian_description": cmd.persian_description,
            "english_description": cmd.english_description,
            "category": cmd.category,
            "safety_class": cmd.safety_class,
            "test_status": cmd.test_status,
            "arguments": cmd.arguments_list,
            "expected_behavior": cmd.expected_behavior,
            "actual_behavior": cmd.actual_behavior,
            "expected_response": cmd.expected_response,
            "actual_response": cmd.actual_response,
            "required_permissions": cmd.required_permissions,
            "evidence": cmd.evidence,
            "last_tested_at": cmd.last_tested_at.isoformat() if cmd.last_tested_at else None,
            "error_info": cmd.error_info,
        })

    messages = []
    for msg in db.execute(select(Messages)).scalars().all():
        messages.append({
            "id": msg.id,
            "source": msg.source,
            "text": msg.text,
            "media_type": msg.media_type,
            "media_caption": msg.media_caption,
            "created_at": msg.created_at.isoformat() if msg.created_at else None,
            "entities": json.loads(msg.entities_json or "[]"),
        })

    targets = [{
        "id": row.id, "peer_ref": row.peer_ref, "peer_id": row.peer_id,
        "title": row.title, "is_active": row.is_active,
        "verified_at": row.verified_at.isoformat() if row.verified_at else None,
    } for row in db.execute(select(AuditTarget)).scalars().all()]
    runs = [{
        "id": row.id, "run_type": row.run_type, "status": row.status,
        "target_id": row.target_id, "total_items": row.total_items,
        "completed_items": row.completed_items, "succeeded_items": row.succeeded_items,
        "failed_items": row.failed_items, "skipped_items": row.skipped_items,
        "options": json.loads(row.options_json or "{}"),
        "summary": json.loads(row.summary_json or "{}"), "error": row.error_info,
        "started_at": row.started_at.isoformat() if row.started_at else None,
        "finished_at": row.finished_at.isoformat() if row.finished_at else None,
    } for row in db.execute(select(AuditRun)).scalars().all()]
    probes = [{
        "id": row.id, "run_id": row.run_id, "command_id": row.command_id,
        "command_text": row.command_text, "safety_class": row.safety_class,
        "status": row.status, "sent_message_id": row.sent_message_id,
        "latency_ms": row.latency_ms, "response_text": row.response_text,
        "snapshots": json.loads(row.snapshots_json or "[]"), "error": row.error_info,
    } for row in db.execute(select(AuditProbe)).scalars().all()]
    publications = [{
        "post_id": row.post_id, "channel": row.channel,
        "published_date_iso": row.published_date_iso, "category": row.category,
        "text": row.text, "version": row.version,
        "features": json.loads(row.features_json or "[]"),
        "links": json.loads(row.links_json or "[]"),
        "source_url": row.source_url, "verified": row.verified,
    } for row in db.execute(select(ChannelPublication)).scalars().all()]
    menu_states = [{
        "id": row.id, "run_id": row.run_id, "state_key": row.state_key,
        "title": row.title, "text": row.text, "depth": row.depth,
        "path": json.loads(row.path_json or "[]"),
        "snapshot": json.loads(row.snapshot_json or "{}"),
        "buttons": json.loads(row.buttons_json or "[]"),
    } for row in db.execute(select(MenuCrawlState)).scalars().all()]
    menu_edges = []
    for row in db.execute(select(MenuCrawlEdge)).scalars().all():
        try:
            evidence = json.loads(row.error_info or "{}")
        except Exception:
            evidence = {"error": row.error_info}
        menu_edges.append({
            "id": row.id, "run_id": row.run_id,
            "from_state_id": row.from_state_id, "to_state_id": row.to_state_id,
            "row": row.row_index, "column": row.column_index,
            "label": row.label, "button_type": row.button_type,
            "data_ref": row.data_ref, "status": row.status,
            "analysis": evidence.get("analysis", {}),
            "error": evidence.get("error", ""),
        })

    return {
        "exported_at": datetime.utcnow().isoformat(),
        "evidence_notice": "Live observations are exact snapshots; DOCUMENTED commands have not necessarily been tested.",
        "stats": stats,
        "targets": targets,
        "audit_runs": runs,
        "audit_probes": probes,
        "channel_publications": publications,
        "menu_states": menu_states,
        "menu_edges": menu_edges,
        "bots": bots,
        "commands": commands,
        "messages": messages,
    }


def export_json(db=None, target_dir: Path | None = None) -> Path:
    own = db is None
    if own:
        db = get_session()
    try:
        target_dir = target_dir or _exports_dir()
        payload = _export_payload(db)
        path = target_dir / "export_full.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str),
                        encoding="utf-8")
        crud.add_export(db, "json", "json", str(path), path.stat().st_size)
        return path
    finally:
        if own:
            db.close()


def export_csv(db=None, target_dir: Path | None = None) -> dict:
    own = db is None
    if own:
        db = get_session()
    try:
        target_dir = target_dir or _exports_dir()
        out = {}
        # commands CSV
        path = target_dir / "commands.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "name", "syntax", "category", "safety", "test_status", "persian_description"])
            from app.database.base import Commands
            from sqlalchemy import select
            for cmd in db.execute(select(Commands)).scalars().all():
                w.writerow([cmd.id, cmd.name, cmd.original_syntax, cmd.category,
                            cmd.safety_class, cmd.test_status, cmd.persian_description])
        out["commands"] = path
        # test results CSV
        path = target_dir / "test_results.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "command_id", "result", "error", "created_at"])
            from sqlalchemy import select as _sel
            for t in db.execute(_sel(CommandTests)).scalars().all():
                w.writerow([t.id, t.command_id, t.result, t.error_info,
                             t.created_at.isoformat() if t.created_at else ""])
        out["test_results"] = path
        # error report CSV (commands with error_info)
        path = target_dir / "errors.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["command", "status", "error"])
            from app.database.base import Commands as _C
            for cmd in db.execute(_sel(_C)).scalars().all():
                if cmd.error_info:
                    w.writerow([cmd.name, cmd.test_status, cmd.error_info])
        out["errors"] = path
        # recursively observed menu pages
        path = target_dir / "menu_states.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "run_id", "depth", "title", "text", "path", "buttons_json"])
            for row in db.execute(_sel(MenuCrawlState)).scalars().all():
                w.writerow([row.id, row.run_id, row.depth, row.title, row.text,
                            row.path_json, row.buttons_json])
        out["menu_states"] = path
        # every glass button and the page/state it opened
        path = target_dir / "menu_edges.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "run_id", "from_state", "to_state", "row", "column",
                        "label", "type", "data_ref", "status", "analysis_and_error_json"])
            for row in db.execute(_sel(MenuCrawlEdge)).scalars().all():
                w.writerow([row.id, row.run_id, row.from_state_id, row.to_state_id,
                            row.row_index, row.column_index, row.label, row.button_type,
                            row.data_ref, row.status, row.error_info])
        out["menu_edges"] = path
        for _k, p in out.items():
            crud.add_export(db, "csv", "csv", str(p), p.stat().st_size)
        return out
    finally:
        if own:
            db.close()


def export_html(db=None, target_dir: Path | None = None) -> Path:
    own = db is None
    if own:
        db = get_session()
    try:
        target_dir = target_dir or _exports_dir()
        from app.database.base import Commands
        from app.database.base import Messages
        from app.database.base import Menus
        from sqlalchemy import select
        commands = list(db.execute(select(Commands)).scalars().all())

        rows = []
        for c in commands:
            rows.append(f"""
            <tr>
              <td>{html.escape(c.name)}</td>
              <td><code>{html.escape(c.original_syntax)}</code></td>
              <td>{html.escape(c.category)}</td>
              <td>{html.escape(c.safety_class)}</td>
              <td>{html.escape(c.test_status)}</td>
              <td>{html.escape(c.persian_description[:240])}</td>
            </tr>""")
        table = "\n".join(rows)
        stats = crud.stats(db)
        html_doc = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Telegram Manager — Report</title>
<style>
body {{ font-family: Tahoma, Arial, sans-serif; max-width: 1100px; margin: 0 auto; padding: 24px; color:#222; background:#f8f9fa;}}
header {{ background:#1a73e8; color:#fff; padding:32px; border-radius:16px; text-align:center; }}
h1 {{ margin-top: 0; font-size: 2rem; }} h2 {{ border-bottom: 2px solid #ddd; padding-bottom: 6px; color: #1a73e8; }}
table {{ width: 100%; border-collapse: collapse; background:#fff; border-radius: 12px; overflow: hidden;}}
th, td {{ padding: 10px; text-align: right; border-bottom: 1px solid #eee; font-size: 14px;}}
th {{ background: #e8f0fe; color:#1a73e8; }}
.cards {{ display:flex; gap:14px; flex-wrap:wrap; }}
.card {{ background:#fff; padding:18px; border-radius:12px; flex:1; min-width:150px; text-align:center; border:1px solid #eee;}}
.num {{ font-size: 2rem; font-weight: bold; color:#1a73e8; }}
code {{ background:#f1f3f4; padding:2px 6px; border-radius:6px; }}
footer {{ text-align:center; color:#888; font-size:13px; margin-top:30px; }}
</style></head>
<body>
<header><h1>🤖 Telegram Selfbot / Midline Manager</h1>
<p>گزارش خودکار — تولید شده در {html.escape(datetime.utcnow().isoformat())}</p></header>
<h2>📊 آمار کلی</h2>
<div class="cards">
{''.join(f'<div class="card"><div class="num">{v}</div><div>{html.escape(k)}</div></div>' for k,v in stats.items() if isinstance(v,int))}
</div>
<h2>📜 کاتالوگ دستورات ({len(commands)} دستور)</h2>
<table><thead><tr><th>دستور</th><th>سینتکس</th><th>دسته</th><th>ایمنی</th><th>وضعیت تست</th><th>توضیح</th></tr></thead>
<tbody>{table}</tbody></table>
<h2>🗄 ستون وضعیت تست</h2>
<ul><li>DOCUMENTED: مستندات عمومی (تست نشده)</li><li>TESTED_OK: تست موفق (فقط با دسترسی مجاز)</li><li>TESTED_ERRORS: خطا در تست</li><li>REQUIRES_MANUAL_APPROVAL: نیاز به تأیید دستی</li><li>UNSUPPORTED: نامعتبر برای خودکارسازی</li></ul>
<footer>وضعیت هر ردیف را بررسی کنید: DOCUMENTED فقط مستند است؛ TESTED_* از مشاهده زنده می‌آید.</footer>
</body></html>"""
        path = target_dir / "report.html"
        path.write_text(html_doc, encoding="utf-8")
        crud.add_export(db, "html", "html", str(path), path.stat().st_size)
        return path
    finally:
        if own:
            db.close()


def export_zip(db=None, target_dir: Path | None = None) -> Path:
    own = db is None
    if own:
        db = get_session()
    try:
        target_dir = target_dir or _exports_dir()
        json_path = export_json(db, target_dir)
        csv_paths = export_csv(db, target_dir)
        html_path = export_html(db, target_dir)
        from app.exports.replication_spec import build_replication_spec
        spec_path = build_replication_spec(db, target_dir / "AGENT_REPLICATION_SPEC.md")
        zip_path = target_dir / "export_package.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(json_path, "export_full.json")
            zf.write(html_path, "report.html")
            zf.write(spec_path, "AGENT_REPLICATION_SPEC.md")
            for name, p in csv_paths.items():
                zf.write(p, f"{name}.csv")
            # Include exact downloaded response media when available. Paths
            # are de-duplicated and flattened under media/ with message id.
            included_media: set[str] = set()
            for media in db.execute(select(MediaFiles)).scalars().all():
                if not media.stored_path or media.stored_path in included_media:
                    continue
                media_path = Path(media.stored_path)
                if media_path.is_file():
                    safe_name = f"{media.message_id}-{media_path.name}"
                    zf.write(media_path, f"media/{safe_name}")
                    included_media.add(media.stored_path)
            readme = target_dir / "README.txt"
            readme.write_text(
                "Telegram Manager Export\n"
                "========================\n"
                "Contents:\n"
                "- export_full.json: full structured export\n"
                "- report.html: human-readable report\n"
                "- AGENT_REPLICATION_SPEC.md: implementation-ready menu/command specification\n"
                "- commands/test/menu CSV files: data sheets and transition graph\n"
                "- media/: exact downloaded response files when available\n"
                "- README.txt: this file\n"
                "\nNOTE: no secrets, sessions, passwords or verification codes are included.\n",
                encoding="utf-8",
            )
            zf.write(readme, "README.txt")
        crud.add_export(db, "zip", "zip", str(zip_path), zip_path.stat().st_size)
        return zip_path
    finally:
        if own:
            db.close()
